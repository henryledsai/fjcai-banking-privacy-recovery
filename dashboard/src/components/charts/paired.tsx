"use client";
import { useContext } from "react";
import { Presentation } from "@/components/layout/shell";
import { ResearchChart, ScientificTooltip } from "./index";
import { number, signed, sample } from "@/lib/formatting";
import { colors } from "./theme";
export type Point = {
  method: string;
  raw: number | null;
  full: number | null;
  rawSD: number | null;
  fullSD: number | null;
};
export const short = (s: string) =>
  s.replace("HistGradientBoosting", "HGB").replace("Logistic Regression", "LR");
export function Paired({
  rows,
  wide,
  auc = true,
  hidden = [],
  baseline,
  labels = false,
}: {
  rows: Point[];
  wide: boolean;
  auc?: boolean;
  hidden?: string[];
  baseline?: number;
  labels?: boolean;
}) {
  const big = useContext(Presentation);
  const values = rows
    .flatMap((r) => [r.raw, r.full])
    .filter((v): v is number => v !== null);
  const ref = baseline ?? (auc ? 0.5 : undefined);
  if (baseline !== undefined) values.push(baseline);
  const lo = Math.max(0, Math.min(...values) - 0.01),
    hi = Math.min(1, Math.max(...values) + 0.01);
  const step =
    [0.005, 0.01, 0.02, 0.05, 0.1, 0.2].find((n) => n * 6 >= hi - lo) ?? 0.2;
  const start = wide ? 0 : Math.floor(lo / step) * step,
    end = wide ? 1 : Math.min(1, Math.ceil(hi / step) * step);
  const both =
    hidden.length === 0 && rows[0].raw !== null && rows[0].full !== null;
  const series = (["Raw", "Full"] as const).filter(
    (n) =>
      !hidden.includes(n) &&
      (n === "Raw" ? rows[0].raw : rows[0].full) !== null,
  );
  const fmt = (v: number, sd: number | null) =>
    sd === null ? number(v, 6) : sample(v, sd);
  const options = {
    media: [
      {
        query: { maxWidth: 440 },
        option: { xAxis: { interval: wide ? 0.5 : step * 2 } },
      },
    ],
    grid: {
      top: labels ? 24 : 8,
      left: big ? 161 : 143,
      right: labels ? 36 : 23,
      bottom: labels ? 50 : 34,
      outerBoundsMode: "none",
    },
    tooltip: {
      trigger: "axis",
      confine: true,
      transitionDuration: 0,
      axisPointer: { type: "shadow", axis: "y" },
      formatter: (points: { axisValue: string }[]) => {
        const r = rows.find((t) => short(t.method) === points[0]?.axisValue);
        if (!r) return "";
        const lines = [];
        if (r.raw !== null) lines.push("Raw · " + fmt(r.raw, r.rawSD));
        if (r.full !== null) lines.push("Full V1 · " + fmt(r.full, r.fullSD));
        if (r.full !== null && r.raw !== null)
          lines.push("Δ Full − Raw · " + signed(r.full - r.raw));
        return ScientificTooltip(r.method, lines);
      },
    },
    xAxis: {
      type: "value",
      min: start,
      max: end,
      interval: wide ? 0.2 : step,
      axisLabel: {
        hideOverlap: true,
        formatter: (x: number) => number(x, wide ? 1 : step < 0.01 ? 3 : 2),
      },
    },
    yAxis: {
      type: "category",
      inverse: true,
      data: rows.map((r) => short(r.method)),
      axisLabel: { interval: 0, margin: 11 },
    },
    series: [
      ...(both
        ? rows.map((r, i) => ({
            type: "line",
            silent: true,
            symbol: "none",
            tooltip: { show: false },
            data: [
              [r.raw, i],
              [r.full, i],
            ],
            lineStyle: { width: 2, color: "#91a4b9" },
            z: 1,
          }))
        : []),
      ...series.map((n, i) => ({
        name: n,
        type: "scatter",
        symbol: n === "Raw" ? "circle" : "diamond",
        label: {
          show: labels,
          position: n === "Raw" ? "top" : "bottom",
          distance: 0,
          fontSize: big ? 13 : 11,
          formatter: ({ value }: { value: number[] }) => number(value[0], 4),
        },
        labelLayout: { hideOverlap: true },
        symbolSize: n === "Raw" ? 11 : 13,
        symbolOffset: [0, both ? (n === "Raw" ? -4 : 4) : 0],
        itemStyle: {
          color: colors[n],
          opacity: 1,
          borderWidth: 1,
          borderColor: "#fff",
        },
        data: rows.map((r, j) => [n === "Raw" ? r.raw : r.full, j]),
        z: 3,
        ...(ref !== undefined && !i && start <= ref && end >= ref
          ? {
              markLine: {
                symbol: "none",
                silent: true,
                label: { show: false },
                lineStyle: { color: "#be8015", type: "dashed" },
                data: [{ xAxis: ref }],
              },
            }
          : {}),
      })),
    ],
  };
  return (
    <ResearchChart
      label={"Raw và Full V1 · " + (auc ? "ROC-AUC" : "Macro F1")}
      options={options}
    />
  );
}
