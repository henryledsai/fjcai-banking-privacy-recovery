import { useState } from "react";
import Link from "next/link";
import { ResearchChart } from "@/components/charts";
import d from "@/lib/data/risk.json";
import { number, pct, ci } from "@/lib/formatting";
import { Cards, Panel, Pick, Table, fmt } from "./common";
const metrics: Record<string, string> = {
  mae: "MAE",
  median_ae: "Trung vị sai số tuyệt đối",
  rmse: "RMSE",
  mean_relative: "Sai số tuyệt đối tương đối TB",
  pearson: "Pearson",
  spearman: "Spearman",
  retained: "Giữ nhóm",
  low_high: "Thấp → Cao",
  high_low: "Cao → Thấp",
};
const stat = (k: string) => d.statistics.find((x) => x.metric === k)!;
const bands = ["0–1", "1–5", "5–10", "10–25", "25–50", "50–100"].map(
  (name, i) => {
    const rows = d.distance.filter((x) => x.band === i);
    const sum = (key: "rate" | "n" | "up" | "down") =>
      rows.reduce((n, x) => n + x[key], 0);
    return {
      name,
      n: sum("n"),
      up: sum("up"),
      down: sum("down"),
      rate: sum("rate") / rows.length,
    };
  },
);
export function Direct() {
  const [mode, set] = useState("Đổi nhóm");
  const value = (x: (typeof bands)[number]) =>
    mode === "Đổi nhóm" ? x.rate : 1 - x.rate;
  return (
    <>
      <Cards
        ids={["retained", "low_high", "high_low"].map(
          (k) => "statisticsdirectA" + k,
        )}
        rows={[
          ["Giữ nhóm", pct(stat("retained").mean), "Theo trung vị Raw train"],
          ["Thấp → Cao", pct(stat("low_high").mean), "Trên toàn fold"],
          ["Cao → Thấp", pct(stat("high_low").mean), "Trên toàn fold"],
          [
            "Lượt đổi nhóm",
            number(bands.reduce((n, x) => n + x.up + x.down, 0)),
            "Trong 123.030 lượt lặp",
          ],
        ]}
      />
      <div className="dGrid">
        <Panel
          title="Khoảng cách đến trung vị"
          phase="C5.3"
          source="direct_balance_exposure · Phân vị khoảng cách trên train (%) · 15 fold"
          tools={
            <Pick
              label="Tỷ lệ"
              items={["Đổi nhóm", "Giữ nhóm"]}
              value={mode}
              set={set}
            />
          }
          note="Biến động tập trung trong 1% gần trung vị nhất. Từ phân vị thứ 5 trở đi chưa ghi nhận lượt đổi trong mẫu. Mỗi điểm là trung bình đều tỷ lệ của 15 fold."
          table={
            <Table
              title="Bảng khoảng cách và số lượt"
              head={["Phân vị", "Lượt", "Lên", "Xuống", "Đổi", "Giữ"]}
              rows={bands.map((x) => [
                x.name,
                number(x.n),
                number(x.up),
                number(x.down),
                pct(x.rate),
                pct(1 - x.rate),
              ])}
            />
          }
        >
          {(labels) => (
            <ResearchChart
              label={
                mode +
                " theo khoảng cách tuyệt đối từ số dư gốc tới trung vị train"
              }
              options={{
                grid: { top: 28, left: 50, right: 26, bottom: 55 },
                tooltip: {
                  trigger: "item",
                  formatter: ({ dataIndex: i }: { dataIndex: number }) =>
                    bands[i].name + "% · " + mode + " " + pct(value(bands[i])),
                },
                xAxis: {
                  type: "category",
                  data: bands.map((x) => x.name),
                  axisLabel: { interval: 0, rotate: 35 },
                },
                yAxis: {
                  type: "value",
                  min: 0,
                  max: mode === "Đổi nhóm" ? 30 : 100,
                  axisLabel: { formatter: "{value}%" },
                },
                series: [
                  {
                    type: "line",
                    symbol: "circle",
                    symbolSize: 10,
                    color: "#397ae0",
                    areaStyle: { opacity: 0.08 },
                    label: {
                      show: labels,
                      position: "top",
                      formatter: ({ value }: { value: number }) =>
                        number(value, 2) + "%",
                    },
                    labelLayout: { hideOverlap: true },
                    data: bands.map((x, i) => ({
                      value: value(x) * 100,
                      label: {
                        offset: [
                          0,
                          i % 2 ? (mode === "Giữ nhóm" ? 28 : -16) : 0,
                        ],
                      },
                    })),
                  },
                ],
              }}
            />
          )}
        </Panel>
        <article className="box chart">
          <h2>Phơi lộ khi thấy số dư nhiễu</h2>
          <p className="source">
            Candidate A · 20 trường · không fit mô hình · đơn vị số dư gốc
          </p>
          <Table
            head={["Chỉ số", "Trung bình"]}
            rows={Object.entries(metrics).map(([key, name]) => [
              name,
              key === "spearman"
                ? fmt(
                    d.folds.reduce((s, x) => s + x.spearman, 0) /
                      d.folds.length,
                  )
                : [
                      "mean_relative",
                      "retained",
                      "low_high",
                      "high_low",
                    ].includes(key)
                  ? pct(stat(key).mean)
                  : fmt(stat(key).mean),
            ])}
          />
          <p>
            Áp cùng trung vị Raw train, bằng ngưỡng thuộc nhóm cao. Tương quan
            và tỷ lệ giữ nhóm cao chưa chứng minh khôi phục chính xác. Spearman
            chỉ báo cáo điểm do cảnh báo CI phụ.
          </p>
          <details>
            <summary>CI 95% và chi tiết từng fold</summary>
            <Table
              head={["Chỉ số", "CI 95% · thang gốc"]}
              rows={d.statistics
                .filter((x) => metrics[x.metric])
                .map((x) => [metrics[x.metric], ci(x.lo, x.hi)])}
            />
            <Table
              head={["Lần / fold", "Trung vị train", "Giữ", "Lên", "Xuống"]}
              rows={d.folds.map((x) => [
                x.repeat + " / " + x.fold,
                number(x.median_train, 1),
                pct(x.retained),
                String(x.n_up),
                String(x.n_down),
              ])}
            />
          </details>
          <Link href="/residual-risk/?view=controlled">
            Khi chặn số dư thì sao? →
          </Link>
        </article>
      </div>
    </>
  );
}
