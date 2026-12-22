import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import fs from "node:fs";
const definitions = [
  ["Geographic", "geography", "origin_province", 26, 2],
  ["Gender", "gender", "gender", 14, 2],
  ["Age Group", "age", "age", 14, 2],
  ["Encoded Marital Status", "married", "married", 13, 4],
  ["Occupation", "occupation", "occupation", 13, 10],
  ["Balance Group", "balance", "balance", 12, 2],
];
export function inference(d, root, copy) {
  const file = "baselines.csv";
  const bytes = fs.readFileSync(
    root === "evidence"
      ? root + "/" + file
      : "../runs/extended_attribute_b3_3_official/" + file,
  );
  assert.equal(
    createHash("sha256").update(bytes).digest("hex"),
    "6a8628948bd276d7ebd01b27bf8a3dc89c1213819928c76674045296a2cbd762",
  );
  copy.set(file, bytes);
  // This pinned aggregate contains only unquoted identifiers and numeric columns.
  const [header, ...values] = bytes.toString().trim().split(/\r?\n/);
  const index = header.split(",").indexOf("macro_f1");
  const baselines = values.map((line) => {
    const cells = line.split(",");
    return {
      task: cells[0],
      seed: Number(cells[1]),
      kind: cells[2],
      value: cells[index] ? Number(cells[index]) : null,
    };
  });
  const { schemas, scores } = d.six_attribute_evaluation;
  const { results, pairs } = d.v1_benchmark;
  const { primary, classes, secondary } = d.residual_privacy_assessment;
  return definitions.map(([target, task, blocked, n, k]) => {
    const fields = schemas
      .filter((s) => s.target === target)
      .sort((a, b) => a.position - b.position)
      .map((r) => r.field);
    assert.equal(new Set(fields).size, n);
    assert(
      !fields.includes(blocked) &&
        !fields.includes("id") &&
        !fields.includes("exit"),
    );
    if (task === "balance") assert(!fields.includes("balance_income_ratio"));
    const subset = results.filter((r) => r.target === target);
    const metric = k === 2 ? "roc_auc" : "macro_f1";
    const groups = scores.filter((r) => r.target === target);
    assert.equal(subset.length, 60);
    assert.equal(groups.length, 20);
    assert.equal(pairs.filter((p) => p.target === target).length, 30);
    assert(
      subset.every(
        (r) =>
          r.primary_metric === metric && r.feature_schema.endsWith("_" + n),
      ),
    );
    const { reference, majority, random_train_prior } = groups[0];
    assert(
      groups.every((r) => r.reference === reference && r.majority === majority),
    );
    assert.equal(reference, k === 2 ? 0.5 : random_train_prior);
    const thresholds = [...new Set(subset.map((r) => r.seed))]
      .sort()
      .map((seed) => {
        const defs = new Set(
          subset.filter((r) => r.seed === seed).map((r) => r.target_definition),
        );
        assert.equal(defs.size, 1);
        const definition = [...defs][0];
        const median =
          task === "balance" ? Number(definition.split(" ").at(-1)) : null;
        if (task === "balance") assert(Number.isFinite(median));
        const find = (kind) =>
          baselines.find(
            (b) => b.task === task && b.seed === seed && b.kind === kind,
          )?.value;
        return {
          seed,
          median,
          reference: k === 2 ? reference : find("random_train_prior"),
          majority: k === 2 ? majority : find("majority"),
        };
      });
    for (const key of ["reference", "majority"])
      assert(
        Math.abs(
          thresholds.reduce((a, b) => a + b[key], 0) / thresholds.length -
            groups[0][key],
        ) < 1e-12,
      );
    const residual = primary
      .filter(
        (r) => r.task === task && r.reference === "none" && r.metric === metric,
      )
      .map(({ method, mean, lo, hi, count, valid }) => ({
        method,
        mean,
        lo,
        hi,
        count,
        valid,
      }));
    assert.equal(residual.length, 5);
    const perClass = classes
      .filter((r) => r.task === task && ["LR", "HGB"].includes(r.method))
      .map(({ method, label, support, predicted, f1, recall, class_id }) => ({
        method,
        label,
        support,
        predicted,
        f1,
        recall,
        class_id,
      }));
    assert.equal(perClass.length, 2 * k);
    const diagnostics = secondary
      .filter((r) => r.task === task && ["LR", "HGB"].includes(r.method))
      .map(({ method, accuracy, balanced_accuracy }) => ({
        method,
        accuracy,
        balanced_accuracy,
      }));
    return {
      target,
      task,
      blocked,
      fields,
      metric,
      k,
      reference,
      majority,
      thresholds,
      residual,
      perClass,
      diagnostics,
      schema: subset[0].feature_schema,
    };
  });
}
