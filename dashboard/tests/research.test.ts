import { test, expect } from "vitest";
import { readdirSync, readFileSync } from "node:fs";
import { adapt } from "../scripts/research.mjs";
import data from "../src/lib/data/overview.json";
import { number, pct, sample, ci, signed } from "../src/lib/formatting";
import Ajv from "ajv/dist/2020.js";
const load = (path: string) =>
  JSON.parse(readFileSync("evidence/" + path, "utf8"));
const feeds = Object.fromEntries(
  readdirSync("evidence/dashboard")
    .filter((s) => !s.includes("schema"))
    .map((f) => [f.split(".")[0], load("dashboard/" + f)]),
);
const audit = load("audit/audit.json");
test("C6 → DTO and KPI", () => {
  expect(adapt(feeds, audit)).toEqual(
    expect.objectContaining({
      version: data.version,
      benchmark: data.benchmark,
    }),
  );
  expect(data).toMatchObject({
    version: "C6.1.0",
    status: "PASS_WITH_LIMITATIONS",
    rows: 80000,
    fields: 26,
    targets: 6,
    families: 6,
    methods: 10,
    modules: 8,
    combinations: 360,
    pairs: 180,
  });
});
test("fail closed on missing values, duplicate and changed score", () => {
  const bad = structuredClone(feeds);
  bad.v1_benchmark.results[1] = bad.v1_benchmark.results[0];
  expect(() => adapt(bad, audit)).toThrow(/duplicate/);
  const nan = structuredClone(feeds);
  nan.v1_benchmark.results[0].score = Infinity;
  expect(() => adapt(nan, audit)).toThrow();
  const check = new Ajv().compile(
    load("dashboard/dataset_overview.schema.json"),
  );
  expect(check(feeds.dataset_overview)).toBe(true);
  expect(check({ ...feeds.dataset_overview, dataset: [] })).toBe(false);
});
test("B4 geographic series and sample SD", () => {
  for (const b of data.benchmark) {
    for (const condition of ["Raw", "Full"]) {
      const a: number[] = feeds.v1_benchmark.results
        .filter(
          (r: Record<string, string>) =>
            r.target === "Geographic" &&
            r.method === b.method &&
            r.condition === condition,
        )
        .map((r: { score: number }) => r.score);
      const avg = a.reduce((x, y) => x + y) / a.length;
      expect(
        Math.sqrt(a.reduce((s, x) => s + (x - avg) ** 2, 0) / (a.length - 1)),
      ).toBeCloseTo(condition === "Raw" ? b.rawSD : b.fullSD, 12);
    }
  }
});
test("C5.2 paired folds stay in plotted ranges", () => {
  expect(data.trials).toHaveLength(30);
  for (const t of data.trials) {
    expect(t.geography).toBeGreaterThan(-0.06);
    expect(t.geography).toBeLessThan(-0.03);
    expect(t.churn).toBeGreaterThan(-0.002);
    expect(t.churn).toBeLessThan(0.003);
  }
  for (const b of data.benchmark)
    for (const v of [b.raw, b.full]) {
      expect(v).toBeGreaterThan(0.49);
      expect(v).toBeLessThan(0.6);
    }
});
test("C5.3 separate exposure and attack", () => {
  expect(data.controlled).toBe(18);
  expect(data.released).toBe(20);
  expect(number(data.balance, 6)).toBe("0,934991");
  expect(pct(data.retained)).toBe("99,7456%");
});
test("Vietnamese format", () => {
  expect(number(80000)).toBe("80.000");
  expect(signed(0.001, 3)).toBe("+0,001");
  expect(sample(0.5, 0.01)).toBe("0,500000 ± 0,010000");
  expect(ci(-0.01, 0.02)).toBe("[-0,010000; 0,020000]");
  expect(() => number(NaN)).toThrow();
});
