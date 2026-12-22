"use client";
import { useState } from "react";
import {
  ChartTools,
  ChartContainer,
  ResearchChart,
  ScientificTooltip,
} from "@/components/charts";
import { colors } from "@/components/charts/theme";
import { FilterBar, ScientificNote, MetricBadge } from "@/components/research";
import { ComparisonTable } from "@/components/tables/comparison";
import d from "@/lib/data/overview.json";
import { number, ci, signed, sample } from "@/lib/formatting";
function Legend({
  names,
  hidden,
  toggle,
}: {
  names: (keyof typeof colors)[];
  hidden: string[];
  toggle: (k: string) => void;
}) {
  return (
    <FilterBar>
      {names.map((n) => (
        <button
          type="button"
          key={n}
          aria-pressed={!hidden.includes(n)}
          disabled={hidden.length > 0 && !hidden.includes(n)}
          onClick={() => toggle(n)}
        >
          <i style={{ background: colors[n] }} />
          {n === "Full" ? "Full V1" : n}
        </button>
      ))}
      {hidden.length > 0 && (
        <button onClick={() => toggle(hidden[0])}>Đặt lại</button>
      )}
    </FilterBar>
  );
}
import { Paired } from "@/components/charts/paired";
import { useContext } from "react";
import { Presentation } from "@/components/layout/shell";
import { toggleHidden } from "@/lib/series";
function useSeries() {
  const [hidden, set] = useState<string[]>([]);
  return {
    hidden,
    toggle: (name: string) => set((prev) => toggleHidden(prev, name)),
  };
}
export function Benchmark() {
  const state = useSeries();
  const [labels, toggle] = useState(false);
  const [wide, set] = useState(false);
  return (
    <ChartContainer
      title="Suy luận địa lý theo mô hình"
      phase="B4"
      source={
        <>
          <MetricBadge>ROC-AUC</MetricBadge> · Geographic · Trung bình ± SD mẫu
          ({d.seeds} seed)
        </>
      }
    >
      <div className="tools">
        <Legend names={["Raw", "Full"]} {...state} />
        <button
          className="minor"
          aria-pressed={wide}
          onClick={() => set(!wide)}
        >
          {wide ? "Thu phóng" : "Trục 0–1"}
        </button>
      </div>
      <ChartTools labels={labels} toggle={toggle} />
      <Paired
        labels={labels}
        rows={d.benchmark}
        hidden={state.hidden}
        wide={wide}
      />
      <ScientificNote>
        {wide ? "Trục đầy đủ 0–1" : "Trục thu phóng"} · Nét đứt tại AUC 0,5. Δ =
        Full − Raw. AUC đo khả năng phân biệt hai nhóm địa lý.
      </ScientificNote>
      <details>
        <summary>Xem số liệu B4</summary>
        <ComparisonTable
          head={["Phương pháp", "Raw ± SD", "Full ± SD", "Δ"]}
          rows={d.benchmark.map((r) => [
            r.method,
            sample(r.raw, r.rawSD),
            sample(r.full, r.fullSD),
            signed(r.full - r.raw),
          ])}
        />
      </details>
    </ChartContainer>
  );
}
export function Tradeoff() {
  const state = useSeries();
  const [labels, toggle] = useState(false);
  const big = useContext(Presentation);
  const models = (["LR", "HGB"] as const).filter(
    (n) => !state.hidden.includes(n),
  );
  const options = {
    grid: {
      top: labels ? 46 : 26,
      bottom: 54,
      left: big ? 80 : 68,
      right: 26,
      outerBoundsMode: "none",
    },
    tooltip: {
      trigger: "item",
      formatter: (item: { value: number[]; seriesName: string }) =>
        ScientificTooltip(
          item.seriesName +
            " · Lần " +
            item.value[2] +
            " · Fold " +
            item.value[3],
          [
            "Δ địa lý " + signed(item.value[0]),
            "Δ churn " + signed(item.value[1]),
          ],
        ),
    },
    xAxis: {
      type: "value",
      min: -0.06,
      max: -0.03,
      interval: 0.005,
      name: "Δ ROC-AUC địa lý",
      nameLocation: "middle",
      nameGap: big ? 37 : 33,
      axisLabel: { formatter: (x: number) => number(x, 3), hideOverlap: true },
    },
    yAxis: {
      type: "value",
      min: -0.002,
      max: 0.003,
      interval: 0.001,
      name: "Δ ROC-AUC churn",
      nameGap: 11,
      nameLocation: "end",
      nameTextStyle: { align: "left" },
      axisLabel: {
        fontSize: big ? 14 : 12,
        formatter: (x: number) => signed(x, 3),
      },
    },
    series: models.map((name, i) => ({
      type: "scatter",
      label: {
        show: labels,
        position: "top",
        formatter: ({ value }: { value: number[] }) =>
          value[2] + "." + value[3],
      },
      labelLayout: { hideOverlap: true },
      name,
      symbol: name === "LR" ? "circle" : "diamond",
      symbolSize: name === "LR" ? 12 : 16,
      itemStyle: { color: colors[name], opacity: 0.88 },
      data: d.trials
        .filter((t) => t.model === name)
        .map((t) => [t.geography, t.churn, t.repeat, t.fold]),
      ...(i
        ? {}
        : {
            markLine: {
              silent: true,
              symbol: "none",
              label: { show: false },
              lineStyle: { color: "#8296ad", type: "dashed" },
              data: [{ yAxis: 0 }],
            },
            markArea: {
              silent: true,
              itemStyle: { color: "rgba(12,176,148,.065)" },
              data: [[{ yAxis: 0 }, { yAxis: 0.003 }]],
            },
          }),
    })),
  };
  const trials = d.trials.filter((t) => !state.hidden.includes(t.model));
  return (
    <ChartContainer
      title="Đánh đổi Privacy–Utility"
      phase="C5.2"
      source={
        <>
          <MetricBadge>Δ ROC-AUC</MetricBadge> · V2 Candidate A − Full V1 ·{" "}
          {number(d.eligible)} dòng
        </>
      }
    >
      <div className="tools">
        <Legend names={["LR", "HGB"]} {...state} />
        <span>{trials.length} cặp outer fold</span>
      </div>
      <ChartTools labels={labels} toggle={toggle} />
      <ResearchChart
        options={options}
        label="C5.2 · Δ địa lý và churn, mỗi điểm là một cặp theo fold"
      />
      <ScientificNote>
        Phía trên đường 0, AUC churn tăng. Các fold có lặp, chưa đủ bằng chứng
        kết luận churn tương đương.
      </ScientificNote>
      <details>
        <summary>Xem AUC và khoảng tin cậy 95%</summary>
        <ComparisonTable
          head={["Đích", "V1", "V2", "Δ", "CI 95% của Δ"]}
          rows={d.intervals
            .filter((r) => !state.hidden.includes(r.model))
            .map((r) => [
              r.model + " " + r.task,
              number(r.V1, 6),
              number(r.V2, 6),
              signed(r.delta),
              ci(r.lo, r.hi),
            ])}
        />
        <ComparisonTable
          head={["Mô hình", "Lần / fold", "Δ địa lý", "Δ churn"]}
          rows={trials.map((t) => [
            t.model,
            t.repeat + " / " + t.fold,
            signed(t.geography),
            signed(t.churn),
          ])}
        />
      </details>
    </ChartContainer>
  );
}
