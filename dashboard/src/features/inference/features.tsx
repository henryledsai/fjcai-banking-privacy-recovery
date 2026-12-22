import { Eye, EyeOff, LockKeyhole } from "lucide-react";
import { useState } from "react";
import { meta, matrix, type Attribute } from "./model";
const operations: Record<string, string> = {
  noise: "Nhiễu nhân",
  derived: "Dẫn xuất",
  token: "Token nhất quán",
  retained: "Giữ",
  "epoch days": "Ngày từ epoch",
};
export function Visibility({ a }: { a: Attribute }) {
  const [filter, set] = useState("Tất cả");
  const fields = matrix(a);
  const selected = fields.filter(
    (f) => filter === "Tất cả" || f.seen === (filter === "Quan sát"),
  );
  return (
    <section className="box pad visibility" id="visibility">
      <div className="infHead">
        <h2>Thông tin mô hình được thấy</h2>
        <span className="phase">B4 · {a.schema}</span>
      </div>
      <p>{meta[a.task].reason}</p>
      <div className="chips">
        {fields
          .filter(
            (f) => f.status === "Nguồn nhãn" || f.status === "Phụ thuộc nhãn",
          )
          .map((f) => (
            <span key={f.field}>
              <LockKeyhole size={14} />
              {f.field} · {f.status}
            </span>
          ))}
      </div>
      <p className="source">
        Mô hình nhận cùng danh sách trường ở Raw và Full V1. Hai nhãn gốc, định
        danh, digest và ánh xạ token đều không được cấp cho mô hình. Trường bị
        chặn vẫn có thể được dùng riêng để tạo nhãn.
      </p>
      <details>
        <summary>Ma trận quan sát · {a.fields.length} trường đầu vào</summary>
        <div className="toolbar">
          {["Tất cả", "Quan sát", "Bị chặn"].map((s) => (
            <button
              className="minor"
              key={s}
              aria-pressed={filter === s}
              onClick={() => set(s)}
            >
              {s}
            </button>
          ))}
          {selected.length} mục
        </div>
        <div tabIndex={0} className="scroll">
          <table>
            <thead>
              <tr>
                {[
                  "Trường",
                  "Quyền quan sát",
                  "Raw",
                  "Full V1",
                  "Phụ thuộc / nguồn",
                ].map((t) => (
                  <th key={t}>{t}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {selected.map((f) => (
                <tr key={f.field}>
                  <td>{f.field}</td>
                  <td>
                    <span className={"tag " + (f.seen ? "" : "absent")}>
                      {f.seen ? <Eye size={13} /> : <EyeOff size={13} />}{" "}
                      {f.status}
                    </span>
                  </td>
                  <td>
                    {!f.seen
                      ? "Chặn"
                      : f.parents
                        ? "Dẫn xuất"
                        : f.Full === "epoch days"
                          ? "Ngày từ epoch"
                          : "Gốc"}
                  </td>
                  <td>{f.seen ? operations[f.Full] : "Chặn"}</td>
                  <td>
                    {f.parents?.replaceAll("|", ", ") ??
                      (f.unknown
                        ? "Chưa rõ nguồn"
                        : f.Full === "absent"
                          ? "Chính sách"
                          : "CSV tổng hợp")}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="source">
          Danh mục gồm cả các mục bị loại. “Ngoài schema” không đồng nghĩa với
          “phụ thuộc nhãn”. Dẫn xuất Full V1 dùng giá trị sau biến đổi.
        </p>
      </details>
    </section>
  );
}
