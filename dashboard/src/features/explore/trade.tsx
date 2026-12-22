import { useState } from "react";
import { ResearchChart, ScientificTooltip } from "@/components/charts";
import { colors } from "@/components/charts/theme";
import { number, signed, ci } from "@/lib/formatting";
import d from "@/lib/data/trade.json";
import { Cards, Pick, Panel, Range, Table, fmt } from "./common";
import { Components, Groups, Cost } from "./studies";
const title = (t: string) => (t === "geography" ? "Địa lý" : "Churn");
const axes = (x: number) => number(x, 3);
function Scatter() {
  const [filter, set] = useState("Cả hai"),
    [mode, change] = useState("Toàn cảnh");
  const zoom = mode === "Phóng đại";
  const points = d.points.filter(
    (x) => filter === "Cả hai" || filter === x.model,
  );
  const left = zoom ? -0.061 : -0.065,
    right = zoom ? -0.029 : 0.065;
  const upper = 0.003,
    lower = -0.002;
  const areas = [
    [left, 0, 0, upper],
    [0, 0, right, upper],
    [left, lower, 0, 0],
    [0, lower, right, 0],
  ];
  const counts = areas.map(
    ([a, b, c, e]) =>
      points.filter(
        (x) => x.geography > a && x.geography < c && x.churn > b && x.churn < e,
      ).length,
  );
  return (
    <Panel
      title="Địa lý và churn theo fold"
      phase="C5.2"
      source={
        "v1_vs_v2 · " +
        points.length +
        " điểm · Δ ROC-AUC = Candidate A − Full V1"
      }
      tools={
        <>
          <Pick
            label="Lọc điểm"
            items={["Cả hai", "LR", "HGB"]}
            set={set}
            value={filter}
          />
          <Pick
            label="Miền trục"
            items={["Toàn cảnh", "Phóng đại"]}
            set={change}
            value={mode}
          />
        </>
      }
      note={
        <>
          Theo ước lượng điểm, {counts[0]}/{points.length} lượt cùng giảm suy
          luận và tăng AUC churn. {counts[2]} lượt đánh đổi.{" "}
          {zoom
            ? "Miền phóng đại chỉ hiện phía Δ địa lý âm."
            : "Hai vùng bên phải không có quan sát."}
        </>
      }
      table={
        <Table
          title="Bảng điểm theo lần lặp và fold"
          head={[
            "Mô hình",
            "Lần / fold",
            "Địa lý V1",
            "V2 địa lý",
            "Δ địa lý",
            "Churn V1",
            "V2 churn",
            "Δ churn",
          ]}
          rows={points.map((x) => [
            x.model,
            x.repeat + " / " + x.fold,
            fmt(x.V1),
            fmt(x.V2),
            signed(x.geography),
            fmt(x.churnV1),
            fmt(x.churnV2),
            signed(x.churn),
          ])}
        />
      }
    >
      {(labels) => (
        <>
          <div className="dLegend">
            <span>● LR</span>
            <span>◆ HGB</span> Δ churn ↑ · Δ địa lý →
          </div>
          <ResearchChart
            label="Thay đổi AUC địa lý theo trục ngang và churn theo trục dọc"
            options={{
              grid: {
                top: labels ? 35 : 22,
                left: 60,
                bottom: 35,
                right: 25,
                outerBoundsMode: "none",
              },
              tooltip: {
                trigger: "item",
                transitionDuration: 0,
                formatter: ({
                  value: v,
                  seriesName: n,
                }: {
                  value: number[];
                  seriesName: string;
                }) =>
                  ScientificTooltip(n + " · Lần " + v[2] + " · Fold " + v[3], [
                    "Δ địa lý " + signed(v[0]),
                    "Δ churn " + signed(v[1]),
                  ]),
              },
              xAxis: {
                type: "value",
                min: left,
                max: right,
                interval: zoom ? 0.004 : 0.0325,
                axisLabel: {
                  hideOverlap: true,
                  formatter: (v: number) => number(v, zoom ? 3 : 4),
                  showMaxLabel: false,
                },
              },
              yAxis: {
                type: "value",
                min: lower,
                max: upper,
                interval: 0.001,
                axisLabel: { formatter: axes, hideOverlap: true },
              },
              series: (["LR", "HGB"] as const)
                .filter((m) => filter === "Cả hai" || filter === m)
                .map((m, i) => ({
                  type: "scatter",
                  name: m,
                  symbol: m === "LR" ? "circle" : "diamond",
                  symbolSize: zoom
                    ? m === "LR"
                      ? 9
                      : 12
                    : m === "LR"
                      ? 11
                      : 15,
                  itemStyle: { color: colors[m] },
                  data: points
                    .filter((x) => x.model === m)
                    .map((x) => [x.geography, x.churn, x.repeat, x.fold]),
                  label: {
                    show: labels,
                    position: "top",
                    formatter: ({ value: v }: { value: number[] }) =>
                      v[2] + "." + v[3],
                  },
                  labelLayout: { hideOverlap: true },
                  ...(i
                    ? {}
                    : {
                        markLine: {
                          silent: true,
                          symbol: "none",
                          label: { show: false },
                          lineStyle: { color: "#8194ad" },
                          data: zoom
                            ? [{ yAxis: 0 }]
                            : [{ xAxis: 0 }, { yAxis: 0 }],
                        },
                        markArea: {
                          silent: true,
                          data: (zoom
                            ? [
                                [left, 0, right, upper],
                                [left, lower, right, 0],
                              ]
                            : areas
                          ).map(([a, b, c, e], j) => [
                            {
                              xAxis: a,
                              yAxis: b,
                              itemStyle: {
                                color: [
                                  "#4989df18",
                                  "#9371d71c",
                                  "#dd9c3817",
                                  "#a0b3ca15",
                                ][j],
                              },
                            },
                            { xAxis: c, yAxis: e },
                          ]),
                        },
                      }),
                })),
            }}
          />
          <div className="dQuad">
            {[
              "Địa lý ↓ · Churn ↑",
              "Địa lý ↑ · Churn ↑",
              "Địa lý ↓ · Churn ↓",
              "Địa lý ↑ · Churn ↓",
            ].map((s, i) => (
              <span key={s}>
                {s} <b>{counts[i]}</b>
              </span>
            ))}
          </div>
        </>
      )}
    </Panel>
  );
}
function Forest() {
  return (
    <Panel
      title="Khoảng tin cậy của Δ"
      phase="C5.2"
      source="v1_vs_v2 · 95% · 2.000 lượt bootstrap ghép cặp"
      note="Cả hai khoảng địa lý nằm dưới 0. Cả hai khoảng churn chứa 0, chưa đủ để kết luận tương đương hoặc không thua kém."
      table={
        <Table
          title="Bảng ước lượng và CI 95%"
          head={["Mô hình", "Đích", "V1", "V2", "Δ", "CI 95%"]}
          rows={d.auc.map((x) => [
            x.model,
            title(x.task),
            fmt(x.V1),
            fmt(x.V2),
            signed(x.delta),
            ci(x.delta_lo, x.delta_hi),
          ])}
        />
      }
    >
      {(labels) => (
        <>
          {["geography", "churn"].map((task, i) => {
            const min = i ? -0.001 : -0.06,
              max = i ? 0.002 : 0.01;
            return (
              <section className="dForest" key={task}>
                <h3>{title(task)} · Δ ROC-AUC</h3>
                {d.auc
                  .filter((x) => x.task === task)
                  .map((x) => (
                    <div key={x.model}>
                      <strong>{x.model}</strong>
                      <Range
                        value={x.delta}
                        lo={x.delta_lo}
                        hi={x.delta_hi}
                        min={min}
                        max={max}
                        refValue={0}
                        color={x.model === "LR" ? colors.LR : colors.HGB}
                      />
                      <b>{signed(x.delta)}</b>
                      {labels && <small>{ci(x.delta_lo, x.delta_hi)}</small>}
                    </div>
                  ))}
                <div>
                  <span />
                  <div className="dScale">
                    <span>{axes(min)}</span>
                    <span>{axes(max)}</span>
                  </div>
                  <span />
                </div>
              </section>
            );
          })}
          <p>Vạch đứt ở 0 · Hai thang đo riêng</p>
        </>
      )}
    </Panel>
  );
}
export function Trade({
  model,
  view,
  select,
}: {
  model: string;
  view: string;
  select: (s: string) => void;
}) {
  const rows = d.auc.filter((x) => x.model === model);
  return (
    <>
      <div className="dRow">
        <Pick
          label="Mô hình"
          items={["LR", "HGB"]}
          value={model}
          set={select}
        />
        <span>
          {view === "overview"
            ? "KPI · 60 cặp · 3 lần × 5 fold · 41.010 dòng đủ điều kiện"
            : view === "cost"
              ? "C5.2 · Churn hồi cứu · 20 kịch bản"
              : view === "groups"
                ? "Validation · 3 seed · C3 và C4"
                : "Test tái dựng · 3 seed · C1–C2"}
        </span>
        <details>
          <summary title="ROC-AUC đo khả năng xếp hạng. CI là khoảng tin cậy.">
            Thuật ngữ
          </summary>
          <p>
            ROC-AUC đo khả năng xếp hạng hai lớp. Outer fold là phần đánh giá
            ngoài. CI là khoảng tin cậy. LR là hồi quy logistic, HGB là cây tăng
            cường theo histogram.
          </p>
        </details>
      </div>
      {view === "overview" ? (
        <>
          <Cards
            ids={rows.flatMap((x) =>
              ["V2", "delta"].map((k) => x.model + x.task + k),
            )}
            rows={rows.flatMap((x) => [
              [
                title(x.task) + " · ROC-AUC",
                fmt(x.V2),
                "V2 · V1 = " + fmt(x.V1),
              ],
              [
                x.task === "churn" ? "Δ Utility" : "Δ Privacy",
                signed(x.delta),
                model + " · V2 − V1",
              ],
            ])}
          />
          <div className="dGrid">
            <Scatter />
            <Forest />
          </div>
        </>
      ) : view === "components" ? (
        <Components model={model} />
      ) : view === "groups" ? (
        <Groups model={model} />
      ) : (
        <Cost model={model} />
      )}
    </>
  );
}
