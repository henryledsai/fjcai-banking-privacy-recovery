"use client";
import { Suspense } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { ArrowUpRight } from "lucide-react";
import { Risk } from "./risk";
import { Trade } from "./trade";
import "./explore.css";

function Explorer({ risk }: { risk: boolean }) {
  const params = useSearchParams();
  const tabs = risk
    ? {
        overview: "Sáu thuộc tính",
        direct: "Phơi lộ số dư",
        controlled: "Suy luận có kiểm soát",
        proxy: "Proxy & token",
        limits: "Giới hạn",
      }
    : {
        overview: "Đánh đổi",
        components: "Thành phần bảo vệ",
        groups: "Nhóm đặc trưng",
        cost: "Chi phí vận hành",
      };
  const view =
    Object.keys(tabs).find((k) => k === params.get("view")) ?? "overview";
  const model = params.get("model") === "HGB" ? "HGB" : "LR";
  const change = (key: string, value: string) => {
    const u = new URL(location.href);
    u.searchParams.set(key, value);
    window.history.pushState(null, "", u);
  };
  return (
    <div className="d5">
      <div className="heading">
        <div>
          <h1>{risk ? "Rủi ro còn lại" : "Privacy–Utility"}</h1>
          <p>
            {risk
              ? "Candidate A còn để lộ thông tin qua những kênh nào?"
              : "Khi khả năng suy luận địa lý giảm, khả năng phân biệt khách hàng rời bỏ thay đổi ra sao?"}
          </p>
        </div>
        <Link href={risk ? "/privacy-utility/" : "/residual-risk/"}>
          {risk ? "Privacy–Utility" : "Rủi ro còn lại"}{" "}
          <ArrowUpRight size={16} />
        </Link>
      </div>
      <div className="dTabs">
        {Object.entries(tabs).map(([id, name]) => (
          <button
            key={id}
            aria-pressed={view === id}
            onClick={() => change("view", id)}
          >
            {name}
          </button>
        ))}
      </div>
      {risk ? (
        <Risk view={view} />
      ) : (
        <Trade view={view} model={model} select={(v) => change("model", v)} />
      )}
      <details className="box chart">
        <summary title="Xem tệp nguồn, ý nghĩa chỉ số và quy trình đối chiếu">
          Nguồn bằng chứng và cách đọc
        </summary>
        <p>
          Trong gói nghiệm thu, mở dashboard/evidence/dashboard và đối chiếu
          JSON với schema cùng tên. Các bảng bổ sung nằm trong evidence/data.
        </p>
        <p>
          {risk
            ? "residual_privacy_assessment.json · primary, proxy. direct_balance_exposure.json · folds, distance, statistics. c3_token_linkability_summary.csv ghi phép tra tên."
            : "v1_vs_v2.json · outer, ci, validation. privacy_utility_analysis.json · components, diagnostic, test. operational_cost.json · cost. Các bảng c52_mean_metrics, c3_feature_groups và c1_2_representation_mapping bổ sung chi tiết."}
        </p>
        <p>
          ROC-AUC đo thứ hạng hai lớp. Macro F1 lấy trung bình F1 đều theo lớp.
          CI 95% là khoảng tin cậy có điều kiện trên mô hình và ngưỡng đã fit.
          Coverage là tỷ lệ lượt tìm thấy khóa.
        </p>
      </details>
      <p className="source">
        C6.1.0 · PASS_WITH_LIMITATIONS ·{" "}
        {risk
          ? "C5.3 · Địa lý kế thừa C5.2"
          : "C1–C4 và C5.2 có phân hoạch khác nhau"}{" "}
        · Dữ liệu tổng hợp · Chưa xác nhận độc lập
      </p>
    </div>
  );
}
export default function Explore({ risk }: { risk: boolean }) {
  return (
    <Suspense fallback={<p>Đang đọc bằng chứng…</p>}>
      <Explorer risk={risk} />
    </Suspense>
  );
}
