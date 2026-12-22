"use client";
import { Suspense, useState } from "react";
import { useSearchParams } from "next/navigation";
import Link from "next/link";
import { Database, GitCompare, Layers, BookOpenCheck } from "lucide-react";
import d from "@/lib/data/overview.json";
import a from "@/lib/data/methodology.json";
import { number } from "@/lib/formatting";
import { Cite } from "./evidence";
import { Glossary } from "./glossary";
import { Models } from "./models";
const tabs = {
  overview: "Nghiên cứu",
  splits: "Phân hoạch",
  models: "Mô hình",
  protocol: "Giao thức",
  terms: "Từ điển",
  audit: "Kiểm toán",
};
const stages = [
  ["Tái dựng", "Đối chiếu 122 ô của bài báo."],
  ["Benchmark Transformer", "Đóng băng encoder, học đầu dò tuyến tính."],
  ["Đánh giá đa thuộc tính", "Chặn nguồn nhãn theo từng đích."],
  ["Tổng hợp khoa học B4", "Khóa 360 tổ hợp và 180 cặp."],
  ["Privacy–Utility", "C1–C3 · Phân tích thành phần và nhóm trường."],
  ["Candidate A", "C4 · Chọn chính sách trên validation."],
  ["Độ bền nội bộ", "C5.1–C5.2 · Loại hợp test lịch sử."],
  ["Rủi ro còn lại", "C5.3 · Tách phơi lộ và suy luận."],
  ["Khóa nghiên cứu C6.1.0", "Tổng hợp, kiểm toán và lưu giới hạn."],
];
function Research() {
  return (
    <>
      <div className="sixStats">
        {[
          [Database, "Bản ghi tổng hợp", "80.000", "26 trường gốc", "rows"],
          [Layers, "Kiến trúc", "8 mô-đun", "6 thuộc tính nhạy cảm", "modules"],
          [GitCompare, "Phương pháp", "10", "6 họ mô hình", "method"],
          [BookOpenCheck, "Tổ hợp B4", "360", "180 cặp Raw–Full", "benchmark"],
        ].map(([Icon, name, n, detail, id]) => (
          <div className="box" key={String(id)}>
            <Icon size={21} />
            <span>{String(name)}</span>
            <strong>
              <Cite id={String(id)}>{String(n)}</Cite>
            </strong>
            <small>{String(detail)}</small>
          </div>
        ))}
      </div>
      <div className="methodGrid">
        <article className="box chart">
          <h2>Phạm vi đã khóa</h2>
          <p className="source">
            {d.version} · {d.status}
          </p>
          <h3>{d.title}</h3>
          <p>
            6 đích × 10 phương pháp × 2 điều kiện × 3 seed. Mỗi tổ hợp chỉ xuất
            hiện một lần. Không cộng thêm pilot, fine-tuning hay phục hồi.
          </p>
          <p>
            <Cite id="ablation">12 lượt ablation</Cite> riêng kiểm tra việc bỏ
            monthly_ir. Các lượt này nằm ngoài B4 chính.
          </p>
          <div className="notice">
            <div>
              <strong>
                <Cite id="matched">47/122 ô khớp</Cite> ở độ chính xác in
              </strong>
              <p>
                Chỉ tái dựng được một phần. Thiếu dự đoán gốc để xác minh từng
                dòng. Phần mở rộng của đồ án dùng giao thức riêng.
              </p>
            </div>
          </div>
          <p>
            <Link href="/pipeline/">Kiến trúc tám mô-đun →</Link>
          </p>
          <Link href="/benchmark/">Xem benchmark B4 →</Link>
        </article>
        <article className="box chart">
          <h2>Tiến trình nghiên cứu</h2>
          <p>Hồ sơ lịch sử · không thực thi thí nghiệm</p>
          {stages.map(([n, s], i) => (
            <div className="stage6" key={n}>
              <span>{i + 1}</span>
              <div>
                <b>{n}</b>
                <small>{s}</small>
              </div>
            </div>
          ))}
        </article>
      </div>
    </>
  );
}
function Split({ values, names }: { values: number[]; names: string[] }) {
  const sum = values.reduce((a, b) => a + b, 0);
  return (
    <>
      <div className="split6" aria-hidden>
        {values.map((v, i) => (
          <span key={i} style={{ width: (100 * v) / sum + "%" }}>
            {number((v / sum) * 100, 1)}%
          </span>
        ))}
      </div>
      <div className="splitKey">
        {names.map((k, i) => (
          <div key={k}>
            {k} <b>{number(values[i])}</b>
          </div>
        ))}
      </div>
    </>
  );
}
function Splits() {
  const x = a.dataset;
  return (
    <div className="methodGrid">
      <article className="box chart">
        <h2>B4 · Test chính thức</h2>
        <p>80.000 dòng mỗi seed · 42, 43, 44</p>
        <Split
          values={[48000, 16000, 16000]}
          names={["Train", "Validation", "Test"]}
        />
        <p>
          Test của ba seed giao nhau. Tổng 48.000 lượt test chỉ đại diện cho{" "}
          <Cite id="excluded_test_union">38.990 dòng khác nhau</Cite>. Không xem
          ba seed là ba mẫu độc lập.
        </p>
        <h3>Kiểm soát rò rỉ</h3>
        <p>
          Loại đích và biến dẫn xuất bị cấm trước tạo đặc trưng. Chỉ học tham số
          tiền xử lý trên train. Chọn ngưỡng trên validation và khóa trước khi
          dùng test. Proxy vẫn có thể tồn tại.
        </p>
      </article>
      <article className="box chart">
        <h2>C5.2 và C5.3 · Độ bền nội bộ</h2>
        <p>Loại hợp test lịch sử trước khi chia lại</p>
        <Split
          values={[x.excluded_test_union, x.eligible]}
          names={["Đã loại", "Đủ điều kiện"]}
        />
        <h3>3 lần × 5 fold ngoài</h3>
        <Split
          values={[x.train, x.inner, x.outer]}
          names={["Train", "Validation trong", "Đánh giá ngoài"]}
        />
        <p>
          Mỗi lần chia <Cite id="eligible">41.010 dòng</Cite> thành năm fold.
          Mỗi dòng được đánh giá ngoài ba lần. Các fold phụ thuộc. Xác nhận độc
          lập cần nguồn mới chưa dùng trong thiết kế.
        </p>
      </article>
    </div>
  );
}
const paths = [
  [
    "B4 · Raw và Full V1",
    "80.000 dòng",
    "Raw hoặc Full V1",
    "Chặn đích theo schema",
    "Tiền xử lý trên train",
    "Học mô hình hoặc probe",
    "Validation",
    "Khóa ngưỡng nhị phân hoặc argmax đa lớp",
    "Test chính thức",
    "Bootstrap ghép cặp phân tầng",
    "Kiểm toán B4",
  ],
  [
    "C3–C4 · Validation",
    "Dữ liệu lịch sử",
    "Bỏ nhóm hoặc Candidate A",
    "Loại nguồn nhãn",
    "Tạo đặc trưng trên train",
    "Học mô hình",
    "Validation để chẩn đoán và chọn thiết kế",
    "Kiểm toán · không mở test",
  ],
  [
    "C5.2 · V1 và A",
    "41.010 dòng",
    "Full V1 hoặc Candidate A V2",
    "Loại nhãn địa lý và churn",
    "Chuẩn bị trường theo nhánh",
    "Học trên train",
    "Validation trong",
    "Khóa ngưỡng A hoặc B",
    "Đánh giá ngoài",
    "Bootstrap theo dòng",
    "Kiểm toán nội bộ",
  ],
  [
    "C5.3 · Kiểm soát",
    "41.010 dòng",
    "Candidate A",
    "Chặn nguồn và hậu duệ · số dư còn 18 trường",
    "Chuẩn bị đặc trưng",
    "LR hoặc HGB trên train",
    "Validation trong",
    "Khóa ngưỡng hoặc argmax",
    "Đánh giá ngoài",
    "Bootstrap theo dòng",
    "Kiểm toán · địa lý kế thừa C5.2",
  ],
  [
    "C5.3 · Phơi lộ",
    "41.010 dòng",
    "Candidate A 20 trường",
    "Trung vị số dư Raw trên train",
    "Đối chiếu trực tiếp trên fold ngoài",
    "Bootstrap theo dòng",
    "Kiểm toán · không fit classifier",
  ],
];
function Protocol() {
  const [index, set] = useState(0);
  return (
    <div className="methodGrid">
      <article className="box chart">
        <h2>Chọn giao thức</h2>
        {paths.map(([s], i) => (
          <button
            className="modelRow"
            key={s}
            aria-pressed={index === i}
            onClick={() => set(i)}
          >
            {s}
          </button>
        ))}
        <p>
          Raw là đối chứng trong cùng schema. Full V1 sử dụng các thành phần bảo
          vệ đã khóa. Candidate A giảm trường theo mục đích. Suy luận có kiểm
          soát chặn nguồn nhãn, phơi lộ trực tiếp xét thông tin bên nhận đã
          thấy.
        </p>
        <Link href="/residual-risk/?view=proxy">Kiểm tra proxy →</Link>
      </article>
      <article className="box chart">
        <h2>{paths[index][0]}</h2>
        {paths[index].slice(1).map((s, i) => (
          <div className="stage6" key={s}>
            <span>{i + 1}</span>
            {s}
          </div>
        ))}
      </article>
    </div>
  );
}
function Audit() {
  return (
    <div className="methodGrid">
      <article className="box chart">
        <h2>Giới hạn khoa học</h2>
        <p>{d.status}</p>
        {[
          [
            "Nguồn tổng hợp",
            "Thiếu mã sinh gốc. Sáu trường phân đoạn và hành vi chưa xác minh nguồn gốc. Proxy và tương quan gián tiếp không xác lập nhân quả.",
          ],
          [
            "Chọn thiết kế",
            "Test lịch sử giao nhau. Phân tích hậu nghiệm mang tính thăm dò. Nhiều so sánh chưa hiệu chỉnh đồng thời.",
          ],
          [
            "Bất định",
            "B4 dùng 200 hoặc 2.000 lượt tùy đích. C5 dùng trọng số chung theo dòng, giữ cố định mô hình và ngưỡng. CI chứa 0 chưa chứng minh tương đương hay không thua kém.",
          ],
          [
            "Thời gian và ứng dụng",
            "Churn hồi cứu, chưa loại trừ rò rỉ thời gian. Thiếu biên tương đương nghiệp vụ và xác nhận độc lập. Không suy rộng thành bảo đảm an toàn.",
          ],
        ].map(([h, s]) => (
          <section key={h}>
            <h3>{h}</h3>
            <p>{s}</p>
          </section>
        ))}
      </article>
      <article className="box chart">
        <h2>Bảy khoảng phụ cần thận trọng</h2>
        <p>C5.3 · 6 ECE và 1 Spearman · 2.000 lượt mỗi khoảng</p>
        {a.flags.map((x) => (
          <div className="flag6" key={x.task + x.method}>
            <Cite id={"flagged_intervals" + x.task + x.method + x.metric}>
              {x.task} · {x.method} · {x.metric.toUpperCase()}
            </Cite>
            <small>
              {number(x.mean, 9)} · CI 95% [{number(x.lo, 9)}, {number(x.hi, 9)}
              ]
            </small>
          </div>
        ))}
        <p>
          Điểm quan sát nằm ngoài khoảng phân vị. Giữ nguyên cả điểm và cận. Đây
          là cảnh báo thống kê, chưa có kết luận lỗi triển khai.
        </p>
      </article>
    </div>
  );
}
function Screen() {
  const q = useSearchParams().get("view") ?? "overview";
  const current = Object.hasOwn(tabs, q) ? q : "overview";
  return (
    <div className="method6">
      <div className="heading">
        <h1>Phương pháp và kiểm toán</h1>
        <Cite id="benchmark">Tra cứu bằng chứng →</Cite>
      </div>
      <div className="nav6">
        {Object.entries(tabs).map(([id, title]) => (
          <Link
            key={id}
            aria-current={current === id ? "page" : undefined}
            href={"/methodology/?view=" + id}
            scroll={false}
          >
            {title}
          </Link>
        ))}
      </div>
      {current === "splits" ? (
        <Splits />
      ) : current === "models" ? (
        <Models />
      ) : current === "protocol" ? (
        <Protocol />
      ) : current === "terms" ? (
        <Glossary />
      ) : current === "audit" ? (
        <Audit />
      ) : (
        <Research />
      )}
    </div>
  );
}
export default function Methodology() {
  return (
    <Suspense fallback={<p role="status">Đang mở phương pháp…</p>}>
      <Screen />
    </Suspense>
  );
}
