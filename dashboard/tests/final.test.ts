import { test, expect } from "vitest";
import catalog from "../src/lib/data/catalog.json";
import audit from "../src/lib/data/methodology.json";
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
test("all records resolve to packaged evidence", () => {
  const cache = new Map();
  for (const r of catalog) {
    if (!cache.has(r.file)) {
      const bytes = readFileSync("evidence/dashboard/" + r.file + ".json");
      cache.set(r.file, {
        hash: createHash("sha256").update(bytes).digest("hex"),
        d: JSON.parse(bytes.toString()),
      });
    }
    const { d, hash } = cache.get(r.file);
    expect(hash).toBe(r.hash);
    const key = /^(\w+)\[(\d+)\]\.(\w+)$/.exec(r.key);
    if (key) {
      const row = d[key[1]][+key[2]];
      expect(String(row[key[3]])).toBe(r.value);
      if (r.ci) {
        const k = key[3];
        const limits =
          k === "mean"
            ? [row.lo, row.hi]
            : k === "delta_1000"
              ? [row.lo, row.hi]
              : r.phase === "B4"
                ? [row.lower, row.upper]
                : [row[k + "_lo"], row[k + "_hi"]];
        expect(limits.join("|")).toBe(r.ci);
      }
    } else
      expect(
        new Set(d.results.map((x: Record<string, string>) => x[r.id])).size,
      ).toBe(+r.value);
  }
  expect(new Set(catalog.map((r) => r.id)).size).toBe(807);
});
test("registry counts official fits once", () => {
  expect(audit.models.map((x) => x.recovered)).toEqual([0, 0, 0, 7, 3, 0]);
  expect(audit.models.reduce((s, x) => s + x.count, 0)).toBe(360);
  expect(audit.models.at(-1)?.limits).toEqual([5000]);
});
test("preserve seven secondary warnings", () => {
  expect(audit.flags.filter((x) => x.metric === "ece")).toHaveLength(6);
  expect(audit.flags.filter((x) => x.metric === "spearman")).toHaveLength(1);
  expect(audit.flags.every((x) => x.mean < x.lo || x.mean > x.hi)).toBe(true);
});
test("partition accounting", () => {
  const x = audit.dataset;
  expect(x.train + x.inner + x.outer).toBe(x.eligible);
  expect(x.excluded_test_union + x.eligible).toBe(x.rows);
  expect(x.outer * 5).toBe(x.eligible);
});
