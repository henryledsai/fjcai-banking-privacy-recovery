export const colors = {
  Raw: "#5282de",
  Full: "#0ba99a",
  V2: "#995bdc",
  LR: "#397ae0",
  HGB: "#039e91",
  PhoBERT: "#ba61ae",
  ViDeBERTa: "#be7311",
  "XLM-R": "#0d96c0",
  "mDeBERTa-v3": "#7959c0",
};
export function chartTheme(dark: boolean, big = false) {
  const ink = dark ? "#c7d8ed" : "#485d77",
    line = dark ? "#344962" : "#dee6ee";
  return {
    textStyle: {
      fontFamily: "Inter Variable, sans-serif",
      color: ink,
      fontSize: big ? 15 : 13,
    },
    animation: false,
    tooltip: {
      confine: true,
      backgroundColor: "#10243d",
      borderWidth: 0,
      textStyle: { color: "#fff", fontSize: big ? 15 : 13 },
    },
    categoryAxis: {
      axisTick: { show: false },
      axisLine: { show: false },
      axisLabel: { color: ink, fontSize: big ? 14 : 12 },
    },
    valueAxis: {
      splitLine: { lineStyle: { type: "dashed", color: line } },
      axisLabel: { color: ink, fontSize: big ? 14 : 12 },
    },
  };
}
