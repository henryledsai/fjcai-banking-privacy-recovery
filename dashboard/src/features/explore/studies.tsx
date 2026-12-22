import { useState } from "react";
import { ResearchChart } from "@/components/charts";
import { colors } from "@/components/charts/theme";
import { number, signed, ci } from "@/lib/formatting";
import d from "@/lib/data/trade.json";
import { Cards, Pick, Panel, Table, fmt, Bars } from "./common";
type Props = { model: string };
export function Components({ model }: Props) {
  const [target, set] = useState("Địa lý");
  const rows = d.components.filter(
    (x) =>
      x.model === model &&
      x.task === (target === "Địa lý" ? "geography" : "churn"),
  );
  const get = (a: string, b: string) =>
    rows.find((x) => x.left === a && x.right === b)!.delta_roc_auc_mean;
  const interaction = get("full", "noise-only") - get("token-only", "raw");
  const values = d.mapping.map((x) => ({
    ...x,
    delta: x.fit_condition === "raw" ? 0 : get(x.fit_condition, "raw"),
  }));
  return (
    <div className="dGrid">
      <Panel
        title="Chín điều kiện bảo vệ"
        phase="C1–C2"
        source="privacy_utility_analysis · Δ ROC-AUC so với Raw · trung bình 3 seed"
        tools={
          <Pick
            label="Tác vụ"
            items={["Địa lý", "Churn"]}
            value={target}
            set={set}
          />
        }
        note={
          <>
            Tương tác token × nhiễu = {signed(interaction, 10)}. Tính (Full −
            Noise-only) − (Token-only − Raw). Hiệu nhỏ có thể phụ thuộc cách học
            và sai số số học. Không suy ra tác động nhân quả.
          </>
        }
        table={
          <>
            <Table
              title="Tám đối chiếu gốc"
              head={["Trái", "Phải", "Δ AUC"]}
              rows={rows.map((x) => [
                x.left,
                x.right,
                signed(x.delta_roc_auc_mean, 10),
              ])}
            />
            <Table
              title="C1 · Theo seed"
              head={[
                "Seed",
                "Địa lý Raw",
                "Full địa lý",
                "Churn Raw",
                "Full churn",
              ]}
              rows={d.test
                .filter((x) => x.model === model)
                .map((x) => [
                  String(x.seed),
                  fmt(x.raw_auc_privacy),
                  fmt(x.full_auc_privacy),
                  fmt(x.raw_auc_utility),
                  fmt(x.full_auc_utility),
                ])}
            />
          </>
        }
      >
        {(labels) => (
          <Bars
            rows={values.map((x) => [x.condition, x.delta, signed(x.delta, 9)])}
            labels={labels}
          />
        )}
      </Panel>
      <article className="box chart">
        <h2>Năm biểu diễn đầu vào</h2>
        <p className="source">
          c1_2_representation_mapping · Alias dùng lại cùng lượt fit
        </p>
        <Table
          head={["Điều kiện", "Fit", "Trường", "Δ AUC"]}
          rows={values.map((x) => [
            x.condition,
            x.alias === "True" ? "↳ " + x.fit_condition : "Riêng",
            x.n_fields,
            signed(x.delta, 9),
          ])}
        />
        <p>
          Token nhất quán giữ quan hệ bằng nhau. Nhiễu Gaussian dùng σ = 0,01.
          ID và digest đều bị loại trước learner nên chưa đánh giá đóng góp độc
          lập của SHA-256. Xóa định danh bỏ cả tên và địa chỉ.
        </p>
      </article>
    </div>
  );
}
export function Groups({ model }: Props) {
  const [group, set] = useState("G2");
  const groups = Array.from(new Set(d.groups.map((x) => x.group)));
  const effect = (g: string, t: string) =>
    d.diagnostic.find(
      (x) => x.model === model && x.task === t && x.config === g,
    )!.delta_roc_auc_mean;
  const [task, choose] = useState("Địa lý");
  return (
    <div className="dGrid">
      <Panel
        title="Ảnh hưởng khi bỏ từng nhóm"
        phase="C3"
        source="privacy_utility_analysis · Δ ROC-AUC so với Full · validation"
        tools={
          <Pick
            label="Đích"
            items={["Địa lý", "Churn"]}
            value={task}
            set={choose}
          />
        }
        note={
          <>
            Bỏ G2 làm AUC địa lý thay đổi {signed(effect("G2", "geography"))}.
            Bỏ G4 làm AUC churn thay đổi {signed(effect("G4", "churn"))}. Mỗi
            phép bỏ nhóm có thể ảnh hưởng cả trường dẫn xuất.
          </>
        }
        table={
          <Table
            title="Bảng chẩn đoán C3"
            head={["Nhóm bỏ", "Δ địa lý", "Δ churn"]}
            rows={groups.map((g) => [
              g,
              signed(effect(g, "geography")),
              signed(effect(g, "churn")),
            ])}
          />
        }
      >
        {(labels) => (
          <>
            <Bars
              labels={labels}
              rows={groups.map((g) => {
                const v = effect(g, task === "Địa lý" ? "geography" : "churn");
                return [g, v, signed(v)];
              })}
            />
            <Pick label="Nhóm" items={groups} set={set} value={group} />
            <p>
              {group} ·{" "}
              {d.groups
                .filter((x) => x.group === group)
                .map(
                  (x) =>
                    x.field +
                    (x.derived ? " → " + x.derived.replaceAll("|", ", ") : ""),
                )
                .join(" · ")}
            </p>
          </>
        )}
      </Panel>
      <article className="box chart">
        <span className="phase">C4 · validation</span>
        <h2>Candidate A trên tập xác thực</h2>
        <p className="source">
          v1_vs_v2 · validation · AUC trung bình và hiệu so với Full
        </p>
        <Table
          head={["Cấu hình", "Địa lý", "Δ địa lý", "Churn", "Δ churn"]}
          rows={d.validation
            .filter((x) => x.model === model)
            .map((x) => [
              x.config === "V2" ? "A · G1 + G2" : x.config,
              fmt(x.privacy_mean),
              signed(x.delta_privacy_mean),
              fmt(x.utility_mean),
              signed(x.delta_utility_mean),
            ])}
        />
        <p>
          Candidate A bỏ tên, địa chỉ và bốn trường nhân khẩu học. Mức giảm địa
          lý gần với khi chỉ bỏ G2. Nhánh này dùng để chọn cấu hình. Đánh giá độ
          bền nội bộ C5.2 nằm ở mục Đánh đổi.
        </p>
      </article>
    </div>
  );
}
export function Cost({ model }: Props) {
  const [policy, set] = useState("A"),
    [ratio, pick] = useState("5");
  const list = d.cost.filter((x) => x.model === model && x.policy === policy);
  const row = list.find((x) => x.ratio === +ratio)!;
  const decisions = d.decisions.filter(
    (x) => x.model === model && x.policy === policy,
  );
  const f = (x: number) => number(x, 3);
  return (
    <>
      <div className="dRow">
        Chính sách ngưỡng{" "}
        <Pick label="Policy" items={["A", "B"]} value={policy} set={set} /> C_FN
        / C_FP{" "}
        <Pick
          label="Tỷ lệ"
          items={list.map((x) => String(x.ratio))}
          set={pick}
          value={ratio}
        />
      </div>
      <Cards
        ids={["V1_1000", "V2_1000", "delta_1000"].map(
          (k) => model + policy + ratio + k,
        )}
        rows={[
          ["V1 / 1.000", f(row.V1_1000), "Full"],
          ["V2 / 1.000", f(row.V2_1000), "Candidate A"],
          [
            "Δ chi phí",
            signed(row.delta_1000, 3),
            row.reduced + "/15 fold giảm",
          ],
          [
            "Hòa vốn · r",
            row.break_even === "none" ? "Không có" : f(+row.break_even),
            "Nghiệm dương theo trung bình",
          ],
        ]}
      />
      <div className="dGrid">
        <Panel
          title="Chi phí giả định trên 1.000 dòng"
          phase="C5.2"
          source="operational_cost · Δ = V2 − V1 · trục ngang là tỷ lệ r"
          note={
            <>
              Ở r = {ratio}, chi phí trung bình{" "}
              {row.delta > 0 ? "tăng" : "giảm"} {f(Math.abs(row.delta_1000))}.
              CI 95% của Δ {ci(row.lo, row.hi)}. Xem cả số fold giảm khi đánh
              giá mức độ ổn định.
            </>
          }
          table={
            <Table
              title="Bảng chi phí theo tỷ lệ"
              head={["r", "V1", "V2", "Δ", "CI 95%", "Fold giảm"]}
              rows={list.map((x) => [
                String(x.ratio),
                f(x.V1_1000),
                f(x.V2_1000),
                signed(x.delta_1000, 3),
                ci(x.lo, x.hi),
                String(x.reduced),
              ])}
            />
          }
        >
          {(labels) => (
            <ResearchChart
              label="Chênh lệch chi phí theo tỷ lệ FN trên FP"
              options={{
                grid: { left: 52, right: 32, top: 30, bottom: 35 },
                tooltip: {
                  trigger: "item",
                  formatter: ({ dataIndex: i }: { dataIndex: number }) =>
                    "r = " +
                    list[i].ratio +
                    " · Δ " +
                    signed(list[i].delta_1000, 3),
                },
                xAxis: { type: "category", data: list.map((x) => x.ratio) },
                yAxis: { type: "value", name: "Δ / 1.000" },
                series: [
                  {
                    type: "line",
                    color: colors.LR,
                    symbol: "circle",
                    data: list.map((x) => ({
                      value: x.delta_1000,
                      symbolSize: x === row ? 18 : 9,
                      itemStyle: { color: x === row ? colors.V2 : colors.LR },
                    })),
                    label: {
                      show: labels,
                      position: "top",
                      formatter: ({ value }: { value: number }) =>
                        signed(value, 2),
                    },
                  },
                ],
              }}
            />
          )}
        </Panel>
        <article className="box chart">
          <h2>Quyết định tại ngưỡng</h2>
          <p className="source">
            c52_mean_metrics · Trung bình mỗi fold 8.202 dòng
          </p>
          <Table
            head={["Phiên bản", "Ngưỡng", "FP", "FN"]}
            rows={decisions.map((x) => [
              x.pipeline,
              fmt(+x.threshold),
              f(+x.fp),
              f(+x.fn),
            ])}
          />
          <p>
            {policy === "A"
              ? "A chọn ngưỡng riêng cho mỗi phiên bản theo balanced accuracy trên validation trong."
              : "B áp ngưỡng V1 cho cả hai phiên bản để giữ cố định ngưỡng."}
          </p>
          <p>
            FP là báo động sai, FN là bỏ sót. Quy ước chi phí một FP bằng 1 và
            một FN bằng r. Chi phí = (FP + r × FN) × 1.000 / 8.202.
          </p>
          <p>
            Đây là kịch bản hồi cứu. Chưa có căn cứ quy đổi sang tiền hoặc xác
            định lợi ích kinh doanh.
          </p>
        </article>
      </div>
    </>
  );
}
