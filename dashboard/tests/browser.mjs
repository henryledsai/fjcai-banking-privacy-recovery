import { chromium } from "playwright";
import { serve } from "../scripts/serve.mjs";
import { once } from "node:events";
import assert from "node:assert/strict";
import fs from "node:fs";
const server = serve(0);
await once(server, "listening");
const origin = "http://127.0.0.1:" + server.address().port;
const dir = "output/d6/regression/";
fs.mkdirSync(dir, { recursive: true });
const issues = [];
let browser;
try {
  browser = await chromium.launch({
    channel: process.env.BROWSER_CHANNEL || "chrome",
  });
  const page = await browser.newPage({
    viewport: { width: 1920, height: 1080 },
  });
  page.setDefaultTimeout(7000);
  page.on("pageerror", (e) => {
    issues.push(e.message);
    console.log(e.message);
  });
  page.on("response", (r) => {
    if (r.status() >= 400) issues.push(r.status() + r.url());
  });
  await page.route("**/*", (route) => {
    const url = route.request().url();
    if (url.startsWith(origin + "/")) return route.continue();
    issues.push(url);
    return route.abort();
  });
  await page.goto(origin);
  await page.locator(".plot svg").last().waitFor();
  const button = (name) => page.getByRole("button", { name, exact: true });
  async function shot(name, width = 1536, height = 864, fullPage = false) {
    await page.setViewportSize({ width, height });
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(330);
    const result = await page.evaluate(() => ({
      width: document.documentElement.scrollWidth,
      overflow: [...document.querySelectorAll(".plot svg text")]
        .filter((t) => {
          const b = t.closest(".plot").getBoundingClientRect(),
            r = t.getBoundingClientRect();
          return (
            r.left < b.left - 2 ||
            r.right > b.right + 2 ||
            r.top < b.top - 2 ||
            r.bottom > b.bottom + 2
          );
        })
        .map((t) => t.textContent),
      resized: [...document.querySelectorAll(".plot svg")].every(
        (s) => Math.abs(s.clientWidth - s.closest(".plot").clientWidth) < 2,
      ),
    }));
    console.log(name, result);
    if (result.overflow.length || !result.resized || result.width > width)
      issues.push(name);
    await page.screenshot({ path: dir + name + ".png", fullPage });
  }
  const field = (s) =>
    ["Thuộc tính", "Seed", "Họ mô hình", "Pooling"].includes(s)
      ? page.getByRole("combobox", { name: s, exact: true })
      : page.getByLabel(s, { exact: true });
  const click = async (s) => {
    await button(s).click();
    await page.waitForTimeout(140);
  };
  const top = () => page.evaluate(() => window.scrollTo(0, 0));
  await shot("overview", 1920, 1080);
  await shot("laptop", 1366, 768);
  await click("Raw");
  assert(await button("Full V1").isDisabled());
  await click("Raw");
  await click("HGB");
  assert(await button("LR").isDisabled());
  await click("HGB");
  await click("Trục 0–1");
  await click("Thu phóng");
  await page
    .locator(".plot")
    .first()
    .hover({ position: { x: 180, y: 22 } });
  await page
    .getByText(/HistGradientBoosting/)
    .filter({ visible: true })
    .first()
    .waitFor();
  await page.mouse.move(0, 0);
  await page.locator(".auditPop summary").click();
  await page.getByText(/PASS_WITH_LIMITATIONS/).waitFor();
  await page.locator(".auditPop summary").click();
  await click("Trình chiếu");
  for (const [w, h] of [
    [1366, 768],
    [1536, 864],
    [1920, 1080],
  ])
    await shot("present" + w, w, h);
  await page.keyboard.press("Escape");
  await shot("mobile", 390, 844, true);
  await page.setViewportSize({ width: 1536, height: 864 });
  await page.locator("nav a").nth(1).click();
  await page.locator(".step").first().waitFor();
  assert.equal(await page.locator(".step").count(), 8);
  await shot("pipeline-compare", 1536, 1000);
  for (const [name, id] of [
    ["V1 Full", "v1"],
    ["V2 Candidate A", "v2"],
  ]) {
    await click(name);
    await shot("pipeline-" + id, 1536, 1000);
    assert.equal(await page.locator(".states span.tag").count(), 8);
  }
  await click("So sánh V1 / V2");
  for (let i = 0; i < 8; i++) {
    await page.locator(".step").nth(i).click();
    assert.match(
      await page.locator(".detail .phase").innerText(),
      new RegExp("^" + (i + 1)),
    );
  }
  await page.locator(".step").nth(4).click();
  await page.locator(".katex").first().waitFor();
  await top();
  await shot("module", 1536, 1000);
  await page.locator(".step").nth(5).click();
  await shot("pipeline-mobile", 390, 844, true);
  await page.setViewportSize({ width: 1536, height: 864 });
  await page.locator("#matrix").scrollIntoViewIfNeeded();
  await shot("matrix");
  await field("Bộ lọc trường").selectOption("Nguồn của A");
  assert.equal(await page.locator("tbody tr").count(), 17);
  await field("Tên trường").fill("balance");
  assert.equal(await page.locator("tbody tr").count(), 1);
  await page.locator("nav a").nth(2).click();
  await page.locator(".viz .plot svg").waitFor();
  await top();
  await shot("benchmark", 1536, 864, true);
  await shot("benchmark-laptop", 1366, 768);
  await page.locator(".chooser summary").click();
  await page.locator(".chooser input").first().uncheck();
  assert.equal(await page.locator(".chooser input:checked").count(), 9);
  await click("Hiện tất cả");
  await page.locator(".chooser summary").click();
  await field("Sắp xếp").selectOption("Delta");
  await field("Điều kiện").selectOption("Raw");
  await page.waitForTimeout(200);
  assert(await field("Sắp xếp").isDisabled());
  await click("Đặt lại");
  for (const t of [
    "Geographic",
    "Gender",
    "Age Group",
    "Balance Group",
    "Occupation",
    "Encoded Marital Status",
  ]) {
    await field("Thuộc tính").selectOption(t);
    for (const seed of ["42", "43", "44"]) {
      await field("Seed").selectOption(seed);
      await page.waitForFunction(
        (s) => new URLSearchParams(location.search).get("seed") === s,
        seed,
      );
      assert.equal(
        await page.locator(".summaryRow strong").first().innerText(),
        "20 / 360",
      );
    }
    await field("Seed").selectOption("Tất cả");
    if (["Balance Group", "Occupation"].includes(t))
      await shot(t.split(" ")[0], 1536, 864, true);
  }
  await page.reload();
  await field("Thuộc tính").waitFor();
  assert.equal(
    await field("Thuộc tính").inputValue(),
    "Encoded Marital Status",
  );
  await click("Heatmap");
  await page.locator(".heat").waitFor();
  assert.equal(await page.locator(".heat th").count(), 4);
  await shot("heatmap-f1", 1536, 1080);
  await click("Đặt lại");
  await field("Họ mô hình").selectOption("Logistic Regression");
  assert(await field("Pooling").isDisabled());
  await click("Đặt lại");
  await click("Bootstrap CI");
  await shot("forest", 1536, 1150);
  assert.equal(await page.locator(".forest tbody tr").count(), 30);
  await click("Độ ổn định");
  await shot("stability", 1536, 1080);
  await click("Heatmap");
  await page.locator(".heat").waitFor();
  assert.equal(await page.locator(".heat th").count(), 6);
  await shot("heatmap", 1536, 1100);
  await click("Bảng kết quả");
  await shot("table", 1536, 1100);
  await click("Sau");
  await page.getByText("Trang 2 / 6", { exact: false }).first().waitFor();
  await field("Tìm kết quả").fill("PhoBERT");
  await page.getByText("12 kết quả").waitFor();
  const download = page.waitForEvent("download");
  await click("Xuất CSV");
  const content = fs.readFileSync(await (await download).path(), "utf8");
  assert.equal(content.trim().split("\n").length, 13);
  assert(!content.includes("runs/"));
  await click("Đặt lại");
  await click("Đổi giao diện");
  await shot("dark", 1920, 1080);
  await shot("benchmark-mobile", 390, 844, true);
  for (const path of ["methodology"]) {
    await page.goto(origin + "/" + path + "/");
    await page.locator(".method6").waitFor();
  }
  assert.deepEqual(issues, []);
  console.log("PASS D5 regression routes, interactions, offline and layouts");
} finally {
  await browser?.close();
  server.close();
}
