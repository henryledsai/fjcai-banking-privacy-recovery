import { Cite } from "@/features/methodology/evidence";
import Link from "next/link";
import { useState } from "react";
import d from "@/lib/data/risk.json";
import { colors } from "@/components/charts/theme";
import { number, pct, ci } from "@/lib/formatting";
import { Cards, Panel, Range, Table, fmt } from "./common";
import { Direct } from "./direct";
const names: Record<string, string> = {
  geography: "Địa lý",
  gender: "Giới tính",
  age: "Nhóm tuổi",
  balance: "Nhóm số dư · 18 trường",
  married: "Mã hôn nhân",
  occupation: "Nghề nghiệp",
};
const labels: Record<string, string> = {
  majority: "Đa số",
  prior: "Xác suất train",
  random: "Rút theo biên",
  LR: "LR",
  HGB: "HGB",
};
const score = (task: string, method: string) =>
  d.primary.find((x) => x.task === task && x.method === method)!;
function Overview({ macro = false }: { macro?: boolean }) {
  const rows = d.primary.filter(
    (x) => x.metric === (macro ? "macro_f1" : "roc_auc"),
  );
  const tasks = Object.keys(names).filter((t) =>
    rows.some((x) => x.task === t),
  );
  return (
    <Panel
      title={macro ? "Macro F1 · Đa lớp" : "ROC-AUC · Nhị phân"}
      phase="C5.3"
      source="residual_privacy_assessment · 15 fold · CI 95% · trục 0–1"
      note={
        macro
          ? "Nghề có tín hiệu trên mốc rút theo biên. Với mã hôn nhân, cả LR và HGB đều thấp hơn mốc này. Macro F1 cho các lớp trọng số bằng nhau."
          : "Nhóm số dư có AUC cao dù đã chặn hai trường. Giới tính gần 0,5 trong thiết kế này. AUC đo thứ hạng, không cho biết tỷ lệ dự đoán đúng."
      }
      table={
        <Table
          title="Bảng điểm, ba mốc đối chứng và CI"
          head={["Đích", "Phương pháp", "Điểm", "CI 95%"]}
          rows={rows.map((x) => [
            names[x.task],
            labels[x.method],
            fmt(x.mean),
            ci(x.lo, x.hi),
          ])}
        />
      }
    >
      {(show) => (
        <>
          {tasks.map((t) => (
            <section className="dForest" key={t}>
              <h3>
                {names[t]}{" "}
                <small>Đa số · {fmt(score(t, "majority").mean)}</small>
              </h3>
              {(["LR", "HGB"] as const).map((m) => {
                const x = score(t, m);
                return (
                  <div key={m}>
                    <strong>{m}</strong>
                    <Range
                      value={x.mean}
                      lo={x.lo}
                      hi={x.hi}
                      min={0}
                      max={1}
                      refValue={score(t, "majority").mean}
                      color={colors[m]}
                    />
                    <b>
                      <Cite id={"primary" + x.task + x.method + x.metric}>
                        {fmt(x.mean)}
                      </Cite>
                    </b>
                    {show && <small>{ci(x.lo, x.hi)}</small>}
                  </div>
                );
              })}
            </section>
          ))}
          <p>
            Vạch đứt là mốc đa số. Điểm và đoạn ngang biểu diễn trung bình và CI
            95%. Bật nhãn để đọc hai cận.
          </p>
        </>
      )}
    </Panel>
  );
}
function Controlled() {
  const rows = d.primary.filter(
    (x) => x.task === "balance" && ["HGB", "LR"].includes(x.method),
  );
  return (
    <>
      <Cards
        rows={[
          ["01 · Candidate A", "20 trường", "Có số dư nhiễu"],
          ["02 · Chặn nguồn", "−2 trường", "balance và balance_income_ratio"],
          ["03 · Quan sát", "18 trường", "Vẫn giữ monthly_ir"],
          ["04 · Phân loại", "LR / HGB", "Dưới hoặc từ trung vị train"],
        ]}
      />
      <article className="box chart">
        <h2>Khả năng phân biệt hai nhóm số dư</h2>
        <p className="source">
          C5.3 · residual_privacy_assessment · primary · bootstrap ghép theo
          dòng
        </p>
        <Table
          head={["Mô hình", "ROC-AUC", "CI 95%", "Mốc đa số"]}
          rows={rows.map((x) => [
            x.method,
            fmt(x.mean),
            ci(x.lo, x.hi),
            fmt(score("balance", "majority").mean),
          ])}
        />
        <p>
          Tra cứu ROC-AUC · <Cite id="primarybalanceLRroc_auc">LR</Cite> ·{" "}
          <Cite id="primarybalanceHGBroc_auc">HGB</Cite>
        </p>
        <p>
          Hai mô hình vẫn phân biệt được nhóm sau khi loại nguồn trực tiếp và
          biến dẫn xuất. ROC-AUC đo thứ hạng giữa hai lớp. Không thể chuyển
          thành accuracy hoặc tỷ lệ khôi phục số dư chính xác. Không ghép với
          churn 20 trường hoặc lấy hiệu với B4.
        </p>
        <Link href="/residual-risk/?view=proxy">
          Xem các tín hiệu gián tiếp →
        </Link>{" "}
        ·{" "}
        <Link href="/inference/?target=Balance%20Group">
          Đối chiếu thiết kế B4 →
        </Link>
      </article>
    </>
  );
}
function Proxy() {
  const [task, set] = useState("balance");
  const rows = d.proxy
    .filter((x) => x.task === task)
    .sort((a, b) => (b.matched_accuracy ?? -1) - (a.matched_accuracy ?? -1));
  return (
    <div className="dGrid">
      <Panel
        title="Tra nhãn qua trường đại diện"
        phase="C5.3"
        source="residual_privacy_assessment · proxy · validation trong"
        tools={
          <select
            aria-label="Đích proxy"
            value={task}
            onChange={(e) => set(e.target.value)}
          >
            {Object.entries(names).map(([k, n]) => (
              <option key={k} value={k}>
                {n}
              </option>
            ))}
          </select>
        }
        note="Tra nhãn phổ biến nhất theo khóa train, hòa chọn mã nhỏ. Độ phủ tính trên 123.030 lượt lặp. Chỉ đo độ đúng khi khớp. Không có mốc đa số riêng cho phần khớp trong bảng nguồn."
        table={
          <Table
            title="Bảng khóa và lượt khớp"
            head={["Khóa", "Khớp", "Đúng", "Độ phủ", "Đúng khi khớp"]}
            rows={rows.map((x) => [
              x.fields,
              number(x.matched),
              number(x.correct),
              pct(x.coverage),
              x.matched_accuracy === null
                ? "Không xác định"
                : pct(x.matched_accuracy),
            ])}
          />
        }
      >
        {(show) => (
          <>
            <div className="dLegend">
              <span>● Độ phủ</span>
              <span>● Đúng khi khớp</span>0–100%
            </div>
            {rows.map((x) => (
              <div key={x.fields} className="dProxy">
                <b>{x.fields}</b>
                {[x.coverage, x.matched_accuracy].map((v, i) =>
                  v === null ? (
                    <small key={i}>Không có khóa khớp</small>
                  ) : (
                    <div key={i} title={pct(v)}>
                      <span style={{ flex: 1 }}>
                        <i
                          style={{
                            width: v * 100 + "%",
                            background: i ? colors.HGB : colors.LR,
                          }}
                        />
                      </span>
                      {show && (
                        <small
                          style={{
                            width: 80,
                            textAlign: "right",
                            whiteSpace: "nowrap",
                          }}
                        >
                          {pct(v, 2)}
                        </small>
                      )}
                    </div>
                  ),
                )}
              </div>
            ))}
            <p>
              monthly_ir_decile chia theo 10 nhóm học từ train. Với số dư, phân
              nhóm thu nhập và customer_segment mang tín hiệu mạnh. Không phát
              hiện proxy xác định trong 2.400 phép kiểm. Điều này chưa loại trừ
              quan hệ ẩn.
            </p>
          </>
        )}
      </Panel>
      <article className="box chart">
        <h2>Tên và token có thể liên kết</h2>
        <p className="source">
          B1 · MULTI_ATTRIBUTE_PROXY_AUDIT · C3 · c3_token_linkability_summary
        </p>
        <p>
          Trong B1, tên gốc và token tên tra được giới trên 16.000, 16.000 và
          15.990 dòng trong 16.000 dòng mỗi seed. Tất cả khóa khớp đều đúng. C3
          so sánh token với biểu diễn đã gộp danh mục hiếm của LR và HGB.
        </p>
        <Table
          head={["Seed", "Biểu diễn", "Độ phủ", "Đúng khi khớp"]}
          rows={d.tokens.map((x) => [
            x.seed,
            x.encoding,
            pct(+x.coverage),
            pct(+x.conditional_accuracy),
          ])}
        />
        <p>
          Đây là tra cứu trên validation, không phải AUC mô hình. Khi nhiều tên
          có giới khác nhau dùng chung mã hiếm, độ đúng có điều kiện chỉ còn
          khoảng 51%.
        </p>
        <h3>Candidate A · Not applicable</h3>
        <p>
          Không phát hành token tên nên phép tra này không áp dụng. Sáu trường
          phân đoạn và hành vi chưa xác minh được nguồn gốc. Tín hiệu proxy chưa
          chứng minh quan hệ nhân quả hay việc đưa thẳng nhãn vào mô hình.
        </p>
        <Link href="/inference/?target=Gender">Xem quy tắc chặn tên →</Link>
      </article>
    </div>
  );
}
export function Risk({ view }: { view: string }) {
  if (view === "direct") return <Direct />;
  if (view === "controlled") return <Controlled />;
  if (view === "proxy") return <Proxy />;
  if (view === "limits")
    return (
      <article className="box chart">
        <h2>Giới hạn bằng chứng</h2>
        <p className="source">
          scientific_limitations · experiment_provenance · C6.1.0
        </p>
        {[
          [
            "Nguồn dữ liệu",
            "Dữ liệu tổng hợp, thiếu mã sinh gốc. Unknown provenance áp dụng cho sáu trường phân đoạn và hành vi. Không thể suy ra chiều phụ thuộc.",
          ],
          [
            "Phạm vi đánh giá",
            "Internal Robustness Evaluation trên 41.010 dòng đủ điều kiện. Mỗi dòng có vai trò đánh giá ngoài lặp lại. Các phân hoạch phụ thuộc, chưa có xác nhận độc lập.",
          ],
          [
            "Bất định",
            "Bootstrap 2.000 lượt giữ cố định mô hình, fold và ngưỡng. CI không bao gồm biến thiên khi fit lại. Giữ cảnh báo sáu CI ECE và một CI Spearman phụ.",
          ],
          [
            "Diễn giải",
            "Chưa có biên tương đương nghiệp vụ. Không cộng chỉ số khác thang đo thành điểm rủi ro chung. Chưa thể kết luận an toàn cho sáu thuộc tính.",
          ],
        ].map(([h, p]) => (
          <section className="dForest" key={h}>
            <h3>{h}</h3>
            <p>{p}</p>
          </section>
        ))}
      </article>
    );
  return (
    <>
      <div className="dRow">
        Candidate A · 41.010 dòng · 3 lần × 5 fold · Địa lý dùng lại C5.2{" "}
        <Link href="/inference/">Xem thiết kế B4 →</Link>
      </div>
      <div className="dGrid">
        <Overview />
        <Overview macro />
      </div>
    </>
  );
}
