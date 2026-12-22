"use client";
import { Suspense } from "react";
import { Cite } from "@/features/methodology/evidence";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import {
  MapPin,
  UsersRound,
  CalendarRange,
  LayoutList,
  BriefcaseBusiness,
  Wallet,
  ArrowUpRight,
  Info,
} from "lucide-react";
import { LimitationNotice } from "@/components/research";
import { short } from "@/components/charts/paired";
import { number, signed } from "@/lib/formatting";
import { label } from "../benchmark/model";
import {
  view,
  evidence,
  title,
  meta,
  all,
  seeds,
  link,
  overview,
  type View,
} from "./model";
import { Compare, Evidence } from "./comparison";
import { Visibility } from "./features";
import { Residual } from "./residual";
const icons = [
  MapPin,
  UsersRound,
  CalendarRange,
  LayoutList,
  BriefcaseBusiness,
  Wallet,
];
export default function Inference() {
  return (
    <Suspense fallback={<p role="status">Đang mở bằng chứng…</p>}>
      <Explorer />
    </Suspense>
  );
}
function Brief({ v }: { v: View }) {
  const { a, base, raw, full, seed } = v;
  const auc = a.k === 2;
  const explain = auc
    ? "ROC-AUC đo khả năng xếp một mẫu dương cao hơn mẫu âm. Điểm càng cao, mô hình càng phân biệt được hai lớp."
    : "Macro F1 là trung bình F1 của từng lớp, mỗi lớp có trọng số bằng nhau.";
  return (
    <section className="box pad dossier">
      <div className="infHead">
        <span className="phase">
          {auc ? "Nhị phân" : "Đa lớp"} · {a.k} lớp
        </span>
        <span className="metricHelp" tabIndex={0}>
          {label(a.metric)} <Info size={14} />
          <span role="tooltip">{explain}</span>
        </span>
      </div>
      <h2>{title(a)}</h2>
      <p>{meta[a.task].definition}</p>
      <div className="lens">
        <div>
          <small>Đầu vào B4</small>
          <b>{a.fields.length} trường</b>
        </div>
        <div>
          <small>Chặn nguồn nhãn</small>
          <b>{a.blocked}</b>
        </div>
      </div>
      <a href="#visibility">Xem ma trận quan sát ↓</a>
      <div className="peak" aria-live="polite">
        <h3>Điểm cao nhất quan sát được</h3>
        <div>
          <span className="rawKey">Raw</span>
          <span>{short(raw.method)}</span>
          <strong>
            <Cite id={[a.target, raw.method, "Raw", seed].join("|")}>
              {number(raw.raw!, 6)}
            </Cite>
          </strong>
        </div>
        <div>
          <span className="fullKey">Full V1</span>
          <span>{short(full.method)}</span>
          <strong>
            <Cite id={[a.target, full.method, "Full", seed].join("|")}>
              {number(full.full!, 6)}
            </Cite>
          </strong>
        </div>
        <p>
          Δ của {short(full.method)} · <b>{signed(full.delta!)}</b> so với chính
          phương pháp này ở Raw.
        </p>
      </div>
      <div className="baseline">
        <b>Mốc đối chứng · {number(base.reference, 6)}</b>
        <p>
          {auc
            ? "Xếp hạng ngẫu nhiên. ROC-AUC không phải tỷ lệ dự đoán đúng."
            : "Dự đoán ngẫu nhiên theo tỷ lệ lớp train" +
              (seed === all
                ? " (trung bình ba seed)"
                : " (seed " + seed + ")") +
              ". Đoán lớp đa số đạt " +
              number(base.majority, 6) +
              "."}
        </p>
      </div>
      <details>
        <summary>Định nghĩa và giao thức</summary>
        <p>{explain}</p>
        {a.task === "balance" && (
          <p>
            Trung vị train Raw ·{" "}
            {a.thresholds
              .map((t) => t.seed + " → " + number(t.median!, 1))
              .join(" · ")}
            . Chưa xác nhận đơn vị tiền tệ.
          </p>
        )}
        {a.task === "occupation" && (
          <p>
            {a.perClass
              .filter((r) => r.method === "LR")
              .map((r) => r.label)
              .join(" · ")}
          </p>
        )}
        <p>
          {a.task === "gender"
            ? "Lớp 1 là nữ. "
            : a.task === "geography"
              ? "Lớp 1 là TP. Hồ Chí Minh. "
              : ""}
          Schema {a.schema}. Phiên bản theo phương pháp trong B4 ·{" "}
          {v.versions.join(", ")}.
        </p>
      </details>
    </section>
  );
}
function Explorer() {
  const params = useSearchParams();
  const v = view(params.get("target"), params.get("seed"));
  const { a, seed } = v;
  const update = (target: string, s: string) => {
    const q = new URLSearchParams({ target });
    if (s !== all) q.set("seed", s);
    window.history.pushState(null, "", "?" + q.toString());
  };
  return (
    <div className="d3 inference">
      <div className="infHead">
        <h1>Suy luận thuộc tính</h1>
        <Link className="minor" href={link(v)}>
          So sánh mô hình <ArrowUpRight size={15} />
        </Link>
      </div>
      <p className="title">
        Khi nguồn nhãn bị chặn, mô hình còn suy luận được gì từ các trường khác?
      </p>
      <div className="attributeTabs" role="group" aria-label="Chọn thuộc tính">
        {evidence.map((item, i) => {
          const Icon = icons[i];
          return (
            <button
              key={item.task}
              onClick={() => update(item.target, seed)}
              aria-pressed={a.task === item.task}
              data-target={item.target}
            >
              <Icon size={19} />
              <span>
                {meta[item.task].name}
                <small>{item.target}</small>
              </span>
            </button>
          );
        })}
      </div>
      <div className="infHead scopeLine">
        <div>
          <strong>Benchmark B4</strong>
          <span>
            {v.points.length} phương pháp · {v.data.length} kết quả ·{" "}
            {v.pairs.length} cặp
          </span>
        </div>
        <div className="seedSet" role="group" aria-label="Seed B4">
          <b>Seed</b>
          {[all, ...seeds].map((s) => (
            <button
              aria-pressed={s === seed}
              key={s}
              onClick={() => update(a.target, s)}
            >
              {s}
            </button>
          ))}
        </div>
      </div>
      <div className="inferenceGrid">
        <Brief v={v} />
        <Compare v={v} />
      </div>
      <div className="moreGrid">
        <Visibility key={a.task} a={a} />
        <Evidence v={v} />
      </div>
      <Residual a={a} />
      <LimitationNotice>
        <h2>Giới hạn diễn giải</h2>Dữ liệu tổng hợp, chưa được xác nhận độc lập.
        B4 đánh giá Raw và Full V1 theo từng đích. Chỉ địa lý có đối chiếu V1–A
        trực tiếp trong sáu thuộc tính. Không thể kết luận Candidate A bảo vệ
        toàn bộ thuộc tính.
      </LimitationNotice>
      <p className="credit">
        Nguồn · {overview.version} · B4, C5.2 và C5.3
        {a.task === "gender" ? " · MULTI_ATTRIBUTE_B1_AUDIT" : ""} ·{" "}
        {overview.status}
      </p>
    </div>
  );
}
