import { useState } from "react";
import audit from "@/lib/data/methodology.json";
import risk from "@/lib/data/risk.json";
import overview from "@/lib/data/overview.json";
import { number } from "@/lib/formatting";
import { Cite } from "./evidence";
const r = audit.example;
const example = (n: number) =>
  "B4 · Địa lý · LR Raw · seed 42 · " + number(n, Number.isInteger(n) ? 0 : 6);
const direct = (k: string) => risk.statistics.find((x) => x.metric === k)!.mean;
export const terms = [
  [
    "Accuracy",
    "Tỷ lệ dự đoán đúng",
    "(TP + TN) / N",
    "Cao hơn là đúng nhiều hơn. Dễ gây hiểu nhầm khi lớp mất cân bằng.",
    example(r.accuracy),
  ],
  [
    "Precision",
    "Trong các dự đoán dương, tỷ lệ đúng",
    "TP / (TP + FP)",
    "Cao giúp giảm báo động sai trong số cảnh báo. Phụ thuộc tỷ lệ lớp.",
    example(r.precision),
  ],
  [
    "Recall",
    "Trong các trường hợp dương, tỷ lệ phát hiện",
    "TP / (TP + FN)",
    "Cao giúp giảm bỏ sót. Có thể tăng báo động sai.",
    example(r.recall),
  ],
  [
    "F1 Score",
    "Trung bình điều hòa của precision và recall",
    "2PR / (P + R)",
    "Cao hơn cho thấy cân bằng tốt hơn giữa hai chỉ số. Bỏ qua TN.",
    example(r.f1),
  ],
  [
    "Macro F1",
    "Mỗi lớp đóng góp đều vào điểm F1",
    "Σ F1ₖ / K",
    "Cao cho thấy khả năng phân lớp, đồng thời có thể tăng rủi ro suy luận. Không so trực tiếp với AUC.",
    "Nghề · LR · C5.3 · " +
      number(
        risk.primary.find((x) => x.task === "occupation" && x.method === "LR")!
          .mean,
        6,
      ),
  ],
  [
    "Balanced Accuracy",
    "Trung bình độ nhạy các lớp",
    "Σ Recallₖ / K",
    "Cao hơn thường tốt cho phân loại. Phụ thuộc ngưỡng ở bài toán nhị phân.",
    example(r.balanced_accuracy),
  ],
  [
    "ROC-AUC",
    "Khả năng xếp điểm dương cao hơn âm",
    "P(s⁺ > s⁻) + ½P(s⁺ = s⁻)",
    "Cao hữu ích cho churn nhưng đáng lưu ý khi suy luận thuộc tính. Không phải accuracy.",
    example(r.roc_auc),
  ],
  [
    "Average Precision",
    "Precision trung bình theo bước tăng recall",
    "Σ ΔRᵢ Pᵢ",
    "Cao thường tốt cho truy hồi. Mốc tham chiếu phụ thuộc tỷ lệ dương.",
    example(r.ap),
  ],
  [
    "Brier Score",
    "Sai số bình phương xác suất nhị phân",
    "Σ(p − y)² / N",
    "Thấp hơn tốt hơn. Chịu ảnh hưởng của phân bố lớp.",
    example(r.brier),
  ],
  [
    "Log Loss",
    "Phạt dự báo tự tin nhưng sai",
    "−Σ log p(lớp đúng) / N",
    "Thấp hơn tốt hơn. Nhạy với xác suất sát 0.",
    example(r.log_loss),
  ],
  [
    "ECE",
    "Sai lệch hiệu chuẩn theo nhóm xác suất",
    "Σ nᵦ |đúngᵦ − tin cậyᵦ| / N",
    "Thấp thường tốt. Phụ thuộc cách chia nhóm.",
    "C5.3 có 6 cảnh báo CI phụ cho ECE.",
  ],
  [
    "Threshold",
    "Điểm cắt để quyết định lớp",
    "ŷ = 1 nếu p ≥ t",
    "Không có chiều tốt chung. Ngưỡng phải khóa trước đánh giá.",
    example(r.threshold),
  ],
  [
    "Mean",
    "Trung bình cộng",
    "Σ xᵢ / n",
    "Chiều phụ thuộc chỉ số. Có thể che mất biến động.",
    "B4 · trung bình 3 seed.",
  ],
  [
    "Sample Standard Deviation",
    "Độ lệch chuẩn mẫu",
    "√[Σ(xᵢ − x̄)² / (n − 1)]",
    "Nhỏ biểu thị ít phân tán quan sát. Không thay thế CI.",
    "B4 · 3 seed nên mẫu số là 2.",
  ],
  [
    "Confidence Interval",
    "Khoảng tin cậy cho ước lượng",
    "Phân vị 2,5% và 97,5% của mẫu lặp",
    "Hẹp thể hiện ít phân tán theo thiết kế. Chứa 0 không chứng minh tương đương.",
    "Δ churn C5.2 có CI chứa 0 ở LR và HGB.",
  ],
  [
    "Paired Stratified Bootstrap",
    "Lấy lại có hoàn lại trong từng lớp, giữ cặp Raw và Full",
    "Δ* = Full* − Raw*",
    "Đọc cả hai cận. Mô hình cố định nên không đo biến thiên do huấn luyện lại.",
    "200 lượt ở địa lý, giới, tuổi. 2.000 lượt ở mã hôn nhân, nghề và nhóm số dư B4.",
  ],
  [
    "Pearson",
    "Tương quan tuyến tính",
    "cov(X,Y) / (sₓsᵧ)",
    "Gần 1 gợi ý giữ quan hệ tuyến tính. Không suy ra giá trị bằng nhau.",
    "Số dư trực tiếp · " + number(direct("pearson"), 6),
  ],
  [
    "Spearman",
    "Tương quan thứ hạng",
    "Pearson(rank X, rank Y)",
    "Gần 1 cho thấy thứ tự gần được giữ. Không chứng minh tái dựng chính xác.",
    "Số dư · " +
      number(audit.flags.find((x) => x.metric === "spearman")!.mean, 6) +
      " · CI phụ có cảnh báo.",
  ],
  [
    "False Positive",
    "Âm thực tế nhưng dự đoán dương",
    "FP = số báo động sai",
    "Ít hơn giảm chi phí báo sai. Phải xét cùng FN.",
    example(r.fp),
  ],
  [
    "False Negative",
    "Dương thực tế nhưng dự đoán âm",
    "FN = số bỏ sót",
    "Ít hơn giảm chi phí bỏ sót. Phải xét cùng FP.",
    example(r.fn),
  ],
  [
    "Pareto improvement",
    "Cải thiện ít nhất một chiều mà không làm xấu chiều kia",
    "Δ địa lý ≤ 0 và Δ churn ≥ 0, ít nhất một bất đẳng thức nghiêm",
    "Chỉ mô tả theo điểm. Không chứng minh ưu thế thống kê.",
    "C5.2 · 18/30 lượt cùng cải thiện.",
  ],
  [
    "Proxy",
    "Trường đại diện mang tín hiệu gián tiếp",
    "Độ phủ = số khớp / số lượt",
    "Độ đúng khi khớp cao cần xem xét. Không chứng minh nhân quả.",
    "C5.3 · monthly_ir tra theo thập phân vị.",
  ],
  [
    "Data Leakage",
    "Thông tin không hợp lệ lọt vào quá trình học hoặc đánh giá",
    "Kiểm tra nguồn nhãn, hậu duệ và phân hoạch",
    "Cần ngăn chặn. Tương quan cao tự nó chưa chứng minh rò nhãn.",
    "Chặn balance trước khi tạo balance_income_ratio.",
  ],
  [
    "Residual Privacy Risk",
    "Rủi ro còn lại sau bảo vệ",
    "Đánh giá riêng theo đích và quyền quan sát",
    "Khả năng suy luận cao cho thấy tín hiệu còn lại. Chưa có ngưỡng an toàn chung.",
    "Nhóm số dư · HGB · AUC " + number(overview.balance, 6),
  ],
];
export function Glossary() {
  const [q, set] = useState("");
  const rows = terms.filter((x) =>
    x.join(" ").toLowerCase().includes(q.toLowerCase().trim()),
  );
  return (
    <article className="box chart">
      <h2>
        Từ điển thống kê · {rows.length} / {terms.length}
      </h2>
      <p>
        TP và TN là số dự đoán đúng ở lớp dương và âm. C5.2 và C5.3 dùng 2.000
        lượt với trọng số chung theo dòng. Nhiều lượt hơn giúp ổn định ước lượng
        phân vị, không tăng số quan sát độc lập. Không trộn hai giao thức.
      </p>
      <input
        type="search"
        placeholder="Tìm chỉ số hoặc từ khóa…"
        aria-label="Tìm thuật ngữ"
        value={q}
        onChange={(e) => set(e.target.value)}
      />
      {!rows.length && (
        <p role="status">
          Không có mục khớp.{" "}
          <button onClick={() => set("")}>Xóa tìm kiếm</button>
        </p>
      )}
      {rows.map(([name, desc, formula, note, eg]) => (
        <details key={name}>
          <summary>
            {name} · {desc}
          </summary>
          <strong>{formula}</strong>
          <p>{note}</p>
          <p>{eg}</p>
        </details>
      ))}
      <Cite id="Geographic|Logistic Regression|Raw|42">
        Bản ghi ví dụ LR Raw →
      </Cite>
    </article>
  );
}
