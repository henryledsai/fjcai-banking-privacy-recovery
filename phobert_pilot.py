"""PhoBERT attribute-inference extension. Run from the existing project root."""
import argparse
import json
import platform
from time import perf_counter
from phobert_serialization import check_columns, encode_rows, segment_vi
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd

from evaluation import choose_threshold, measure, paired_auc_interval
from main import load_partitions
from protocol import DATASET, DATA_SHA256, load_data, release_features

MODEL_ID = "vinai/phobert-base"
CONDITIONS = ("raw", "full")
PARTITIONS = ("train", "validation", "test")


def parse():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, default=Path("runs/final_reconstruction"))
    parser.add_argument("--data", type=Path, default=DATASET)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=42, choices=(42, 43, 44))
    parser.add_argument("--revision", help="Optional pinned Hugging Face commit SHA")
    parser.add_argument("--smoke", action="store_true", help="128 train, 64 validation, 64 test")
    parser.add_argument("--medium", action="store_true", help="2048 train, 512 validation, 512 test")
    parser.add_argument("--precision", choices=("fp16","bf16","fp32"), default="fp16")
    parser.add_argument("--initial-scale", type=float, default=65536.)
    parser.add_argument("--prepare-only", action="store_true", help="Check benchmark and splits offline")
    parser.add_argument("--epochs", type=int, default=2)
    parser.add_argument("--batch-size", type=int, default=2)
    parser.add_argument("--accumulate", type=int, default=8)
    parser.add_argument("--device", choices=("auto", "cpu", "cuda"), default="auto")
    args = parser.parse_args()
    if args.smoke and args.medium:
        parser.error("Choose one sample size")
    if args.medium:
        args.epochs = 1
    if min(args.epochs, args.batch_size, args.accumulate) <= 0:
        parser.error("Training parameters must be positive.")
    return args


def matched_data(args):
    frame, targets, fingerprint = load_data(args.data)
    metadata = json.loads((args.baseline / "run.json").read_text(encoding="utf-8"))
    if fingerprint != DATA_SHA256 or metadata["dataset_sha256"] != fingerprint:
        raise ValueError("Dataset fingerprint differs from the reconstructed benchmark.")
    if metadata["sigma"] != 0.01 or metadata["noise_scheme"] != "seed-and-field":
        raise ValueError("Unexpected baseline perturbation configuration.")
    splits_path = args.baseline / "split_indices.csv"
    indices = load_partitions(splits_path, targets, [args.seed])[args.seed]
    if args.smoke or args.medium:
        from sklearn.model_selection import train_test_split
        indices = tuple(
            train_test_split(rows, train_size=size, random_state=args.seed,
                             stratify=targets.geography.iloc[rows])[0]
            for rows, size in zip(indices, (128, 64, 64) if args.smoke else (2048, 512, 512))
        )
    released = {
        condition: release_features(frame, condition, args.seed, metadata["sigma"], metadata["noise_scheme"])
        for condition in CONDITIONS
    }
    columns = list(released["raw"].columns)
    check_columns(columns)
    check_columns(released["full"].columns, columns)
    return targets.geography.to_numpy(), indices, released, {
        "dataset_sha256": fingerprint,
        "baseline_split_sha256": sha256(splits_path.read_bytes()).hexdigest(),
        "baseline": str(args.baseline),
        "seed": args.seed, "smoke": args.smoke, "sigma": metadata["sigma"],
        "noise_scheme": metadata["noise_scheme"], "feature_order": columns,
        "task": "geography", "conditions": list(CONDITIONS),
        "serialization": "positional fields separated by SEP; v2 shortest round-trip floats; Underthesea except hex; shared budget, reject overflow",
    }


def save_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")


