"use client";
import { useState, useContext, useEffect, useRef, type ReactNode } from "react";
import * as echarts from "echarts/core";
import { LineChart, ScatterChart } from "echarts/charts";
import {
  GridComponent,
  TooltipComponent,
  MarkLineComponent,
  MarkAreaComponent,
} from "echarts/components";
import { SVGRenderer } from "echarts/renderers";
import { Theme, Presentation } from "@/components/layout/shell";
import {
  SectionHeader,
  ResearchPhaseBadge,
  ResearchSource,
} from "@/components/research";
import { chartTheme } from "./theme";
echarts.use([
  LineChart,
  ScatterChart,
  GridComponent,
  TooltipComponent,
  MarkLineComponent,
  MarkAreaComponent,
  SVGRenderer,
]);
export function ChartTools({
  labels,
  toggle,
}: {
  labels: boolean;
  toggle: (value: boolean) => void;
}) {
  const [large, set] = useState(false);
  return (
    <div className="tools6">
      <button
        className="zoom6"
        aria-pressed={large}
        onClick={() => set(!large)}
      >
        {large ? "Thu nhỏ biểu đồ" : "Phóng to biểu đồ"}
      </button>
      <button aria-pressed={labels} onClick={() => toggle(!labels)}>
        Nhãn số
      </button>
    </div>
  );
}
export function ResearchChart({
  options,
  label,
}: {
  options: echarts.EChartsCoreOption;
  label: string;
}) {
  const ref = useRef<HTMLDivElement>(null),
    big = useContext(Presentation),
    dark = useContext(Theme);
  useEffect(() => {
    const el = ref.current!;
    const chart = echarts.init(el, chartTheme(dark, big), { renderer: "svg" });
    chart.setOption(options);
    const ro = new ResizeObserver(() => chart.resize());
    ro.observe(el);
    return () => {
      ro.disconnect();
      chart.dispose();
    };
  }, [big, dark, options]);
  return <div role="img" aria-label={label} ref={ref} className="plot" />;
}
export function ChartContainer({
  title,
  phase,
  source,
  children,
}: {
  title: string;
  phase: string;
  source: ReactNode;
  children: ReactNode;
}) {
  return (
    <article className="box chart">
      <div className="flex justify-between gap-2 items-start">
        <SectionHeader>{title}</SectionHeader>
        <ResearchPhaseBadge>{phase}</ResearchPhaseBadge>
      </div>
      <ResearchSource>{source}</ResearchSource>
      {children}
    </article>
  );
}
export function ScientificTooltip(title: string, rows: string[]) {
  return [title, ...rows].join("<br/>");
}
