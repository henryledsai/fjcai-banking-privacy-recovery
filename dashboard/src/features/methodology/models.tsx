import { useState } from "react";
import d from "@/lib/data/methodology.json";
const missing = "Chưa có bằng chứng trong nguồn đối chiếu";
const specs: Record<string, string[]> = {
  "Logistic Regression": [
    "Hồi quy logistic",
    "One-hot · L2 · C = 1 · LBFGS · tối đa 1.000 vòng",
  ],
  HistGradientBoosting: [
    "HistGradientBoostingClassifier",
    "Ordinal · 150 vòng · learning rate 0,08 · 15 lá · L2 = 1 · không dừng sớm",
  ],
  PhoBERT: [
    "PhoBERT Base",
    "vinai/phobert-base",
    missing,
    "ce23bbd954438fd5299906435183a8f9c93d009a",
    "PHOBERT",
  ],
  ViDeBERTa: [
    "ViDeBERTa Base",
    "Fsoft-AIC/videberta-base",
    "183.754.752",
    "a27c8175098cc2b2b55585763fe26c60b117804c",
    "VIDEBERTA",
  ],
  "XLM-R": [
    "XLM-RoBERTa Base",
    "FacebookAI/xlm-roberta-base",
    "277.453.056",
    "e73636d4f797dec63c3081bb6ed5c7b0bb3f2089",
    "XLMR",
  ],
  "mDeBERTa-v3": [
    "Multilingual DeBERTa-v3 Base",
    "microsoft/mdeberta-v3-base",
    "278.218.752",
    "a0484667b22365f84929a935b5e50a51f71f159d",
    "MDEBERTA",
  ],
};
export function Models() {
  const [i, set] = useState(0),
    m = d.models[i];
  const [name, config, params, rev, source] = specs[m.family];
  return (
    <div className="methodGrid">
      <article className="box chart">
        <h2>Sáu họ mô hình</h2>
        <p>Chọn một họ để xem cấu hình B4.</p>
        {d.models.map((x, j) => (
          <button
            className="modelRow"
            key={x.family}
            aria-pressed={i === j}
            onClick={() => set(j)}
          >
            {x.family}
            <small>{x.count} tổ hợp</small>
          </button>
        ))}
        <p>
          Encoder đóng băng giữ nguyên trọng số. Đầu dò tuyến tính học từ biểu
          diễn cố định. Các thử nghiệm fine-tuning lịch sử cập nhật trọng số và
          không tính vào 360 tổ hợp.
        </p>
      </article>
      <article className="box chart">
        <h2>{name}</h2>
        <dl>
          {[
            [
              "Nhóm",
              rev
                ? "Transformer · Frozen Encoder + Linear Probing"
                : "Dữ liệu bảng",
            ],
            ["Mục đích", "Đánh giá tín hiệu còn lại trên sáu đích"],
            ["Checkpoint", rev ? config : "Không áp dụng"],
            ["Revision", rev ?? "Không áp dụng"],
            ["Tham số backbone", params ?? "Không áp dụng"],
            ["Chiều ẩn", rev ? "768" : "Không áp dụng"],
            [
              "Pooling",
              rev
                ? "First lấy vị trí 0. Mean lấy trung bình subword nội dung, bỏ CLS, SEP và padding."
                : "Không áp dụng",
            ],
            ["Độ chính xác số", rev ? "Encoder FP32 · probe FP64" : missing],
            [
              "Cách học",
              rev
                ? "Batch 16 · StandardScaler trên train · LR L2, LBFGS, C = 1, tol = 10⁻⁴"
                : config,
            ],
            ["Giới hạn vòng", m.limits.join(" / ")],
            ["Giao thức", m.versions.join(" · ")],
            [
              "Kiểm toán",
              m.passed +
                "/" +
                m.count +
                " đạt kiểm tra nguồn. Có n_iter cho " +
                m.iterations +
                " lượt.",
            ],
            [
              "Hội tụ",
              rev
                ? "Các probe chính thức đã qua kiểm tra hội tụ."
                : i === 1
                  ? "Số vòng cố định."
                  : "Thiếu n_iter của 6 lượt địa lý. Không suy đoán số vòng.",
            ],
            [
              "Ngoại lệ",
              m.recovered
                ? m.recovered +
                  " probe phục hồi V2 từ 1.000 lên max_iter=5000 trước test."
                : m.family === "mDeBERTa-v3"
                  ? "V2 dùng max_iter=5000, tách khỏi 10 probe phục hồi."
                  : "Không ghi nhận phục hồi V2.",
            ],
            [
              "Nguồn",
              "v1_benchmark.results · " +
                (rev
                  ? "EXTENDED_ATTRIBUTE_B3_4_PROTOCOL.md · " +
                    source +
                    "_TECHNICAL_VALIDATION.md"
                  : "MULTI_ATTRIBUTE_B2_PROTOCOL.md"),
            ],
          ].map(([k, v]) => (
            <div key={k}>
              <dt>{k}</dt>
              <dd>{v}</dd>
            </div>
          ))}
        </dl>
        <p>
          10 probe phục hồi gồm 7 ViDeBERTa và 3 XLM-R. Đã nằm trong B4. Xem
          EXTENDED_ATTRIBUTE_B3_4_1_PROTOCOL_V2.md trong hồ sơ lịch sử.
        </p>
      </article>
    </div>
  );
}
