"use client";
import { useState } from "react";
import { Cite } from "@/features/methodology/evidence";
import katex from "katex";
import "katex/dist/katex.min.css";
import { ArrowRight } from "lucide-react";
import { icons, steps, equations } from "./details";
import data from "@/lib/data/pipeline.json";
import { ScientificNote } from "@/components/research";
const statuses = ["Active", "Modified", "Skipped", "Excluded"];
const policy = [0, 1, 2, 3, 0, 1, 1, 0];
const versions = ["V1 Full", "V2 Candidate A", "So sánh V1 / V2"];
const labels: Record<string, string> = {
  Active: "Áp dụng",
  Modified: "Thay đổi",
  Skipped: "Bỏ qua",
  Excluded: "Đã loại",
  absent: "Loại",
  token: "Token hóa",
  noise: "Nhiễu",
  retained: "Giữ",
  derived: "Dẫn xuất",
  "epoch days": "Đổi ngày",
};
function Badge({ code }: { code: string }) {
  return (
    <span className={"tag " + code.split(" ")[0]}>{labels[code] ?? code}</span>
  );
}
function Matrix() {
  const [filter, set] = useState("Tất cả"),
    [query, search] = useState("");
  const rows = data.fields.filter(
    (r) =>
      r.field.includes(query.trim().toLowerCase()) &&
      (
        {
          "Giữ ở A": r.V2 !== "absent",
          "Loại khỏi V1 khi sang A": r.Full !== "absent" && r.V2 === "absent",
          "Loại ở cả hai": r.Full === "absent",
          "Token hóa": r.Full === "token",
          Nhiễu: r.Full === "noise",
          "Dẫn xuất": !!r.parents,
          "Chưa rõ nguồn": r.unknown,
          "Nguồn của A": !r.parents && r.V2 !== "absent",
          "Controlled Balance": r.control !== "absent",
        } as Record<string, boolean>
      )[filter] !== false,
  );
  return (
    <section className="box pad matrix" id="matrix">
      <h2>Ma trận phát hành đặc trưng</h2>
      <p className="source">
        C6 · Chính sách theo tên trường. Danh mục bao gồm cả nhãn, khóa và ánh
        xạ bị loại. “Giữ ở A” gồm cả trường đã biến đổi.
      </p>
      <div className="toolbar">
        <input
          type="search"
          aria-label="Tên trường"
          placeholder="Tìm tên trường…"
          value={query}
          onChange={(e) => search(e.target.value)}
        />
        <select
          aria-label="Bộ lọc trường"
          value={filter}
          onChange={(e) => set(e.target.value)}
        >
          {[
            "Tất cả",
            "Giữ ở A",
            "Loại khỏi V1 khi sang A",
            "Loại ở cả hai",
            "Nguồn của A",
            "Controlled Balance",
            "Token hóa",
            "Nhiễu",
            "Dẫn xuất",
            "Chưa rõ nguồn",
          ].map((x) => (
            <option key={x}>{x}</option>
          ))}
        </select>
        <span>
          {rows.length} / {data.fields.length} mục
        </span>
        <button
          className="minor"
          onClick={() => {
            set("Tất cả");
            search("");
          }}
        >
          Đặt lại
        </button>
      </div>
      <div tabIndex={0} className="scroll">
        <table>
          <thead>
            <tr>
              {[
                "Trường",
                "Full V1",
                "Candidate A",
                "Controlled Balance",
                "Nguồn / đầu vào",
              ].map((h) => (
                <th key={h}>{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.field}>
                <td>{r.field}</td>
                {[r.Full, r.V2, r.control].map((s, i) => (
                  <td key={i}>
                    <Badge code={s} />
                  </td>
                ))}
                <td>
                  {r.unknown ? (
                    <Badge code="Chưa rõ nguồn" />
                  ) : (
                    (r.parents?.split("|").join(", ") ??
                    (r.Full === "absent" ? "Chính sách loại" : "CSV tổng hợp"))
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {!rows.length && <p>Không có trường phù hợp.</p>}
    </section>
  );
}
export default function Pipeline() {
  const [v, choose] = useState(2),
    [index, pick] = useState(1);
  const [eng, goal, input, output, a, b, fields, algorithm, limit, source] =
    steps[index];
  const [full, release, controlled, inputs] = data.counts;
  return (
    <div className="d3">
      <div className="heading">
        <h1>Kiến trúc bảo vệ dữ liệu</h1>
        <a className="minor" href="#matrix">
          Ma trận trường ↓
        </a>
      </div>
      <p className="title">
        Modular Pipeline · {data.modules.length} trách nhiệm theo thứ tự C6. Sơ
        đồ mô tả chính sách đã nghiên cứu, không thực thi trực tiếp.
      </p>
      <div className="box strip">
        <div className="segments">
          {versions.map((x, i) => (
            <button key={x} aria-pressed={v === i} onClick={() => choose(i)}>
              {x}
            </button>
          ))}
        </div>
        <strong>
          {v !== 1 && "V1 · " + full}
          {v === 2 ? " → " : ""}
          {v !== 0 &&
            "A · " +
              release +
              " (" +
              inputs +
              " nguồn + " +
              (release - inputs) +
              " dẫn xuất)"}
        </strong>
      </div>
      <div className="explore">
        <section className="box pad flow">
          <h2>Luồng xử lý</h2>
          <p className="source">
            Chọn một bước để xem thuật toán và bằng chứng.
          </p>
          {data.modules.map((m, i) => {
            const Icon = icons[i];
            return (
              <button
                className="step"
                key={m.position}
                aria-pressed={index === i}
                onClick={() => pick(i)}
              >
                <span className="stepIcon">
                  <Icon size={19} />
                </span>
                <span>
                  <b>
                    {m.position}. {m.module}
                  </b>
                  <small>{steps[i][1]}</small>
                </span>
                <span className="states">
                  {v !== 1 && (
                    <span>
                      V1 <Badge code="Active" />
                    </span>
                  )}
                  {v !== 0 && (
                    <span>
                      V2 <Badge code={statuses[policy[i]]} />
                    </span>
                  )}
                </span>
              </button>
            );
          })}
        </section>
        <section className="box pad detail" aria-live="polite">
          <div className="phase">
            {index + 1} / {steps.length} · {eng}
          </div>
          <h2>
            <Cite id={"module" + index}>{data.modules[index].module}</Cite>
          </h2>
          <p>{goal}</p>
          <div className="io">
            <span>
              <small>Đầu vào</small>
              {input}
            </span>
            <ArrowRight size={17} />
            <span>
              <small>Đầu ra</small>
              {output}
            </span>
          </div>
          {v !== 1 && (
            <p className="policy">
              <b>Full V1</b>
              {a}
            </p>
          )}
          {v !== 0 && (
            <p className="policy candidate">
              <b>V2 Candidate A</b>
              {b} <small>({data.modules[index].candidate})</small>
            </p>
          )}
          <b>Quy tắc xử lý</b>
          <p>{algorithm}</p>
          {equations[index]?.map((eq) => (
            <div
              className="math"
              key={eq}
              dangerouslySetInnerHTML={{
                __html: katex.renderToString(eq, { throwOnError: true }),
              }}
            />
          ))}
          <b>Trường liên quan</b>
          <p className="source">{fields}</p>
          <ScientificNote>{limit}</ScientificNote>
          <p className="source">Nguồn · {source} · C6 / Modular Pipeline</p>
        </section>
      </div>
      <section className="box pad">
        <h2>Đọc trạng thái kiến trúc</h2>
        <p>
          Active · áp dụng. Modified · thay đổi chính sách, schema hoặc giao
          thức. Skipped · bỏ qua thao tác. Excluded · đầu vào đã bị loại. Một
          hàm có thể đảm nhiệm nhiều bước. Bước đánh giá và báo cáo thuộc nghiên
          cứu lịch sử.
        </p>
        <p className="source">
          C5.3 · Controlled Balance có {controlled} trường. Chặn balance trước
          khi tạo biến nên không có balance_income_ratio. Đây là nhánh kiểm soát
          theo mục đích, không phải phiên bản pipeline mới.
        </p>
      </section>
      <Matrix />
    </div>
  );
}
