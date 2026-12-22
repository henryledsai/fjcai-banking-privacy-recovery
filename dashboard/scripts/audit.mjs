import fs from "node:fs";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
export function auditIndex(d, files) {
  const history = fs.readFileSync("evidence/history-index.json");
  assert.equal(
    createHash("sha256").update(history).digest("hex"),
    "f84cafd40c46b28779dc858457d36858dc63b9ea0743692a02b0325a53a040c2",
  );
  const refs = JSON.parse(history);
  const rows = [];
  const add = (id, file, key, phase, metric, value, x = {}) => {
    const hash = files["dashboard/" + file + ".json"];
    assert(hash && value != null);
    rows.push({
      id,
      file,
      key,
      phase,
      metric,
      value: String(value),
      target: "",
      model: "",
      method: "",
      pool: "",
      condition: "",
      sample: "",
      ci: "",
      bootstrap: 0,
      protocol: phase,
      origin: "",
      note: "",
      scope: "Tổng hợp C6",
      ...x,
      hash,
    });
  };
  const dataset = d.dataset_overview.dataset[0],
    summary = d.project_overview.overview[0];
  for (const [k, n] of Object.entries({
    rows: "Bản ghi tổng hợp",
    fields: "Trường gốc",
    eligible: "Đủ điều kiện",
    excluded_test_union: "Hợp test lịch sử",
  }))
    add(k, "dataset_overview", "dataset[0]." + k, "C6", n, dataset[k]);
  for (const [k, n] of Object.entries({
    modules: "Mô-đun",
    benchmark: "Tổ hợp B4",
    pairs: "Cặp Raw–Full",
    ablation: "Ablation",
    matched: "Ô khớp trên 122",
  }))
    add(k, "project_overview", "overview[0]." + k, "C6", n, summary[k]);
  const { results, pairs } = d.v1_benchmark;
  for (const [k, n] of Object.entries({
    target: "Đích",
    family: "Họ mô hình",
    method: "Phương pháp",
  }))
    add(
      k,
      "v1_benchmark",
      "distinct(results[]." + k + ")",
      "B4",
      n,
      new Set(results.map((x) => x[k])).size,
    );
  d.modular_pipeline_architecture.modules.forEach((x, i) =>
    add(
      "module" + i,
      "modular_pipeline_architecture",
      "modules[" + i + "].module",
      "C6",
      "Trách nhiệm " + x.position,
      x.module,
      { note: x.candidate },
    ),
  );
  const b4 = (x) => ({
    target: x.target,
    model: x.family,
    method: x.method,
    pool: x.pooling || "",
    condition: x.condition || "Full − Raw",
    protocol: x.protocol_version || x.Raw_version + " / " + x.Full_version,
    sample: x.seed ? "Seed " + x.seed : "Seed 42, 43, 44",
    scope: "Test 16.000 / seed · 80.000 dòng",
    note: "Các test lịch sử có phần giao. Khoảng ghép chỉ áp dụng cho hiệu theo seed.",
  });
  const id = (x) =>
    [x.target, x.method, x.condition, x.seed || "Tất cả"].join("|");
  results.forEach((x, i) => {
    assert(refs[x.source_file]);
    add(
      id(x),
      "v1_benchmark",
      "results[" + i + "].score",
      "B4",
      x.primary_metric,
      x.score,
      {
        ...b4(x),
        origin:
          x.source_file +
          " · dòng " +
          x.source_line +
          " · " +
          refs[x.source_file],
      },
    );
  });
  pairs.forEach((x, i) =>
    add(
      id(x),
      "v1_benchmark",
      "pairs[" + i + "].delta",
      "B4",
      "Δ " + x.primary_metric,
      x.delta,
      {
        ...b4(x),
        bootstrap: x.bootstrap_repetitions,
        ci: [x.lower, x.upper].join("|"),
      },
    ),
  );
  d.six_attribute_evaluation.scores.forEach((x, i) =>
    add(
      id(x),
      "six_attribute_evaluation",
      "scores[" + i + "].mean",
      "B4",
      x.primary_metric,
      x.mean,
      { ...b4(x), protocol: "B4 · trung bình 3 seed" },
    ),
  );
  const outer = {
    scope: "41.010 dòng đủ điều kiện",
    sample: "3 lần × 5 fold ngoài",
    bootstrap: 2000,
    note: "Độ bền nội bộ. Mô hình và ngưỡng cố định, chưa có xác nhận độc lập.",
  };
  d.v1_vs_v2.ci.forEach((x, i) => {
    if (x.metric === "auc")
      for (const k of ["V1", "V2", "delta"])
        add(
          x.model + x.task + k,
          "v1_vs_v2",
          "ci[" + i + "]." + k,
          "C5.2",
          "ROC-AUC",
          x[k],
          {
            ...outer,
            model: x.model,
            target: x.task,
            condition: k === "delta" ? "V2 − V1" : k,
            ci: [x[k + "_lo"], x[k + "_hi"]].join("|"),
          },
        );
  });
  d.operational_cost.cost.forEach((x, i) => {
    for (const k of ["V1_1000", "V2_1000", "delta_1000"])
      add(
        x.model + x.policy + x.ratio + k,
        "operational_cost",
        "cost[" + i + "]." + k,
        "C5.2",
        "Chi phí / 1.000",
        x[k],
        {
          ...outer,
          target: "churn",
          model: x.model,
          condition: k + " · " + x.policy + " · r=" + x.ratio,
          ci: k === "delta_1000" ? [x.lo, x.hi].join("|") : "",
          note: "Giả định FP = 1. Không quy đổi ra tiền.",
        },
      );
  });
  for (const [file, key] of [
    ["direct_balance_exposure", "statistics"],
    ["residual_privacy_assessment", "primary"],
    ["scientific_limitations", "flagged_intervals"],
  ]) {
    d[file][key].forEach((x, i) =>
      add(
        key + x.task + x.method + x.metric,
        file,
        key + "[" + i + "].mean",
        "C5.3",
        x.metric,
        x.mean,
        {
          ...outer,
          model: x.task === "direct" ? "" : x.method,
          target: x.task,
          condition: x.task === "balance" ? "A · 18 trường" : "A · 20 trường",
          ci: [x.lo, x.hi].join("|"),
          note:
            key === "flagged_intervals"
              ? "Cảnh báo phụ. Điểm nằm ngoài CI, chưa kết luận lỗi."
              : x.task === "geography"
                ? "Kế thừa từ C5.2. Không tính thêm lượt độc lập."
                : outer.note,
        },
      ),
    );
  }
  assert.equal(rows.length, new Set(rows.map((x) => x.id)).size);
  const models = Array.from(new Set(results.map((x) => x.family)), (family) => {
    const r = results.filter((x) => x.family === family);
    return {
      family,
      count: r.length,
      recovered: r.filter((x) => x.recovered).length,
      iterations: r.filter((x) => x.n_iter !== null).length,
      limits: [...new Set(r.map((x) => x.max_iter))],
      versions: [...new Set(r.map((x) => x.protocol_version))],
      passed: r.filter((x) => x.audit_status === "passed").length,
    };
  });
  return {
    catalog: rows,
    methodology: {
      dataset,
      models,
      flags: d.scientific_limitations.flagged_intervals,
      example: results[0],
    },
  };
}
