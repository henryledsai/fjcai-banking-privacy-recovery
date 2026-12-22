import { useState } from "react";
import { Maximize2, Minimize2 } from "lucide-react";
import Link from "next/link";
import { Paired, short } from "@/components/charts/paired";
import { ScientificNote } from "@/components/research";
import { number, sample, signed } from "@/lib/formatting";
import { Forest } from "../benchmark/views";
import { label, stats } from "../benchmark/model";
import { type View, all, link, seeds, view } from "./model";
const fmt = (v: number, sd: number | null) =>
  sd === null ? number(v, 6) : sample(v, sd);
export function Finding({ v }: { v: View }) {
  const { data, a, pairs, points, full, seed } = v;
  if (a.task === "occupation") {
    const probes = pairs.filter((p) =>
      data.some((r) => r.method === p.method && r.method_type === "Frozen"),
    );
    return (
      <>
        {probes.filter((r) => r.delta < 0).length}/{probes.length} cặp
        Transformer đóng băng giảm Macro F1.{" "}
        {points
          .filter((p) =>
            data.some(
              (r) => r.method === p.method && r.method_type === "Tabular",
            ),
          )
          .map((p) => short(p.method) + " " + signed(p.delta!))
          .join(" · ")}{" "}
        (Δ Full − Raw).
      </>
    );
  }
  if (a.task === "married") {
    const rows = data.filter((r) => r.condition === "Full");
    const avg = (k: "accuracy" | "balanced_accuracy") =>
      stats(rows.flatMap((r) => (r[k] === null ? [] : [r[k]]))).avg;
    const accuracy = avg("accuracy"),
      ba = avg("balanced_accuracy");
    if (accuracy !== null && ba !== null)
      return (
        <>
          Trung bình các phương pháp Full V1 có accuracy {number(accuracy, 4)},
          nhưng balanced accuracy chỉ {number(ba, 4)}. Cần đọc Macro F1 vì các
          lớp không cân bằng.
        </>
      );
  }
  const drop = points.reduce((x, y) => (x.delta! < y.delta! ? x : y));
  return (
    <>
      {short(full.method)} có điểm Full V1 cao nhất quan sát được
      {seed === all ? " theo trung bình seed" : ""}.{" "}
      {drop.delta! < 0 ? "Mức giảm lớn nhất" : "Hiệu nhỏ nhất"} thuộc{" "}
      {short(drop.method)} ({signed(drop.delta!)}). Không suy ra ưu thế thống kê
      từ thứ hạng.
    </>
  );
}
export function Compare({ v }: { v: View }) {
  const [wide, setWide] = useState(false),
    [values, setValues] = useState(true),
    [large, enlarge] = useState(false);
  const { a, points, base, seed } = v;
  return (
    <section
      className={"box pad compare" + (large ? " enlarged" : "")}
      id="comparison"
    >
      <div className="infHead">
        <h2>Trước và sau bảo vệ</h2>
        <span className="phase">B4 · {label(a.metric)}</span>
      </div>
      <p className="source">
        {a.target} ·{" "}
        {seed === all
          ? "Trung bình ± SD mẫu của " + seeds.length + " seed"
          : "Seed " + seed + " · không tính SD"}{" "}
        · Sắp theo Full V1
      </p>
      <div className="toolbar">
        <span className="rawKey">Raw</span>
        <span className="fullKey">Full V1</span>
        <span className="refKey">Mốc {number(base.reference, 4)}</span>
        <button
          className="minor"
          aria-pressed={wide}
          onClick={() => setWide(!wide)}
        >
          {wide ? "Thu phóng" : "Trục 0–1"}
        </button>
        <button
          className="minor"
          aria-pressed={values}
          onClick={() => setValues(!values)}
        >
          Nhãn số
        </button>
        <button
          className="minor"
          aria-label="Phóng to biểu đồ"
          aria-pressed={large}
          onClick={() => enlarge(!large)}
        >
          {large ? <Minimize2 size={15} /> : <Maximize2 size={15} />}
        </button>
      </div>
      <div className="infPlot">
        <div className="graph">
          <Paired
            rows={points}
            wide={wide}
            auc={a.k === 2}
            baseline={base.reference}
          />
        </div>
        {values && (
          <div className="deltaLabels">
            {points.map((r) => (
              <span key={r.method}>
                <em>{short(r.method)} </em>
                {signed(r.delta!, 6)}
              </span>
            ))}
            <b>Δ</b>
          </div>
        )}
      </div>
      <ScientificNote>
        <Finding v={v} />
      </ScientificNote>
      <p className="source">
        {wide ? "Trục 0–1" : "Trục thu phóng"} · Δ = Full − Raw. Hai điểm lệch
        dọc để dễ phân biệt. Đọc giá trị theo trục ngang.
      </p>
      <details className="pairTable">
        <summary>Bảng điểm và độ lệch chuẩn</summary>
        <div tabIndex={0} className="scroll">
          <table>
            <thead>
              <tr>
                <th>Phương pháp</th>
                <th>Raw</th>
                <th>Full V1</th>
                <th>Δ</th>
              </tr>
            </thead>
            <tbody>
              {points.map((r) => (
                <tr key={r.method}>
                  <td>
                    <Link href={link(v, r.method)}>{r.method}</Link>
                  </td>
                  <td>{fmt(r.raw!, r.rawSD)}</td>
                  <td>{fmt(r.full!, r.fullSD)}</td>
                  <td>{signed(r.delta!)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </details>
    </section>
  );
}
export function Evidence({ v }: { v: View }) {
  const { pairs, data, points, a } = v;
  const series = seeds.map((s) => view(a.target, s).pairs);
  const neg = pairs.filter((r) => r.upper < 0).length,
    zero = pairs.filter((r) => r.lower <= 0 && r.upper >= 0).length;
  return (
    <section className="box pad stability">
      <div className="infHead">
        <h2>Độ ổn định và bằng chứng bootstrap</h2>
        <span className="phase">B4 · {a.target}</span>
      </div>
      <p>
        {neg}/{pairs.length} khoảng hoàn toàn âm, {zero} chứa 0 và{" "}
        {pairs.length - neg - zero} hoàn toàn dương. Mỗi cặp dùng{" "}
        {number(pairs[0].bootstrap_repetitions)} lượt lấy mẫu lại. Khoảng chứa 0
        không chứng minh tương đương.
      </p>
      <details>
        <summary>Hiệu theo seed · Δ {label(a.metric)}</summary>
        <div tabIndex={0} className="scroll">
          <table className="deltaHeat">
            <thead>
              <tr>
                <th>Phương pháp</th>
                {seeds.map((s) => (
                  <th key={s}>Seed {s}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {points.map((row) => (
                <tr key={row.method}>
                  <td>{row.method}</td>
                  {seeds.map((s, i) => {
                    const p = series[i].find((x) => x.method === row.method);
                    return (
                      <td key={s} className={p && p.delta < 0 ? "down" : "up"}>
                        {p ? signed(p.delta) : "N/A"}
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="source">
          Luôn hiển thị cả ba seed. Dấu âm là điểm Full thấp hơn Raw trên cùng
          phân hoạch. Các cột không phải chuỗi thời gian.
        </p>
      </details>
      <details>
        <summary>
          Khoảng tin cậy 95% theo cặp ·{" "}
          {v.seed === all ? "mọi seed" : "seed " + v.seed}
        </summary>
        <Forest data={data} />
      </details>
    </section>
  );
}
