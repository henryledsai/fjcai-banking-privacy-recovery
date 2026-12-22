import b from "../../lib/data/benchmark.json";
import { number } from "../../lib/formatting";
export type Row = (typeof b.rows)[number];
export const rows = b.rows;
export const uniq = <T>(xs: T[]) => Array.from(new Set(xs));
export const targets = uniq(rows.map((r) => r.target));
export const seeds = uniq(rows.map((r) => String(r.seed))).sort();
export const metric = (target: string) =>
  rows.find((r) => r.target === target)!.primary_metric;
export const label = (m: string) => (m === "roc_auc" ? "ROC-AUC" : "Macro F1");
export const all = "Tất cả";
export const defaults = {
  target: targets[0],
  family: all,
  method: all,
  pooling: all,
  condition: all,
  seed: all,
  view: "So sánh",
  sort: "Raw",
};
export type Filter = typeof defaults;
export const views = [
  "So sánh",
  "Bootstrap CI",
  "Độ ổn định",
  "Heatmap",
  "Bảng kết quả",
];
export const sorts = ["Raw", "Full", "Delta"];
export function select(f: Filter, source = rows) {
  return source.filter(
    (r) =>
      r.target === f.target &&
      (f.family === all || r.family === f.family) &&
      (f.method === all || r.method === f.method) &&
      (f.pooling === all || r.pooling === f.pooling) &&
      (f.condition === all || r.condition === f.condition) &&
      (f.seed === all || String(r.seed) === f.seed),
  );
}
export function parse(params: URLSearchParams) {
  const f = { ...defaults };
  for (const k of Object.keys(f) as (keyof Filter)[]) {
    const x = params.get(k);
    if (!x) continue;
    if (
      k === "view"
        ? views.includes(x)
        : k === "sort"
          ? sorts.includes(x)
          : select({ ...f, [k]: x }).length > 0
    )
      f[k] = x;
  }
  if (f.condition !== all) f.sort = f.condition;
  return f;
}
export function stats(x: number[]) {
  if (!x.length) return { avg: null, sd: null };
  const avg = x.reduce((s, n) => s + n, 0) / x.length;
  return {
    avg,
    sd:
      x.length > 1
        ? Math.sqrt(x.reduce((s, n) => s + (n - avg) ** 2, 0) / (x.length - 1))
        : null,
  };
}
export function summarize(source: Row[], sort: string) {
  return uniq(source.map((r) => r.method))
    .map((method) => {
      const get = (c: string) =>
        stats(
          source
            .filter((r) => r.method === method && r.condition === c)
            .map((r) => r.score),
        );
      const a = get("Raw"),
        b = get("Full");
      return {
        method,
        raw: a.avg,
        full: b.avg,
        rawSD: a.sd,
        fullSD: b.sd,
        delta: a.avg !== null && b.avg !== null ? b.avg - a.avg : null,
      };
    })
    .sort((a, b) => {
      const k = sort === "Full" ? "full" : sort === "Delta" ? "delta" : "raw";
      return (b[k] ?? 0) - (a[k] ?? 0);
    });
}
export const intervals = (source: Row[]) =>
  b.pairs.filter(
    (p) =>
      source.filter(
        (r) =>
          r.target === p.target && r.seed === p.seed && r.method === p.method,
      ).length === 2,
  );
export const heatTargets = (t: string) =>
  targets.filter((x) => metric(x) === metric(t));
export const display = (v: number | null) =>
  v === null ? "N/A" : number(v, 6);
export const columns: (keyof Row)[] = [
  "target",
  "family",
  "method",
  "pooling",
  "condition",
  "seed",
  "roc_auc",
  "macro_f1",
  "precision",
  "recall",
  "balanced_accuracy",
  "ap",
  "brier",
  "log_loss",
  "audit_status",
  "protocol_version",
  "max_iter",
  "recovered",
  "method_type",
];
export const cell = (r: Row, k: keyof Row) =>
  typeof r[k] === "number" && k !== "seed" && k !== "max_iter"
    ? display(r[k] as number)
    : String(r[k] ?? "N/A");
export function ordered(
  source: Row[],
  query: string,
  key: keyof Row,
  asc: boolean,
) {
  return source
    .filter((r) =>
      columns.some((k) =>
        cell(r, k).toLowerCase().includes(query.trim().toLowerCase()),
      ),
    )
    .sort((a, b) => {
      const x = a[key],
        y = b[key];
      if (x === y) return 0;
      if (x === null) return 1;
      if (y === null) return -1;
      return (x < y ? -1 : 1) * (asc ? 1 : -1);
    });
}
export const paginate = (source: Row[], page: number, size = 10) =>
  source.slice(page * size, (page + 1) * size);
export const csv = (source: Row[]) =>
  [
    columns.join(","),
    ...source.map((r) =>
      columns
        .map((k) => '"' + String(r[k] ?? "N/A").replaceAll('"', '""') + '"')
        .join(","),
    ),
  ].join("\r\n");
