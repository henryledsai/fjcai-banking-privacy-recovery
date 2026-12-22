"use client";
import { Suspense, useState } from "react";
import { useSearchParams } from "next/navigation";
import { RotateCcw } from "lucide-react";
import { Cite } from "@/features/methodology/evidence";
import b from "@/lib/data/benchmark.json";
import { ScientificNote } from "@/components/research";
import { signed, number } from "@/lib/formatting";
import { ChartTools } from "@/components/charts";
import { Paired, short } from "@/components/charts/paired";
import {
  rows,
  uniq,
  targets,
  metric,
  label,
  all,
  seeds,
  defaults,
  views,
  sorts,
  select,
  parse,
  summarize,
  display,
  type Filter,
} from "./model";
import { Forest, Stability, Heat, Results } from "./views";
export default function Benchmark() {
  return (
    <Suspense fallback={<p>Đang đọc B4…</p>}>
      <Explorer />
    </Suspense>
  );
}
function Explorer() {
  const params = useSearchParams();
  const f = parse(new URLSearchParams(params.toString()));
  const [labels, toggle] = useState(false);
  const [wide, zoom] = useState(false),
    [hidden, hide] = useState<string[]>([]);
  function apply(change: Partial<Filter>, reset = false) {
    const next = { ...f, ...change };
    const url = new URL(location.href);
    url.search = "";
    for (const k of Object.keys(defaults) as (keyof Filter)[])
      if (next[k] !== defaults[k]) url.searchParams.set(k, next[k]);
    window.history.replaceState(null, "", url);
    if (reset) {
      hide([]);
      zoom(false);
    }
  }
  const selected = select(f),
    points = summarize(selected, f.sort);
  const visible = points.filter((p) => !hidden.includes(p.method));
  const best = points.reduce((a, p) =>
    Math.max(p.raw ?? -1, p.full ?? -1) > Math.max(a.raw ?? -1, a.full ?? -1)
      ? p
      : a,
  );
  const m = metric(f.target),
    both = f.condition === all;
  const pool = uniq(
    select({ ...f, pooling: all })
      .map((r) => r.pooling)
      .filter((v): v is string => v !== null),
  );
  const methods = uniq(
    select({ ...f, method: all, pooling: all }).map((r) => r.method),
  );
  const change = (key: keyof Filter, x: string) => {
    if (key === "family") apply({ family: x, method: all, pooling: all }, true);
    else if (key === "method") apply({ method: x, pooling: all }, true);
    else if (key === "condition")
      apply({ condition: x, sort: x === all ? "Raw" : x }, true);
    else apply({ [key]: x }, key !== "sort" && key !== "view");
  };
  function field(
    k: keyof Filter,
    name: string,
    opts: string[],
    disabled = false,
  ) {
    return (
      <label>
        {name}
        <select
          aria-label={name}
          disabled={disabled}
          value={f[k]}
          onChange={(e) => change(k, e.target.value)}
        >
          {opts.map((x) => (
            <option value={x} key={x}>
              {k === "pooling" && disabled
                ? "Không áp dụng"
                : k === "condition" && x === all
                  ? "Raw + Full"
                  : x}
            </option>
          ))}
        </select>
      </label>
    );
  }
  return (
    <div className="d3 bench">
      <div className="heading">
        <h1>So sánh mô hình</h1>
        <a className="minor" href="#chart">
          Xem biểu đồ ↓
        </a>
      </div>
      <p className="title">
        Benchmark V1 · {targets.length} đích ·{" "}
        {uniq(rows.map((r) => r.family)).length} họ mô hình ·{" "}
        {uniq(rows.map((r) => r.method)).length} phương pháp · {b.pairs.length}{" "}
        cặp Raw–Full
      </p>
      <section className="box pad filterGrid">
        {field("target", "Thuộc tính", targets)}
        {field("family", "Họ mô hình", [
          all,
          ...uniq(rows.map((r) => r.family)),
        ])}
        {field("method", "Phương pháp", [all, ...methods])}
        {field("pooling", "Pooling", [all, ...pool], !pool.length)}
        {field("condition", "Điều kiện", [all, "Raw", "Full"])}
        {field("seed", "Seed", [all, ...seeds])}
        <label>
          Chỉ số chính
          <select
            aria-label="Chỉ số chính"
            value={m}
            onChange={(e) =>
              apply(
                { target: targets.find((t) => metric(t) === e.target.value)! },
                true,
              )
            }
          >
            {uniq(rows.map((r) => r.primary_metric)).map((x) => (
              <option value={x} key={x}>
                {label(x)}
              </option>
            ))}
          </select>
        </label>
        <button className="minor" onClick={() => apply(defaults, true)}>
          <RotateCcw size={14} /> Đặt lại
        </button>
      </section>
      <p className="source hint">
        Đổi chỉ số sẽ chọn đích tương thích đầu tiên. Pooling chỉ áp dụng cho
        encoder đóng băng. Bộ lọc được lưu trên URL.
      </p>
      <section className="box summaryRow">
        {[
          ["Tổ hợp", selected.length + " / " + rows.length],
          ["Cao nhất quan sát", short(best.method)],
          ["Raw", display(best.raw)],
          ["Full V1", display(best.full)],
          ["Δ Full − Raw", best.delta === null ? "N/A" : signed(best.delta)],
          ["Seed", uniq(selected.map((r) => r.seed)).join(", ")],
        ].map(([k, v]) => (
          <div key={k}>
            {k}
            <strong>
              {(k === "Raw" && best.raw !== null) ||
              (k === "Full V1" && best.full !== null) ||
              (k.startsWith("Δ") && best.delta !== null && f.seed !== all) ? (
                <Cite
                  id={[
                    f.target,
                    best.method,
                    k === "Raw" ? "Raw" : k === "Full V1" ? "Full" : "",
                    f.seed,
                  ].join("|")}
                >
                  {v}
                </Cite>
              ) : (
                v
              )}
            </strong>
          </div>
        ))}
      </section>
      <p className="source hint">
        Thứ hạng mô tả theo điểm cao nhất trong các điều kiện đã chọn. Ba cột
        điểm cùng thuộc một phương pháp. Chưa kiểm định ưu thế thống kê.
      </p>
      <div className="tabs" id="chart">
        {views.map((t) => (
          <button
            key={t}
            aria-pressed={f.view === t}
            onClick={() => change("view", t)}
          >
            {t}
          </button>
        ))}
      </div>
      <section className="box pad viz">
        <div className="heading">
          <h2>
            {f.view === views[3] ? "Nhóm đích tương thích" : f.target} ·{" "}
            {label(m)}
          </h2>
          <span className="phase">
            B4 · {f.seed === all ? "Tất cả seed" : "Seed " + f.seed}
          </span>
        </div>
        {f.view === views[0] ? (
          <>
            <div className="toolbar">
              {f.condition !== "Full" && <span className="rawKey">Raw</span>}
              {f.condition !== "Raw" && (
                <span className="fullKey">Full V1</span>
              )}
              {field("sort", "Sắp xếp", both ? sorts : [f.condition], !both)}
              <button className="minor" onClick={() => zoom(!wide)}>
                {wide ? "Thu phóng" : "Trục 0–1"}
              </button>
              <details className="chooser">
                <summary>
                  Hiện {visible.length}/{points.length}
                </summary>
                <div>
                  {points.map((p) => (
                    <label key={p.method}>
                      <input
                        type="checkbox"
                        checked={!hidden.includes(p.method)}
                        disabled={
                          visible.length === 1 && visible[0].method === p.method
                        }
                        onChange={() =>
                          hide(
                            hidden.includes(p.method)
                              ? hidden.filter((x) => x !== p.method)
                              : [...hidden, p.method],
                          )
                        }
                      />
                      {p.method}
                    </label>
                  ))}
                  <button className="minor" onClick={() => hide([])}>
                    Hiện tất cả
                  </button>
                </div>
              </details>
            </div>
            <ChartTools labels={labels} toggle={toggle} />
            <Paired
              labels={labels}
              rows={visible}
              wide={wide}
              auc={m === "roc_auc"}
            />
            <ScientificNote>
              {wide ? "Trục đầy đủ 0–1" : "Trục thu phóng"} ·{" "}
              {f.seed === all
                ? "Trung bình ± SD mẫu của " + seeds.length + " seed"
                : "Điểm một seed, không tính SD"}
              .{" "}
              {both
                ? "Đường nối biểu thị cặp cùng phương pháp."
                : "Chọn Raw + Full để tính Δ."}{" "}
              Ẩn điểm chỉ thay đổi biểu đồ.
            </ScientificNote>
          </>
        ) : f.view === views[1] ? (
          <Forest data={selected} />
        ) : f.view === views[2] ? (
          <Stability data={selected} />
        ) : f.view === views[3] ? (
          <Heat f={f} />
        ) : (
          <Results key={params.toString()} data={selected} />
        )}
      </section>
      <details className="box pad protocol">
        <summary>Giao thức và ngoại lệ B4</summary>
        <p>
          {b.groups} nhóm thống kê, {b.pairs.filter((p) => p.upper < 0).length}{" "}
          CI âm, {b.pairs.filter((p) => p.lower <= 0 && p.upper >= 0).length} CI
          chứa 0 và {b.pairs.filter((p) => p.lower > 0).length} CI dương trong
          toàn bộ B4. LR và HGB dùng dữ liệu bảng. Bốn họ Transformer dùng
          frozen encoder + linear probe (First hoặc Mean). mDeBERTa-v3 (giao
          thức V2) và probe phục hồi có ngoại lệ trần max_iter ={" "}
          {number(Math.max(...rows.map((r) => r.max_iter)))}. Có{" "}
          {rows.filter((r) => r.recovered).length} probe phục hồi ở ViDeBERTa và
          XLM-R, đã tính trong kết quả chính. Xem protocol version và recovered
          trong bảng.
        </p>
        <p>
          Không cộng pilot, lần fit lỗi, fine-tuning chẩn đoán PhoBERT,
          ViDeBERTa hay {b.ablation} ablation monthly_ir. B4 không đánh giá
          Candidate A. Không đối chiếu trực tiếp với C5.3.
        </p>
      </details>
    </div>
  );
}
