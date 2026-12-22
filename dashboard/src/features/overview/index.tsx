import {
  Database,
  Layers3,
  Boxes,
  GitCompareArrows,
  TrendingDown,
  ShieldAlert,
  ScanSearch,
} from "lucide-react";
import {
  MetricCard,
  SectionHeader,
  LimitationNotice,
  PipelineBadge,
  ModelBadge,
} from "@/components/research";
import { Cite } from "@/features/methodology/evidence";
import { number, pct, signed } from "@/lib/formatting";
import d from "@/lib/data/overview.json";
import { Benchmark, Tradeoff } from "./plots";
const phases = [
  ["Tái dựng", d.matched + "/" + d.cells + " ô khớp bài báo gốc"],
  ["B4", "Benchmark mở rộng"],
  ["C1–C3", "Đánh đổi và chẩn đoán thăm dò"],
  ["C4", "Validation Candidate A"],
  ["C5.1–C5.2", "Đánh giá độ bền nội bộ"],
  ["C5.3", "Rủi ro còn lại"],
  ["C6", "Kiểm toán và khóa kết quả"],
];
export default function Overview() {
  return (
    <>
      <div className="heading">
        <h1>Tổng quan nghiên cứu</h1>
        <details className="auditPop">
          <summary className="status">
            Nghiên cứu đã kiểm toán · Có giới hạn
          </summary>
          <div>
            <strong>
              {d.version} — {d.status}
            </strong>
            <p>Dữ liệu tổng hợp · Đánh giá độ bền nội bộ.</p>Chưa có xác nhận
            độc lập.
          </div>
        </details>
      </div>
      <p className="title">{d.title}</p>
      <section className="box metrics" aria-label="Quy mô nghiên cứu">
        <MetricCard
          icon={Database}
          label="Bản ghi tổng hợp"
          value={d.rows}
          detail={d.fields + " thuộc tính gốc"}
        />
        <MetricCard
          icon={Layers3}
          label="Mô-đun pipeline"
          value={d.modules}
          detail="Modular Pipeline"
        />
        <MetricCard
          icon={Boxes}
          label="Phương pháp"
          value={d.methods}
          detail={d.families + " họ · " + d.targets + " đích suy luận"}
        />
        <MetricCard
          icon={GitCompareArrows}
          label="Tổ hợp B4"
          value={d.combinations}
          detail={d.pairs + " cặp Raw–Full"}
        />
      </section>
      <section className="charts">
        <Benchmark />
        <Tradeoff />
      </section>
      <section className="box findings">
        <SectionHeader>Kết quả nổi bật và rủi ro còn lại</SectionHeader>
        <p className="source">
          C5.2 · Từ {d.v1Fields} trường V1 xuống {d.released} trường V2. Δ AUC
          churn trung bình{" "}
          {d.intervals
            .filter((r) => r.task === "churn")
            .map((r) => r.model + " " + signed(r.delta, 6))
            .join(" và ")}
          {d.intervals
            .filter((r) => r.task === "churn")
            .every((r) => Math.abs(r.delta) < 0.0005) &&
            " (đều dưới " + number(0.0005, 4) + ")"}
          . Rủi ro suy luận nhóm số dư vẫn cao.
        </p>
        <div className="facts">
          <div>
            <TrendingDown />
            <span>C5.2 · Địa lý</span>
            <b>
              {d.trials.filter((t) => t.geography < 0).length}/{d.trials.length}{" "}
              cặp
            </b>
            <p>
              AUC địa lý giảm từ Full V1 sang{" "}
              <PipelineBadge>V2 Candidate A</PipelineBadge> ở cả LR và HGB.
            </p>
          </div>
          <div>
            <ShieldAlert />
            <span>C5.3 · Phơi lộ trực tiếp</span>
            <b>
              <Cite id="statisticsdirectAretained">{pct(d.retained)}</Cite>
            </b>
            <p>
              Lượt quan sát giữ nguyên nhóm số dư sau nhiễu trên bản A có{" "}
              {d.released} trường.
            </p>
          </div>
          <div>
            <ScanSearch />
            <span>C5.3 · Suy luận có kiểm soát</span>
            <b>
              <Cite id="primarybalanceHGBroc_auc">{number(d.balance, 6)}</Cite>
            </b>
            <p>
              ROC-AUC của <ModelBadge>HGB</ModelBadge> khi suy luận nhóm số dư
              sau khi chặn nguồn, còn {d.controlled} trường.
            </p>
          </div>
        </div>
      </section>
      <section className="box history">
        <SectionHeader>Các giai đoạn nghiên cứu</SectionHeader>
        <ol>
          {phases.map(([name, desc]) => (
            <li key={name}>
              <b>{name}</b>
              <p>{desc}</p>
            </li>
          ))}
        </ol>
      </section>
      <LimitationNotice>
        <SectionHeader>Phạm vi và giới hạn khoa học</SectionHeader>
        Dữ liệu tổng hợp, đánh giá nội bộ. Churn là tác vụ hồi cứu. B4 và C5.3
        khác phân hoạch và đặc trưng nên không thể lấy hiệu trực tiếp. Có{" "}
        {d.flags} khoảng tin cậy phụ cần thận trọng (ECE và Spearman). Kết quả
        chưa được xác nhận độc lập và không bảo đảm ẩn danh hay Differential
        Privacy.
      </LimitationNotice>
      <p className="credit">
        Nguồn dữ liệu · Tổng hợp đã kiểm toán {d.version} · B4, C5.2 và C5.3
      </p>
    </>
  );
}
