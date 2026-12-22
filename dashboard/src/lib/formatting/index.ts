export function number(n: number, d = 0) {
  if (!Number.isFinite(n)) throw Error("Giá trị không hữu hạn");
  return n.toLocaleString("vi-VN", {
    minimumFractionDigits: d,
    maximumFractionDigits: d,
  });
}
export const pct = (v: number, d = 4) => number(v * 100, d) + "%";
export const ci = (a: number, b: number) =>
  "[" + number(a, 6) + "; " + number(b, 6) + "]";
export const sample = (mean: number, sd: number) =>
  number(mean, 6) + " ± " + number(sd, 6);
export const signed = (v: number, d = 6) => (v > 0 ? "+" : "") + number(v, d);
