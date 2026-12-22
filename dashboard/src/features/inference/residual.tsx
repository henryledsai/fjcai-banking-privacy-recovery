import { number, pct, ci, signed } from "@/lib/formatting";
import { label } from "../benchmark/model";
import { meta, overview, type Attribute } from "./model";
import { ScientificNote } from "@/components/research";
import pipeline from "@/lib/data/pipeline.json";
const names: Record<string, string> = {
  majority: "Lớp đa số",
  prior: "Xác suất train cố định",
  random: "Rút lớp theo tỷ lệ train",
};
export function Residual({ a }: { a: Attribute }) {
  const geography = a.task === "geography",
    balance = a.task === "balance";
  const hgb = a.residual.find((r) => r.method === "HGB")!;
  const allowed = pipeline.fields
    .filter((f) => (balance ? f.control : f.V2) !== "absent")
    .map((f) => f.field);
  return (
    <section className="box pad residual" id="residual">
      <div className="infHead">
        <h2>Rủi ro còn lại với Candidate A</h2>
        <span className="phase">C5.3 · {a.target}</span>
      </div>
      <p className="source">
        Đánh giá nội bộ · {number(overview.eligible)} dòng · {hgb.count} outer
        fold có lặp · {number(overview.outer)} dòng mỗi fold. Khu vực này độc
        lập với bộ chọn seed B4.
      </p>
      {geography && (
        <div className="geoEffect">
          <h3>C5.2 · Đối chiếu cùng phân hoạch</h3>
          <p>
            AUC địa lý giảm ở{" "}
            {overview.trials.filter((t) => t.geography < 0).length}/
            {overview.trials.length} cặp. C5.3 dùng lại các điểm Candidate A của
            C5.2.
          </p>
          {overview.intervals
            .filter((r) => r.task === "geography")
            .map((r) => (
              <p key={r.model}>
                <b>{r.model}</b> · Full V1 {number(r.V1, 6)} → A{" "}
                {number(r.V2, 6)} · Δ {signed(r.delta)} · CI 95%{" "}
                {ci(r.lo, r.hi)}
              </p>
            ))}
        </div>
      )}
      {balance && (
        <div className="balanceBreakdown">
          <div>
            <h3>Phơi lộ trực tiếp</h3>
            <strong>{pct(overview.retained)}</strong>
            <p>
              Lượt giữ nguyên nhóm khi bên nhận thấy số dư đã nhiễu trong{" "}
              {overview.released} trường. Dùng chung trung vị train cho hai vế
              mỗi fold.
            </p>
          </div>
          <div>
            <h3>Suy luận nhóm có kiểm soát</h3>
            <strong>{number(hgb.mean, 6)} AUC</strong>
            <p>
              HGB còn phân biệt tốt hai nhóm với {allowed.length} trường, sau
              khi chặn balance và balance_income_ratio. Đây là điểm xếp hạng,
              không phải accuracy.
            </p>
          </div>
          <div>
            <h3>Khôi phục số dư chính xác</h3>
            <strong>Chưa đánh giá</strong>
            <p>
              Không có thí nghiệm tái dựng giá trị liên tục trong bằng chứng
              này.
            </p>
          </div>
        </div>
      )}
      <div className="resGrid">
        <div>
          <h3>
            {label(a.metric)} · {allowed.length} trường
          </h3>
          <div tabIndex={0} className="scroll">
            <table>
              <thead>
                <tr>
                  <th>Mô hình / đối chứng</th>
                  <th>Trung bình</th>
                  <th>CI 95%</th>
                </tr>
              </thead>
              <tbody>
                {a.residual.map((r) => (
                  <tr key={r.method}>
                    <td>{names[r.method] ?? r.method}</td>
                    <td>{number(r.mean, 6)}</td>
                    <td>{ci(r.lo, r.hi)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
        <div>
          <h3>Diễn giải</h3>
          <p>{meta[a.task].note}</p>
          <p>
            Khoảng bootstrap {number(hgb.valid)} lượt dùng trọng số chung cho
            dòng lặp. Không lấy hiệu với B4 vì khác phân hoạch hoặc schema.
          </p>
          <details>
            <summary>Trường quan sát của Candidate A</summary>
            <p className="source">{allowed.join(", ")}</p>
          </details>
        </div>
      </div>
      <details>
        <summary>Phân tích từng lớp · LR và HGB</summary>
        <p className="source">
          Trung bình outer fold. Số lượng có thể là số thập phân.{" "}
          {a.k === 2 ? "0 là lớp đối ứng, 1 là lớp dương." : ""}
        </p>
        <div tabIndex={0} className="scroll">
          <table>
            <thead>
              <tr>
                <th>Mô hình</th>
                <th>Lớp</th>
                <th>Số thực tế</th>
                <th>Số dự đoán</th>
                <th>Recall</th>
                <th>F1</th>
              </tr>
            </thead>
            <tbody>
              {a.perClass.map((r) => (
                <tr key={r.method + r.class_id}>
                  <td>{r.method}</td>
                  <td>{r.label}</td>
                  <td>{number(r.support, 2)}</td>
                  <td>{number(r.predicted, 2)}</td>
                  <td>{number(r.recall, 5)}</td>
                  <td>{number(r.f1, 5)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <ScientificNote>
          {a.diagnostics
            .map(
              (r) =>
                r.method +
                " · accuracy " +
                number(r.accuracy, 4) +
                " / balanced accuracy " +
                number(r.balanced_accuracy, 4),
            )
            .join(" · ")}
        </ScientificNote>
      </details>
    </section>
  );
}
