import assert from "node:assert/strict";
const close = (x, y) =>
  assert(
    Number.isFinite(x) && Number.isFinite(y) && Math.abs(x - y) < 1e-12,
    "inconsistent metric",
  );
function unique(rows, ...keys) {
  const values = rows.map((r) =>
    keys.map((k) => {
      assert(r[k] != null && r[k] !== "", k);
      return r[k];
    }),
  );
  assert.equal(
    new Set(values.map((v) => JSON.stringify(v))).size,
    rows.length,
    "duplicate " + keys,
  );
}
const count = (rows, k) => new Set(rows.map((r) => r[k])).size;
export function adapt(d, audit) {
  const meta = d.project_overview.overview[0],
    ds = d.dataset_overview.dataset[0];
  const { results, pairs } = d.v1_benchmark;
  const { modules, controlled } = d.modular_pipeline_architecture;
  const { registry } = d.experiment_provenance;
  unique(registry, "id");
  assert(
    registry.every((r) => r.phase && r.file && r.protocol && r.file_sha256),
  );
  unique(modules, "position");
  unique(results, "target", "method", "condition", "seed");
  unique(pairs, "target", "method", "seed");
  assert.equal(results.length, meta.benchmark);
  assert.equal(pairs.length, meta.pairs);
  assert.equal(modules.length, meta.modules);
  assert(ds.synthetic && ds.rows === ds.eligible + ds.excluded_test_union);
  for (const r of results) {
    assert(
      ["macro_f1", "roc_auc"].includes(r.primary_metric) &&
        r.protocol_version &&
        r.source_file,
    );
    close(r.score, r[r.primary_metric]);
  }
  for (const p of pairs) {
    const group = results.filter(
      (r) =>
        r.target === p.target && r.method === p.method && r.seed === p.seed,
    );
    assert.equal(group.length, 2);
    for (const r of group) close(r.score, p[r.condition]);
    close(p.Full - p.Raw, p.delta);
  }
  const scores = d.six_attribute_evaluation.scores;
  unique(scores, "target", "method", "condition");
  for (const row of scores) {
    const part = results.filter(
      (r) =>
        r.target === row.target &&
        r.method === row.method &&
        r.condition === row.condition,
    );
    assert.equal(part.length, row.n_seeds);
    assert(part.every((r) => r.primary_metric === row.primary_metric));
    close(row.mean, part.reduce((s, r) => s + r.score, 0) / part.length);
  }
  const geo = scores.filter(
    (r) => r.target === "Geographic" && r.primary_metric === "roc_auc",
  );
  const benchmark = geo
    .filter((r) => r.condition === "Raw")
    .map((r) => {
      const f = geo.find(
        (t) => t.method === r.method && t.condition === "Full",
      );
      assert(f && Number.isFinite(f.std) && Number.isFinite(r.std));
      return {
        method: r.method,
        raw: r.mean,
        full: f.mean,
        rawSD: r.std,
        fullSD: f.std,
      };
    })
    .sort((a, b) => b.raw - a.raw);
  assert.equal(benchmark.length, count(results, "method"));
  const { outer, ci, comparability } = d.v1_vs_v2;
  unique(outer, "repeat", "fold", "task", "model");
  assert(
    comparability.some(
      (r) => r.task === "balance" && r.comparison === "Not directly comparable",
    ),
  );
  const intervals = ci
    .filter((r) => r.metric === "auc")
    .map(({ model, task, V1, V2, delta, delta_lo, delta_hi }) => {
      const folds = outer.filter((r) => r.model === model && r.task === task);
      assert.equal(folds.length, d.experiment_provenance.splits.length);
      for (const r of folds) close(r.V2 - r.V1, r.delta);
      close(V2 - V1, delta);
      close(folds.reduce((s, r) => s + r.delta, 0) / folds.length, delta);
      assert(delta_lo <= delta_hi);
      return { model, task, V1, V2, delta, lo: delta_lo, hi: delta_hi };
    });
  assert.equal(intervals.length, 4);
  const trials = outer
    .filter((r) => r.task === "geography")
    .map(({ repeat, fold, model, geography, churn }) => {
      const utility = outer.find(
        (r) =>
          r.task === "churn" &&
          r.repeat === repeat &&
          r.fold === fold &&
          r.model === model,
      );
      close(utility.delta, churn);
      return { repeat, fold, model, geography, churn };
    });
  const retained = d.direct_balance_exposure.statistics.find(
    (r) => r.metric === "retained",
  ).mean;
  const balance = d.residual_privacy_assessment.primary.find(
    (r) =>
      r.task === "balance" &&
      r.method === "HGB" &&
      r.metric === "roc_auc" &&
      r.reference === "none",
  ).mean;
  assert([retained, balance].every(Number.isFinite));
  return {
    version: audit.version,
    status: audit.status,
    title: meta.title,
    matched: meta.matched,
    cells: meta.reference_cells,
    rows: ds.rows,
    fields: ds.fields,
    eligible: ds.eligible,
    outer: ds.outer,
    modules: modules.length,
    combinations: results.length,
    pairs: pairs.length,
    targets: count(results, "target"),
    families: count(results, "family"),
    methods: benchmark.length,
    seeds: geo[0].n_seeds,
    benchmark,
    intervals,
    trials,
    retained,
    balance,
    controlled: controlled.filter((r) => r.controlled_18).length,
    released: controlled.length,
    flags: d.scientific_limitations.flagged_intervals.length,
  };
}
