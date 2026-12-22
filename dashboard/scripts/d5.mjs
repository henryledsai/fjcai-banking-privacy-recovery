import assert from "node:assert/strict";
export function explore(d, csv) {
  const { outer, ci, validation } = d.v1_vs_v2;
  const { components, diagnostic, test } = d.privacy_utility_analysis;
  const { cost } = d.operational_cost;
  const { primary, proxy } = d.residual_privacy_assessment;
  const { statistics, folds, distance } = d.direct_balance_exposure;
  const mapping = csv("c1_2_representation_mapping");
  const groups = csv("c3_feature_groups");
  const tokens = csv("c3_token_linkability_summary").filter(
    (x) => x.field === "full_name",
  );
  const decisions = csv("c52_mean_metrics").filter(
    (x) => x.task === "churn" && ["A", "B"].includes(x.policy),
  );
  const auc = ci.filter((x) => x.metric === "auc");
  const points = outer
    .filter((x) => x.task === "geography")
    .map((x) => {
      const y = outer.find(
        (y) =>
          y.task === "churn" &&
          y.model === x.model &&
          x.repeat === y.repeat &&
          x.fold === y.fold,
      );
      assert(y && x.delta === x.geography && y.delta === x.churn);
      return { ...x, churnV1: y.V1, churnV2: y.V2 };
    });
  for (const [rows, n] of [
    [outer, 60],
    [auc, 4],
    [mapping, 9],
    [groups, 17],
    [tokens, 9],
    [decisions, 8],
    [components, 32],
    [diagnostic, 42],
    [validation, 8],
    [cost, 20],
    [primary, 30],
    [folds, 15],
    [distance, 90],
    [points, 30],
  ])
    assert.equal(rows.length, n);
  assert.equal(new Set(mapping.map((x) => x.fit_condition)).size, 5);
  assert.equal(
    new Set(points.map((x) => [x.model, x.repeat, x.fold].join())).size,
    30,
  );
  return {
    trade: {
      points,
      auc,
      cost,
      decisions,
      mapping,
      groups,
      test,
      components: components.map(
        ({ task, model, left, right, delta_roc_auc_mean }) => ({
          task,
          model,
          left,
          right,
          delta_roc_auc_mean,
        }),
      ),
      diagnostic: diagnostic.map(
        ({ task, model, config, roc_auc_mean, delta_roc_auc_mean }) => ({
          task,
          model,
          config,
          roc_auc_mean,
          delta_roc_auc_mean,
        }),
      ),
      validation,
    },
    risk: {
      primary,
      proxy: proxy.filter((x) =>
        [
          "monthly_ir",
          "monthly_ir_decile",
          "customer_segment",
          "cluster_group",
          "engagement_score",
          "risk_segment",
          "loyalty_level",
          "digital_behavior",
        ].includes(x.fields),
      ),
      tokens,
      statistics,
      folds,
      distance,
    },
  };
}
