import { chromium } from "playwright";
import { serve } from "../scripts/serve.mjs";
import { once } from "node:events";
import assert from "node:assert/strict";
import fs from "node:fs";
const server = serve(0);
await once(server, "listening");
const origin = "http://127.0.0.1:" + server.address().port;
const dir = "output/d6/explore/";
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
  async function shot(name, width = 1536, height = 900, fullPage = true) {
    await page.setViewportSize({ width, height });
    await page.evaluate(() => {
      window.scrollTo(0, 0);
      return document.fonts.ready;
    });
    await page.waitForTimeout(380);
    const errors = await page.evaluate(() => {
      const list = [];
      if (document.documentElement.scrollWidth > innerWidth)
        list.push("width " + document.documentElement.scrollWidth);
      for (const svg of document.querySelectorAll(".d5 .plot svg")) {
        const b = svg.getBoundingClientRect();
        if (Math.abs(b.width - svg.closest(".plot").clientWidth) > 2)
          list.push("resize");
        for (const t of svg.querySelectorAll("text")) {
          const r = t.getBoundingClientRect();
          if (
            r.left < b.left - 2 ||
            r.right > b.right + 2 ||
            r.top < b.top - 2 ||
            r.bottom > b.bottom + 2
          )
            list.push(t.textContent);
        }
      }
      return list;
    });
    if (errors.length) issues.push([name, errors]);
    console.log(name, errors);
    await page.screenshot({ path: dir + name + ".png", fullPage });
  }
  const click = async (name) => {
    const el = button(name).first();
    await el.click();
    await page.waitForTimeout(100);
  };
  const tab = async (name) => {
    await button(name).press("Enter");
    await page.waitForFunction(
      (n) =>
        document.querySelector(".dTabs button[aria-pressed=true]")
          .textContent === n,
      name,
    );
  };
  await page.locator("nav a").nth(4).click();
  await page.locator(".d5 .plot svg").waitFor();
  await shot("trade-light", 1920, 1080);
  await shot("trade-laptop", 1366, 768);
  await shot("trade-compact", 1280, 720);
  await click("Trình chiếu");
  await shot("trade-presentation", 1366, 768);
  await page.keyboard.press("Escape");
  await click("Đổi giao diện");
  await shot("trade-dark", 1920, 1080);
  await click("Đổi giao diện");
  await click("HGB");
  await page.getByText("-0,049189", { exact: true }).first().waitFor();
  await page.getByRole("group", { name: "Lọc điểm" }).getByText("LR").click();
  await click("Phóng đại");
  await click("Nhãn số");
  await click("Phóng to");
  await shot("trade-zoom");
  await page
    .locator(".d5 .plot svg path[fill='#397ae0' i]")
    .first()
    .hover({ force: true });
  await page.waitForTimeout(300);
  assert.match(
    await page.locator(".d5 .plot").innerText(),
    /LR · Lần 1 · Fold 1/,
  );
  await page.getByText("Bảng điểm theo lần lặp và fold").click();
  assert.equal(await page.locator("details[open] tbody tr").count(), 15);
  await click("Thu nhỏ");
  await click("Cả hai");
  await shot("trade-mobile", 390, 844);
  await tab("Thành phần bảo vệ");
  await click("Churn");
  await click("Nhãn số");
  await shot("components");
  await tab("Nhóm đặc trưng");
  for (let i = 1; i <= 6; i++) await click("G" + i);
  await click("Nhãn số");
  await shot("groups");
  await tab("Chi phí vận hành");
  for (const m of ["LR", "HGB"]) {
    await click(m);
    for (const policy of ["A", "B"]) {
      await click(policy);
      for (const r of ["1", "2", "5", "10", "20"]) {
        await click(r);
        assert(
          (await page.locator(".dPanel .note").innerText()).includes(
            "r = " + r + ",",
          ),
        );
      }
    }
  }
  await click("A");
  await click("Nhãn số");
  await shot("cost");
  await page.reload();
  await page.locator(".d5 .plot svg").waitFor();
  assert(page.url().includes("model=HGB"));
  await page.locator(".d5 .heading a").click();
  await page.locator(".dForest").first().waitFor();
  await shot("risk-light", 1920, 1080);
  await shot("risk-laptop", 1366, 768);
  await shot("risk-compact", 1280, 720);
  await click("Trình chiếu");
  await shot("risk-presentation", 1366, 768);
  await page.keyboard.press("Escape");
  await click("Đổi giao diện");
  await shot("risk-dark", 1920, 1080);
  await click("Đổi giao diện");
  await shot("risk-mobile", 390, 844);
  await tab("Phơi lộ số dư");
  await click("Nhãn số");
  await shot("distance");
  await click("Giữ nhóm");
  await shot("retention", 390, 844);
  await tab("Suy luận có kiểm soát");
  await shot("controlled");
  await page.getByText("0,934991", { exact: true }).waitFor();
  await tab("Proxy & token");
  await click("Nhãn số");
  for (const t of [
    "gender",
    "married",
    "occupation",
    "geography",
    "age",
    "balance",
  ])
    await page.getByLabel("Đích proxy").selectOption(t);
  await shot("proxy");
  await tab("Giới hạn");
  await shot("limits");
  for (const route of ["privacy-utility", "residual-risk"]) {
    await page.goto(origin + "/" + route + "/");
    await page.locator(".dTabs").waitFor();
    await page.setViewportSize({ width: 390, height: 844 });
    for (const el of await page.locator(".dTabs button").all()) {
      await el.click();
      await page.waitForTimeout(250);
      assert(
        await page.evaluate(() => document.documentElement.scrollWidth <= 390),
      );
    }
  }
  assert.deepEqual(issues, []);
  console.log(
    "PASS D5 offline, routes, keyboard, filters, 20 costs, six proxy tasks, mobile",
  );
} finally {
  await browser?.close();
  server.close();
}
