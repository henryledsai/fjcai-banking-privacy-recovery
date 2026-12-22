import { chromium } from "playwright";
import { serve } from "../scripts/serve.mjs";
import { once } from "node:events";
import assert from "node:assert/strict";
import fs from "node:fs";
const server = serve(0);
await once(server, "listening");
const origin = "http://127.0.0.1:" + server.address().port;
const dir = "output/d6/inference/";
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
  page.setDefaultTimeout(15000);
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
  async function shot(name, width = 1536, height = 900, fullPage = false) {
    await page.setViewportSize({ width, height });
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(400);
    const result = await page.evaluate(() => {
      const plot = document.querySelector(".graph");
      const b = plot.getBoundingClientRect();
      return {
        width: document.documentElement.scrollWidth,
        resize: Math.abs(plot.querySelector("svg").clientWidth - b.width) < 2,
        overflow: [...plot.querySelectorAll("svg text")]
          .filter((t) => {
            const r = t.getBoundingClientRect();
            return (
              r.left < b.left - 2 ||
              r.right > b.right + 2 ||
              r.top < b.top - 2 ||
              r.bottom > b.bottom + 2
            );
          })
          .map((t) => t.textContent),
      };
    });
    console.log(name, result);
    if (result.width > width)
      console.log(
        await page.evaluate(() =>
          [...document.querySelectorAll("body *")]
            .filter((t) => t.getBoundingClientRect().right > innerWidth + 1)
            .map((t) => [
              t.tagName,
              t.className?.toString(),
              t.getBoundingClientRect().right,
              t.textContent.slice(0, 20),
            ])
            .slice(0, 16),
        ),
      );
    if (result.overflow.length || !result.resize || result.width > width)
      issues.push(name);
    await page.screenshot({ path: dir + name + ".png", fullPage });
  }
  await page.locator("nav a").nth(3).click();
  await page.locator(".graph svg").waitFor();
  const items = [
    "Geographic",
    "Gender",
    "Age Group",
    "Encoded Marital Status",
    "Occupation",
    "Balance Group",
  ];
  for (const t of items) {
    await page.locator('.attributeTabs [data-target="' + t + '"]').focus();
    await page.keyboard.press("Enter");
    await page.waitForFunction(
      (x) => new URLSearchParams(location.search).get("target") === x,
      t,
    );
    await page.locator(".dossier .lens").waitFor();
    await page.evaluate(() => window.scrollTo(0, 0));
    await shot(t.replaceAll(" ", "-"), 1536, 900, true);
    for (const seed of ["42", "43", "44", "Tất cả"]) {
      await button(seed).click();
      await page.waitForFunction(
        (s) =>
          (new URLSearchParams(location.search).get("seed") || "Tất cả") === s,
        seed,
      );
      await page.waitForFunction(
        (s) =>
          document.querySelector('.seedSet button[aria-pressed="true"]')
            ?.textContent === s,
        seed,
      );
      assert.match(
        await page.locator(".scopeLine").innerText(),
        seed === "Tất cả" ? /60 kết quả/ : /20 kết quả/,
      );
    }
  }
  await page.reload();
  await page.locator(".graph svg").waitFor();
  await page.getByText(/0,934991 AUC/).waitFor();
  await page.getByText(/99,7456%/).waitFor();
  await shot("light", 1920, 1080);
  await shot("laptop", 1366, 768);
  await shot("compact", 1280, 720);
  await button("Trình chiếu").click();
  await shot("presentation", 1366, 768);
  await page.keyboard.press("Escape");
  await button("Đổi giao diện").click();
  await shot("dark", 1920, 1080);
  await button("Đổi giao diện").click();
  await button("Nhãn số").click();
  assert.equal(await page.locator(".deltaLabels").count(), 0);
  await button("Nhãn số").click();
  await button("Trục 0–1").click();
  await button("Phóng to biểu đồ").click();
  await page.locator(".graph").scrollIntoViewIfNeeded();
  await shot("zoom", 1536, 980);
  await button("Phóng to biểu đồ").click();
  await button("Thu phóng").click();
  await page.locator(".graph").hover({ position: { x: 200, y: 22 } });
  await page
    .getByText(/HistGradientBoosting/)
    .filter({ visible: true })
    .first()
    .waitFor();
  await page.mouse.move(0, 0);
  for (const [locator, count] of [
    [".pairTable", 10],
    [".visibility details", 31],
    [".stability details:first-of-type", 10],
    [".stability details:last-of-type", 30],
    [".residual>details", 4],
  ]) {
    const group = page.locator(locator);
    await group.locator("summary").focus();
    await page.keyboard.press("Enter");
    await group.locator("table").waitFor();
    assert.equal(await group.locator("tbody tr").count(), count);
    await group.locator("summary").click();
  }
  await page.evaluate(() => window.scrollTo(0, 0));
  await shot("mobile", 390, 844, true);
  await page.locator(".graph").hover({ position: { x: 160, y: 22 } });
  await page.waitForTimeout(180);
  assert(
    await page.evaluate(() => {
      const tooltip = document.querySelector('.plot div[style*="absolute"]');
      return document.documentElement.scrollWidth === 390 && !!tooltip;
    }),
  );
  await page.mouse.move(0, 0);
  for (const t of items) {
    await page.locator('.attributeTabs [data-target="' + t + '"]').click();
    await page.waitForFunction(
      (x) =>
        document.querySelector(".attributeTabs button[aria-pressed=true]")
          .dataset.target === x,
      t,
    );
    await page.waitForTimeout(120);
    assert(
      await page.evaluate(() => document.documentElement.scrollWidth <= 390),
      t,
    );
  }
  await page.locator('.attributeTabs [data-target="Occupation"]').click();
  await button("43").click();
  await page.waitForFunction(() =>
    document.querySelector(".infHead a").href.includes("seed=43"),
  );
  await page.locator(".infHead a").first().click();
  await page.locator(".filterGrid").waitFor();
  assert.equal(
    await page.getByLabel("Thuộc tính", { exact: true }).inputValue(),
    "Occupation",
  );
  assert.equal(
    await page.getByLabel("Seed", { exact: true }).inputValue(),
    "43",
  );
  assert.deepEqual(issues, []);
  console.log(
    "PASS D4: 6 targets, 18 individual seeds, keyboard, details, chart, tooltip, resize, URL, offline",
  );
} finally {
  await browser?.close();
  server.close();
}
