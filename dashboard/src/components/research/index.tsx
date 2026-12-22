import { Cite } from "@/features/methodology/evidence";
import type { ReactNode } from "react";
import type { LucideIcon } from "lucide-react";
import { Info, Construction, AlertTriangle } from "lucide-react";
import Link from "next/link";
import { number } from "@/lib/formatting";
type Wrap = { children: ReactNode };
export function MetricCard({
  icon: Icon,
  value,
  label,
  detail,
}: {
  icon: LucideIcon;
  value: number;
  label: string;
  detail: string;
}) {
  return (
    <div className="metric">
      <i>
        <Icon size={23} />
      </i>
      <div>
        <span>{label}</span>
        <b>
          <Cite
            id={
              (
                {
                  "Bản ghi tổng hợp": "rows",
                  "Mô-đun pipeline": "modules",
                  "Phương pháp": "method",
                  "Tổ hợp B4": "benchmark",
                } as Record<string, string>
              )[label]
            }
          >
            {number(value)}
          </Cite>
        </b>
        <small>{detail}</small>
      </div>
    </div>
  );
}
export function SectionHeader({ children }: Wrap) {
  return <h2>{children}</h2>;
}
export function ResearchPhaseBadge({ children }: Wrap) {
  return <span className="phase">{children}</span>;
}
export function MetricBadge({ children }: Wrap) {
  return <strong>{children}</strong>;
}
export function PipelineBadge({ children }: Wrap) {
  return <span className="pipeline">{children}</span>;
}
export function ModelBadge({ children }: Wrap) {
  return <b>{children}</b>;
}
export function ResearchSource({ children }: Wrap) {
  return <p className="source">{children}</p>;
}
export function FilterBar({ children }: Wrap) {
  return <div className="filters">{children}</div>;
}
export function ScientificNote({ children }: Wrap) {
  return (
    <div className="note">
      <Info size={16} />
      <div>{children}</div>
    </div>
  );
}
export function LimitationNotice({ children }: Wrap) {
  return (
    <section className="notice">
      <AlertTriangle size={21} />
      <div>{children}</div>
    </section>
  );
}
export function EmptyState() {
  return (
    <section className="box empty">
      <Construction />
      <h2>Đang phát triển</h2>
      <p>Phần này chưa có trong phiên bản D5.</p>
      <Link href="/">Về tổng quan nghiên cứu</Link>
    </section>
  );
}
export function ErrorState({ reset }: { reset: () => void }) {
  return (
    <div className="box empty" role="alert">
      Không thể hiển thị nội dung. Kiểm tra bản dựng cục bộ rồi thử lại.{" "}
      <button onClick={reset}>Thử lại</button>
    </div>
  );
}
