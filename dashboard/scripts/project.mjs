import assert from "node:assert/strict";
export function project(d) {
  const { release, controlled, modules } = d.modular_pipeline_architecture;
  const fields = release.map(({ field, parents, Full, V2, provenance }) => ({
    field,
    parents,
    Full,
    V2,
    unknown: provenance === "unknown provenance",
    control: controlled.find((c) => c.field === field)?.controlled_18
      ? V2
      : "absent",
  }));
  const counts = ["Full", "V2", "control"].map(
    (k) => fields.filter((f) => f[k] !== "absent").length,
  );
  counts.push(fields.filter((f) => f.V2 !== "absent" && !f.parents).length);
  assert.deepEqual(counts, [26, 20, 18, 17]);
  assert.deepEqual(
    modules.map((r) => r.position),
    [1, 2, 3, 4, 5, 6, 7, 8],
  );
  const { results, pairs } = d.v1_benchmark;
  const select = (rows, keys) =>
    rows.map((row) =>
      Object.fromEntries(
        keys.split(" ").map((k) => {
          assert(k in row);
          return [k, row[k]];
        }),
      ),
    );
  const scores = d.six_attribute_evaluation.scores;
  assert.equal(scores.length, 120);
  const frozen = scores.filter((s) => s.method_type === "Frozen");
  assert.deepEqual(d.transformer_comparison.scores, frozen);
  const overview = d.project_overview.overview[0];
  assert.equal(overview.independent_confirmation, false);
  const schema = results.find(
    (r) => r.target === "Geographic" && r.condition === "Full",
  ).feature_schema;
  assert.equal(Number(schema.split("_").at(-1)), counts[0]);
  for (const p of pairs) {
    assert([200, 2000].includes(p.bootstrap_repetitions) && p.lower <= p.upper);
    assert.equal(
      p.ci_class,
      p.upper < 0 ? "negative" : p.lower > 0 ? "positive" : "includes_zero",
    );
  }
  return {
    pipeline: { fields, modules, counts },
    benchmark: {
      rows: select(
        results,
        "target method seed family pooling condition primary_metric score roc_auc macro_f1 precision recall accuracy balanced_accuracy ap brier log_loss audit_status protocol_version max_iter recovered method_type",
      ),
      pairs: select(
        pairs,
        "target method seed delta lower upper ci_class bootstrap_repetitions bootstrap_method",
      ),
      groups: scores.length,
      ablation: overview.ablation,
    },
  };
}
