import { useState, type ReactNode } from "react";
import { Cite } from "@/features/methodology/evidence";
import { Expand, Shrink } from "lucide-react";
import { ChartContainer } from "@/components/charts";
import { ComparisonTable } from "@/components/tables/comparison";
import { ScientificNote } from "@/components/research";
import { number } from "@/lib/formatting";
export const fmt = (v: number) => number(v, 6);
export function Pick({
  items,
  value,
  set,
  label,
}: {
  items: string[];
  value: string;
  set: (v: string) => void;
  label: string;
}) {
  return (
    <div className="dPick" role="group" aria-label={label}>
      {items.map((v) => (
        <button key={v} aria-pressed={value === v} onClick={() => set(v)}>
          {v}
        </button>
      ))}
    </div>
  );
}
export function Table({
  head,
  rows,
  title,
}: {
  head: string[];
  rows: string[][];
  title?: string;
}) {
  const t = <ComparisonTable head={head} rows={rows} />;
  return title ? (
    <details>
      <summary>{title}</summary>
      {t}
    </details>
  ) : (
    t
  );
}
export function Panel({
  title,
  phase,
  source,
  children,
  note,
  table,
  tools,
}: {
  title: string;
  phase: string;
  source: string;
  children: (labels: boolean) => ReactNode;
  note: ReactNode;
  table: ReactNode;
  tools?: ReactNode;
}) {
  const [labels, show] = useState(false),
    [zoom, set] = useState(false);
  return (
    <div className={zoom ? "dPanel expanded" : "dPanel"}>
      <ChartContainer title={title} phase={phase} source={source}>
        <div className="dRow">
          {tools}
          <button
            title="Hiện hoặc ẩn nhãn trên biểu đồ"
            aria-pressed={labels}
            onClick={() => show(!labels)}
          >
            Nhãn số
          </button>
          <button
            aria-label={zoom ? "Thu nhỏ" : "Phóng to"}
            onClick={() => set(!zoom)}
          >
            {zoom ? <Shrink size={16} /> : <Expand size={16} />}
          </button>
        </div>
        {children(labels)}
        <ScientificNote>{note}</ScientificNote>
        {table}
      </ChartContainer>
    </div>
  );
}
export function Cards({
  rows,
  ids = [],
}: {
  rows: string[][];
  ids?: string[];
}) {
  return (
    <div className="dCards">
      {rows.map(([name, val, info], i) => (
        <div className="box" key={name}>
          <span>{name}</span>
          <strong>{ids[i] ? <Cite id={ids[i]}>{val}</Cite> : val}</strong>
          <small>{info}</small>
        </div>
      ))}
    </div>
  );
}
export function Range({
  lo,
  hi,
  value,
  min,
  max,
  refValue,
  color,
}: {
  lo: number;
  hi: number;
  value: number;
  min: number;
  max: number;
  refValue: number;
  color: string;
}) {
  const pos = (x: number) => (100 * (x - min)) / (max - min) + "%";
  const label = fmt(value) + " · CI 95% [" + fmt(lo) + ", " + fmt(hi) + "]";
  return (
    <div className="dRange" role="img" aria-label={label} title={label}>
      <i style={{ left: pos(refValue) }} />
      <b
        style={{ left: pos(lo), width: pos(hi - lo + min), background: color }}
      />
      <em style={{ left: pos(value), background: color }} />
    </div>
  );
}
export function Bars({
  rows,
  labels,
}: {
  rows: [string, number, string][];
  labels: boolean;
}) {
  const max = Math.max(...rows.map((r) => Math.abs(r[1]))) || 1;
  return (
    <div className="dBars">
      {rows.map(([name, v, label]) => (
        <div key={name} title={name + " · " + label}>
          <span>{name}</span>
          <div className="dTrack" role="img" aria-label={name + " " + label}>
            <i
              style={{
                width: (Math.abs(v) / max) * 50 + "%",
                [v < 0 ? "right" : "left"]: "50%",
                background: v < 0 ? "#397ae0" : "#9764cf",
              }}
            />
          </div>
          {labels && <b>{label}</b>}
        </div>
      ))}
    </div>
  );
}
