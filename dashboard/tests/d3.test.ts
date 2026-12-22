import { expect, test } from "vitest";
import b from "../src/lib/data/benchmark.json";
import p from "../src/lib/data/pipeline.json";
import { toggleHidden } from "../src/lib/series";
import {
  rows,
  select,
  parse,
  defaults,
  intervals,
  targets,
  seeds,
  stats,
  summarize,
  heatTargets,
  metric,
  ordered,
  paginate,
  csv,
  display,
  all,
} from "../src/features/benchmark/model";
test("eight C6 responsibilities and release rules", () => {
  expect(p.modules.map((m) => m.position)).toEqual([1, 2, 3, 4, 5, 6, 7, 8]);
  expect(p.modules.map((m) => m.module)).toEqual([
    "Kiểm tra dữ liệu và SHA-256",
    "Chính sách PII theo trường",
    "Token hóa nhất quán 128 bit",
    "Băm định danh theo cột và loại khóa",
    "Nhiễu nhân Gaussian",
    "Tạo đặc trưng",
    "Đánh giá mô hình",
    "Tổng hợp và báo cáo",
  ]);
  expect(p.counts).toEqual([26, 20, 18, 17]);
  expect(
    p.fields
      .filter((r) => r.V2 !== "absent" && r.control === "absent")
      .map((r) => r.field),
  ).toEqual(["balance", "balance_income_ratio"]);
  expect(p.fields.filter((r) => r.unknown)).toHaveLength(6);
  expect(p.fields.some((r) => r.V2 === "token")).toBe(false);
});
test("B4 unique keys, conditions, groups", () => {
  expect(rows).toHaveLength(360);
  expect(
    new Set(
      rows.map((r) => [r.target, r.method, r.seed, r.condition].join("|")),
    ).size,
  ).toEqual(360);
  expect(
    new Set(rows.map((r) => [r.target, r.method, r.condition].join("|"))).size,
  ).toEqual(120);
  expect(intervals(rows)).toHaveLength(180);
  expect(b.groups).toBe(120);
});
test("forest intervals per seed", () => {
  expect(b.pairs.filter((p) => p.upper < 0)).toHaveLength(69);
  expect(b.pairs.filter((p) => p.upper >= 0 && p.lower <= 0)).toHaveLength(111);
  expect(b.pairs.filter((p) => p.lower > 0)).toHaveLength(0);
  expect(new Set(b.pairs.map((p) => p.bootstrap_repetitions))).toEqual(
    new Set([200, 2000]),
  );
  for (const p of b.pairs) {
    const match = rows.filter(
      (r) =>
        r.target === p.target && r.method === p.method && r.seed === p.seed,
    );
    expect(summarize(match, "Delta")[0].delta).toBeCloseTo(p.delta, 12);
    expect(p.lower).toBeLessThanOrEqual(p.upper);
    expect(p.ci_class).toBe(p.upper < 0 ? "negative" : "includes_zero");
  }
});
test("all targets and single seeds, no SD for one value", () => {
  expect(targets).toHaveLength(6);
  expect(seeds).toEqual(["42", "43", "44"]);
  for (const target of targets) {
    const data = select({ ...defaults, target });
    expect(data.length).toBe(60);
    for (const seed of seeds) {
      const single = select({ ...defaults, target, seed });
      expect(single).toHaveLength(20);
      expect(intervals(single)).toHaveLength(10);
      expect(
        summarize(single, "Raw").every(
          (p) => p.rawSD === null && p.fullSD === null,
        ),
      ).toBe(true);
    }
    const heat = heatTargets(target);
    expect(heat).toHaveLength(metric(target) === "roc_auc" ? 4 : 2);
    expect(heat.every((t) => metric(t) === metric(target))).toBe(true);
  }
  expect(stats([1, 2, 3])).toEqual({ avg: 2, sd: 1 });
});
test("URL constraints, filter, sort and CSV", () => {
  const f = parse(
    new URLSearchParams("family=Logistic+Regression&pooling=First&seed=42"),
  );
  expect(f.pooling).toBe(all);
  expect(select(f)).toHaveLength(2);
  expect(select({ ...defaults, pooling: "First" })).toHaveLength(24);
  const data = select(defaults),
    sorted = ordered(data, "", "score", false);
  expect(sorted[0].score).toBe(Math.max(...data.map((r) => r.score)));
  const ranked = summarize(data, "Delta");
  expect(ranked[0].delta).toBe(Math.max(...ranked.map((p) => p.delta!)));
  expect(paginate(sorted, 1)).toEqual(sorted.slice(10, 20));
  expect(display(null)).toBe("N/A");
  const text = csv(ordered(data, "PhoBERT", "seed", true));
  expect(text.split("\n")).toHaveLength(13);
  expect(text).toContain("N/A");
  expect(text).not.toMatch(/runs\/|file_sha256|source_file|:\\/);
});
test("last visible legend cannot be hidden", () => {
  const s = toggleHidden([], "Raw");
  expect(s).toEqual(["Raw"]);
  expect(toggleHidden(s, "Full")).toEqual(["Raw"]);
  expect(toggleHidden(s, "Raw")).toEqual([]);
});