def fit_predict(args, revision, tokenizer, segment, frame, indices, labels, device, train_only=False):
    import torch
    from transformers import AutoModelForSequenceClassification, set_seed
    from torch.utils.data import DataLoader

    set_seed(args.seed)
    if train_only:
        indices = indices[:1]
    encoded, diagnostics = [], []
    for name, rows in zip(PARTITIONS, indices):
        matrix, stats = encode_rows(frame, rows, tokenizer, segment)
        lengths = [len(item) for item in matrix]
        if max(lengths) > 256:
            raise ValueError("Serialized input exceeds PhoBERT length limit.")
        print(f"{name}: {len(rows)} sequences, {min(lengths)}-{max(lengths)} tokens", flush=True)
        for stat in stats:
            stat.update(sequence_min=min(lengths), sequence_mean=float(np.mean(lengths)),
                        sequence_max=max(lengths))
        encoded.append(matrix)
        diagnostics.extend({"partition": name, **stat} for stat in stats)

    def loader(matrix, rows, shuffle=False):
        samples = list(zip(matrix, labels[rows]))
        generator = torch.Generator().manual_seed(args.seed)

        def collate(examples):
            inputs, targets = zip(*examples)
            batch = tokenizer.pad([{"input_ids": item} for item in inputs],
                                  padding=True, return_tensors="pt")
            batch["labels"] = torch.tensor(targets, dtype=torch.long)
            return batch

        return DataLoader(samples, batch_size=args.batch_size, shuffle=shuffle,
                          generator=generator, collate_fn=collate)

    model = AutoModelForSequenceClassification.from_pretrained(
        MODEL_ID, revision=revision, num_labels=2, trust_remote_code=False
    ).to(device)
    if device.type == "cuda":
        model.gradient_checkpointing_enable()
        torch.cuda.reset_peak_memory_stats()
    optimizer = torch.optim.AdamW(model.parameters(), lr=2e-5, weight_decay=0.01)
    mode = args.precision if device.type == "cuda" else "fp32"
    if mode == "bf16" and not torch.cuda.is_bf16_supported(including_emulation=False):
        raise RuntimeError("Native BF16 required")
    dtype = torch.bfloat16 if mode == "bf16" else torch.float16
    scaler = torch.amp.GradScaler("cuda", enabled=mode == "fp16", init_scale=args.initial_scale)

    def grad_norm():
        norms = torch._foreach_norm([p.grad for p in model.parameters() if p.grad is not None])
        return float(torch.linalg.vector_norm(torch.stack(norms)))

    def head_hash():
        return sha256(b"".join(p.detach().cpu().numpy().tobytes()
                               for p in model.classifier.parameters())).hexdigest()

    initial_head = head_hash()
    train_loader = loader(encoded[0], indices[0], True)
    history, events = [], []
    completed = 0

    def count_update(*_):
        nonlocal completed
        completed += 1

    optimizer.register_step_post_hook(count_update)
    for epoch in range(1 if args.smoke else args.epochs):
        model.train()
        optimizer.zero_grad(set_to_none=True)
        losses = []
        updates = 0
        if device.type == "cuda":
            torch.cuda.synchronize()
        start = perf_counter()
        for step, batch in enumerate(train_loader, 1):
            batch = {key: value.to(device) for key, value in batch.items()}
            group_size = min(args.accumulate, len(train_loader) - ((step - 1) // args.accumulate) * args.accumulate)
            with torch.autocast(device_type=device.type, dtype=dtype, enabled=mode != "fp32"):
                loss = model(**batch).loss
            if not torch.isfinite(loss):
                raise ValueError("Non-finite training loss.")
            scaler.scale(loss / group_size).backward()
            losses.append(float(loss.detach().cpu()))
            if step % args.accumulate == 0 or step == len(train_loader):
                scaled_norm = grad_norm()
                scaler.unscale_(optimizer)
                bad = ""
                if not torch.stack([torch.isfinite(p.grad).all() for p in model.parameters()
                                    if p.grad is not None]).all().item():
                    bad = "|".join(name for name, p in model.named_parameters()
                                   if p.grad is not None and not torch.isfinite(p.grad).all().item())
                norm = grad_norm()
                if not np.isfinite(norm) and (not scaler.is_enabled() or not bad):
                    raise ValueError("Non-finite gradient without AMP")
                if not bad:
                    torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0, error_if_nonfinite=True)
                clipped_norm = grad_norm()
                previous_updates = completed
                previous_scale = scaler.get_scale()
                scaler.step(optimizer)
                scaler.update()
                did_step = completed - previous_updates
                updates += did_step
                events.append(dict(epoch=epoch+1, batch=step, update=did_step,
                                   precision=mode, accumulation=group_size, scaled_norm=scaled_norm,
                                   norm_after_clip=clipped_norm, overflow=int(bool(bad)),
                                   lr=optimizer.param_groups[0]["lr"],
                                   nonfinite_parameters=bad, loss_min=min(losses[-group_size:]),
                                   loss_max=max(losses[-group_size:]),
                                   loss_mean=float(np.mean(losses[-group_size:])),
                                   grad_norm_before_clip=norm, finite_grad_norm=bool(np.isfinite(norm)),
                                   scale_before=previous_scale, scale_after=scaler.get_scale()))
                optimizer.zero_grad(set_to_none=True)
            if step % 100 == 0:
                print(f"epoch {epoch + 1}: {step}/{len(train_loader)}", flush=True)
        if device.type == "cuda":
            torch.cuda.synchronize()
        elapsed = perf_counter() - start
        if not updates:
            raise RuntimeError("No optimizer update completed.")
        history.append({"epoch": epoch + 1, "mean_batch_loss": float(np.mean(losses)),
                        "precision": mode, "initial_head": initial_head, "final_head": head_hash(),
                        "overflows": sum(e["overflow"] for e in events if e["epoch"] == epoch+1),
                        "peak_reserved_mib": torch.cuda.max_memory_reserved()/2**20 if device.type=="cuda" else None,
                        "training_seconds": elapsed, "expected_updates": (len(losses)+args.accumulate-1)//args.accumulate,
                        "batches": len(losses), "optimizer_updates": updates,
                        "peak_allocated_mib": torch.cuda.max_memory_allocated() / 2**20
                        if device.type == "cuda" else None})
        print(history[-1], flush=True)

    def predict(matrix, rows):
        model.eval()
        out = []
        with torch.inference_mode():
            for batch in loader(matrix, rows):
                batch.pop("labels")
                logits = model(**{key: value.to(device) for key, value in batch.items()}).logits
                out.extend(logits.float().softmax(dim=-1)[:, 1].cpu().numpy())
        result = np.asarray(out, dtype=float)
        if not np.isfinite(result).all():
            raise ValueError("Non-finite probabilities.")
        return result

    validation, test = (None, None) if train_only else [
        predict(matrix, rows) for matrix, rows in zip(encoded[1:], indices[1:])]
    del model, optimizer, scaler
    if device.type == "cuda":
        torch.cuda.empty_cache()
    return validation, test, diagnostics, history, events


def main():
    args = parse()
    labels, indices, released, metadata = matched_data(args)
    args.output.mkdir(parents=True, exist_ok=False)
    metadata["split_sizes"] = dict(zip(PARTITIONS, map(len, indices)))
    metadata["python"] = platform.python_version()
    metadata["status"] = "prepared"
    save_json(args.output / "run.json", metadata)
    pd.concat([pd.DataFrame({"seed": args.seed, "partition": name, "row_index": rows})
               for name, rows in zip(PARTITIONS, indices)]).to_csv(args.output / "split_indices.csv", index=False)
    print("Verified dataset, baseline configuration, feature exclusions and matched splits.")
    if args.prepare_only:
        return

    import torch
    from huggingface_hub import HfApi
    from transformers import AutoTokenizer
    from underthesea import word_tokenize

    device = torch.device("cuda" if args.device == "auto" and torch.cuda.is_available() else
                          "cpu" if args.device == "auto" else args.device)
    if device.type == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA is unavailable in the active environment.")
    revision = args.revision or HfApi().model_info(MODEL_ID).sha
    metadata.update({
        "checkpoint": MODEL_ID, "revision": revision, "device": str(device),
        "precision": args.precision if device.type=="cuda" else "fp32",
        "initial_scale": args.initial_scale if device.type=="cuda" and args.precision=="fp16" else None,
        "medium": args.medium, "gradient_clip": 1.0, "scheduler": None, "optimizer": "AdamW",
        "gpu": torch.cuda.get_device_name(0) if device.type == "cuda" else None,
        "max_length": 256, "epochs": 1 if args.smoke else args.epochs,
        "batch_size": args.batch_size, "gradient_accumulation": args.accumulate,
        "learning_rate": 2e-5, "weight_decay": 0.01, "bootstrap": 200,
        "packages": {pkg: version(pkg) for pkg in
                     ("torch", "transformers", "underthesea", "huggingface_hub", "numpy", "pandas", "scikit-learn")},
        "status": "loading_tokenizer",
    })
    save_json(args.output / "run.json", metadata)
    try:
        tokenizer = AutoTokenizer.from_pretrained(MODEL_ID, revision=revision, trust_remote_code=False)
    except OSError as exc:
        metadata.update(status="failed", failed_stage="loading_tokenizer",
                        error_type=type(exc.__cause__ or exc).__name__)
        save_json(args.output / "run.json", metadata)
        raise
    metadata.update(status="training", tokenizer=type(tokenizer).__name__)
    save_json(args.output / "run.json", metadata)

    steps = []
    metrics, diagnostics, histories, probability = [], [], [], {}
    validation_rows, test_rows = indices[1:]
    for condition in CONDITIONS:
        print(f"Training {condition} on {device}", flush=True)
        val, test, stats, history, events = fit_predict(
            args, revision, tokenizer, segment_vi, released[condition], indices, labels, device
        )
        threshold = choose_threshold(labels[validation_rows], val)
        metrics.append({"task": "geography", "model": "PhoBERT", "seed": args.seed,
                        "condition": condition, "fit_condition": condition,
                        **measure(labels[test_rows], test, threshold)})
        for name, rows, probs in (("validation", validation_rows, val), ("test", test_rows, test)):
            probability.setdefault(name, []).append(pd.DataFrame({
                "task": "geography", "model": "PhoBERT", "seed": args.seed,
                "fit_condition": condition, "row_index": rows, "label": labels[rows],
                "probability": probs, "threshold": threshold,
            }))
        diagnostics.extend({"condition": condition, **stat} for stat in stats)
        steps.extend({"condition": condition, **event} for event in events)
        histories.extend({"condition": condition, **entry} for entry in history)
    pd.DataFrame(metrics).to_csv(args.output / "metrics.csv", index=False)
    for name, frames in probability.items():
        pd.concat(frames, ignore_index=True).to_csv(args.output / f"{name}_probabilities.csv.gz", index=False)
    raw, full = [item.probability.to_numpy() for item in probability["test"]]
    interval = paired_auc_interval(labels[test_rows], raw, full, args.seed, 200)
    pd.DataFrame([{"model": "PhoBERT", "seed": args.seed, **interval}]).to_csv(
        args.output / "paired_auc_intervals.csv", index=False
    )
    pd.DataFrame(diagnostics).to_csv(args.output / "serialization_diagnostics.csv", index=False)
    pd.DataFrame(steps).to_csv(args.output / "optimizer_steps.csv", index=False)
    pd.DataFrame(histories).to_csv(args.output / "training_history.csv", index=False)
    metadata["status"] = "complete"
    save_json(args.output / "run.json", metadata)
    print(f"Complete: {args.output}")


if __name__ == "__main__":
    main()
