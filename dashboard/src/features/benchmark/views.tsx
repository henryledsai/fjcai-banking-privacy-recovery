"use client";
import { useState } from "react";
import { number, signed, sample } from "@/lib/formatting";
import { short } from "@/components/charts/paired";
import { ScientificNote } from "@/components/research";
import {
  type Row,
  type Filter,
  display,
  all,
  select,
  stats,
  uniq,
  columns,
  ordered,
  cell,
  csv,
  paginate,
  intervals,
  heatTargets,
} from "./model";
export function Forest({ data }: { data: Row[] }) {
  const pairs = intervals(data).sort(
    (a, b) => a.method.localeCompare(b.method) || a.seed - b.seed,
  );
  if (!pairs.length)
    return (
      <p className="source">Chọn cả hai điều kiện để xem khoảng ghép cặp.</p>
    );
  const bound =
    Math.max(...pairs.flatMap((p) => [Math.abs(p.lower), Math.abs(p.upper)])) *
    1.06;
  const pos = (x: number) => 50 + (x / bound) * 50 + "%";
  return (
    <>
      <ScientificNote>
        Δ Full − Raw · CI 95% bootstrap ghép cặp phân tầng theo lớp cho từng
        seed. Khoảng chứa 0 chưa chứng minh tương đương. Không gộp cận.
      </ScientificNote>
      <div className="toolbar">
        <b>{pairs.length} cặp</b>
        <span className="tag">
          {pairs.filter((p) => p.upper < 0).length} CI âm
        </span>
        <span>
          {pairs.filter((p) => p.lower <= 0 && p.upper >= 0).length} CI chứa 0
        </span>
        <span>{pairs.filter((p) => p.lower > 0).length} CI dương</span>
      </div>
      <div tabIndex={0} className="scroll forest">
        <table>
          <thead>
            <tr>
              <th>Phương pháp</th>
              <th>Seed</th>
              <th className="range">
                <div className="flex justify-between">
                  <span>{signed(-bound, 4)}</span>0
                  <span>{signed(bound, 4)}</span>
                </div>
              </th>
              <th>Δ</th>
              <th>CI 95%</th>
              <th>Lượt</th>
              <th>Dấu CI</th>
            </tr>
          </thead>
          <tbody>
            {pairs.map((p) => (
              <tr key={p.method + p.seed} className={p.ci_class}>
                <td>{short(p.method)}</td>
                <td>{p.seed}</td>
                <td>
                  <div className="rail">
                    <i style={{ left: pos(p.lower), right: pos(-p.upper) }} />
                    <b style={{ left: pos(p.delta) }} />
                  </div>
                </td>
                <td>{signed(p.delta)}</td>
                <td>
                  {number(p.lower, 6)} … {number(p.upper, 6)}
                </td>
                <td>{number(p.bootstrap_repetitions)}</td>
                <td>{p.upper < 0 ? "Âm" : p.lower > 0 ? "Dương" : "Chứa 0"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}
export function Heat({ f }: { f: Filter }) {
  const targets = heatTargets(f.target);
  const methods = uniq(select(f).map((r) => r.method));
  const conditions = f.condition === all ? ["Raw", "Full"] : [f.condition];
  return (
    <>
      <ScientificNote>
        Cùng chỉ số, thang màu 0–1. Mở rộng đích đã chọn sang nhóm tương thích.
        Baseline khác nhau giữa các đích, không xếp hạng rủi ro bằng điểm thô.
      </ScientificNote>
      <div tabIndex={0} className="scroll">
        <table className="heat">
          <thead>
            <tr>
              <th>Phương pháp</th>
              <th>Điều kiện</th>
              {targets.map((t) => (
                <th key={t}>{t}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {methods.map((method) =>
              conditions.map((condition) => (
                <tr key={method + condition}>
                  <td>{short(method)}</td>
                  <td>{condition}</td>
                  {targets.map((target) => {
                    const { avg, sd } = stats(
                      select({ ...f, method, condition, target }).map(
                        (r) => r.score,
                      ),
                    );
                    return (
                      <td
                        key={target}
                        title={
                          avg !== null && sd !== null
                            ? sample(avg, sd)
                            : display(avg)
                        }
                        style={
                          avg === null
                            ? {}
                            : {
                                backgroundColor:
                                  "hsl(177 64% " + (97 - avg * 81) + "%)",
                                color: avg > 0.79 ? "#fff" : "#07263a",
                              }
                        }
                      >
                        {display(avg)}
                      </td>
                    );
                  })}
                </tr>
              )),
            )}
          </tbody>
        </table>
      </div>
    </>
  );
}
export function Stability({ data }: { data: Row[] }) {
  const [choice, choose] = useState("");
  const methods = uniq(data.map((r) => r.method));
  const method = methods.includes(choice) ? choice : methods[0];
  const group = data.filter((r) => r.method === method);
  const min = Math.min(...group.map((r) => r.score)),
    max = Math.max(...group.map((r) => r.score));
  const pad = Math.max(0.001, (max - min) * 0.12);
  const left = Math.max(0, min - pad),
    right = Math.min(1, max + pad);
  return (
    <>
      <div className="toolbar">
        <select
          aria-label="Phương pháp ổn định"
          value={method}
          onChange={(e) => choose(e.target.value)}
        >
          {methods.map((m) => (
            <option key={m}>{m}</option>
          ))}
        </select>
        Điều kiện và seed theo bộ lọc chung.
      </div>
      <p className="source">
        Trục thu phóng {display(left)} – {display(right)}. Các seed là phân
        hoạch riêng, không phải chuỗi thời gian.
      </p>
      {group.map((r) => (
        <div key={r.seed + r.condition} className="stable">
          <span>
            {r.seed} · {r.condition}
          </span>
          <div>
            <i
              className={r.condition}
              style={{ left: (100 * (r.score - left)) / (right - left) + "%" }}
            />
          </div>
          <strong>{display(r.score)}</strong>
        </div>
      ))}
      {uniq(group.map((r) => r.condition)).map((c) => {
        const x = stats(
          group.filter((r) => r.condition === c).map((r) => r.score),
        );
        return (
          <p className="source" key={c}>
            {c} ·{" "}
            {x.sd === null
              ? "Một quan sát, không tính SD"
              : sample(x.avg!, x.sd) + " (mean ± SD mẫu)"}
          </p>
        );
      })}
    </>
  );
}
export function Results({ data }: { data: Row[] }) {
  const [query, search] = useState(""),
    [key, sort] = useState<keyof Row>("method"),
    [asc, direction] = useState(true),
    [page, go] = useState(0);
  const sorted = ordered(data, query, key, asc),
    pages = Math.max(1, Math.ceil(sorted.length / 10));
  function save() {
    const a = document.createElement("a");
    a.download = "B4-filtered.csv";
    a.href = URL.createObjectURL(
      new Blob(["\ufeff", csv(sorted)], { type: "text/csv;charset=utf-8" }),
    );
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  }
  return (
    <>
      <div className="toolbar">
        <input
          aria-label="Tìm kết quả"
          placeholder="Tìm trong kết quả…"
          value={query}
          onChange={(e) => {
            search(e.target.value);
            go(0);
          }}
        />
        <span>{sorted.length} kết quả</span>
        <button disabled={!sorted.length} onClick={save} className="minor">
          Xuất CSV
        </button>
      </div>
      <div tabIndex={0} className="scroll">
        <table>
          <thead>
            <tr>
              {columns.map((c) => (
                <th key={c}>
                  <button
                    onClick={() => {
                      sort(c);
                      direction(c === key ? !asc : true);
                      go(0);
                    }}
                  >
                    {c.replaceAll("_", " ")}{" "}
                    {key === c ? (asc ? "↑" : "↓") : "↕"}
                  </button>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {paginate(sorted, page).map((r) => (
              <tr key={r.method + r.seed + r.condition}>
                {columns.map((k) => (
                  <td key={k}>{cell(r, k)}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {!sorted.length && <p>Không có kết quả phù hợp.</p>}
      <div className="toolbar">
        <button className="minor" disabled={!page} onClick={() => go(page - 1)}>
          Trước
        </button>
        Trang {page + 1} / {pages}
        <button
          className="minor"
          disabled={page + 1 >= pages}
          onClick={() => go(page + 1)}
        >
          Sau
        </button>
        <span>
          N/A · không có giá trị. CSV giữ độ chính xác gốc của mọi dòng đã lọc.
        </span>
      </div>
    </>
  );
}
