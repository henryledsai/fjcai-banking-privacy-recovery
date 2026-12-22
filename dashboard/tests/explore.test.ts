import { test, expect } from "vitest";
import t from "../src/lib/data/trade.json";
import r from "../src/lib/data/risk.json";
test("C5.2 pairs retain model and fold identities", () => {
  expect(new Set(t.points.map((x) => [x.repeat, x.fold].join())).size).toBe(15);
  for (const x of t.points) {
    expect(x.V2 - x.V1).toBeCloseTo(x.geography, 12);
    expect(x.churnV2 - x.churnV1).toBeCloseTo(x.churn, 12);
  }
  expect(t.points.filter((x) => x.geography < 0 && x.churn > 0)).toHaveLength(
    18,
  );
  expect(t.auc.map((x) => x.delta.toFixed(6))).toEqual([
    "-0.046247",
    "-0.049189",
    "0.000235",
    "0.000492",
  ]);
});
test("aliases and six diagnostic groups", () => {
  expect(t.mapping.filter((x) => x.alias === "False")).toHaveLength(5);
  expect(new Set(t.groups.map((x) => x.group)).size).toBe(6);
  expect(t.validation.filter((x) => x.config === "V2")).toHaveLength(2);
});
test("all 20 cost scenarios use fold means", () => {
  expect(
    new Set(t.cost.map((x) => [x.model, x.policy, x.ratio].join())).size,
  ).toBe(20);
  for (const x of t.cost) {
    for (const m of t.decisions.filter(
      (y) => x.policy === y.policy && x.model === y.model,
    ))
      expect(((+m.fp + x.ratio * +m.fn) * 1000) / 8202).toBeCloseTo(
        m.pipeline === "V1" ? x.V1_1000 : x.V2_1000,
        10,
      );
  }
});
test("distance denominators and group transitions", () => {
  expect(r.distance.reduce((n, x) => n + x.n, 0)).toBe(123030);
  expect(r.distance.reduce((n, x) => n + x.up + x.down, 0)).toBe(313);
  for (const x of r.folds)
    expect(x.retained + x.low_high + x.high_low).toBeCloseTo(1, 12);
});
test("six tasks, direct and controlled evidence remain separate", () => {
  expect(new Set(r.primary.map((x) => x.task)).size).toBe(6);
  expect(
    r.primary
      .filter((x) => x.task === "balance" && ["LR", "HGB"].includes(x.method))
      .map((x) => x.mean.toFixed(6)),
  ).toEqual(["0.930672", "0.934991"]);
  expect(
    r.proxy.filter((x) => !x.matched).every((x) => x.matched_accuracy === null),
  ).toBe(true);
  expect(
    r.tokens.filter((x) => x.encoding === "token").map((x) => +x.covered),
  ).toEqual([16000, 16000, 15990]);
});
