import { expect, test } from "vitest";
import {
  evidence,
  view,
  matrix,
  seeds,
  all,
  link,
  overview,
} from "../src/features/inference/model";
import { parse } from "../src/features/benchmark/model";
test("six definitions and allowlists", () => {
  expect(evidence.map((t) => [t.task, t.k, t.fields.length])).toEqual([
    ["geography", 2, 26],
    ["gender", 2, 14],
    ["age", 2, 14],
    ["married", 4, 13],
    ["occupation", 10, 13],
    ["balance", 2, 12],
  ]);
  for (const a of evidence) {
    expect(a.fields).not.toContain(a.blocked);
    expect(matrix(a).filter((r) => r.seen).length).toBe(a.fields.length);
    expect(matrix(a).filter((r) => r.status === "Nguồn nhãn")).toHaveLength(1);
    expect(a.fields.includes("full_name")).toBe(a.task === "geography");
    expect(a.metric).toBe(a.k === 2 ? "roc_auc" : "macro_f1");
    expect(a.thresholds.reduce((s, r) => s + r.reference, 0) / 3).toBeCloseTo(
      a.reference,
      12,
    );
  }
});
test("per-target evidence and links for all seeds", () => {
  for (const a of evidence)
    for (const s of [all, ...seeds]) {
      const v = view(a.target, s);
      expect(v.data).toHaveLength(s === all ? 60 : 20);
      expect(v.pairs).toHaveLength(s === all ? 30 : 10);
      expect(v.points).toHaveLength(10);
      expect(v.full.full).toEqual(Math.max(...v.points.map((r) => r.full!)));
      expect(v.raw.raw).toEqual(Math.max(...v.points.map((r) => r.raw!)));
      expect(
        v.pairs.every(
          (r) =>
            r.bootstrap_repetitions ===
            (["geography", "gender", "age"].includes(a.task) ? 200 : 2000),
        ),
      ).toBe(true);
      expect(parse(new URLSearchParams(link(v).split("?")[1]))).toMatchObject({
        seed: s,
        target: a.target,
      });
      expect(v.points.every((r) => (r.rawSD === null) === (s !== all))).toBe(
        true,
      );
    }
  expect(view("bad", "99").a.task).toBe("geography");
});
test("controlled balance and exposure are distinct", () => {
  const a = evidence[5];
  expect(
    matrix(a)
      .filter((r) => r.status === "Phụ thuộc nhãn")
      .map((r) => r.field),
  ).toEqual(["balance_income_ratio"]);
  expect(a.fields).toContain("monthly_ir");
  expect(a.thresholds.map((t) => t.median)).toEqual([
    30984223, 30902758, 30760456.5,
  ]);
  expect(overview.retained * 100).toBeCloseTo(99.7456, 4);
  expect(a.residual.find((r) => r.method === "HGB")?.mean).toBeCloseTo(
    0.934991,
    6,
  );
});
test("C5.2 geography reuse and C5.3 per-class evidence", () => {
  for (const x of overview.intervals.filter((x) => x.task === "geography"))
    expect(
      evidence[0].residual.find((r) => r.method === x.model)?.mean,
    ).toBeCloseTo(x.V2, 12);
  for (const a of evidence) {
    expect(a.perClass).toHaveLength(a.k * 2);
    expect(a.residual.every((r) => r.count === 15 && r.valid === 2000)).toBe(
      true,
    );
  }
});
