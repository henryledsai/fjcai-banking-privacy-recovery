import { chromium } from "playwright";
import { serve } from "../scripts/serve.mjs";
import { once } from "node:events";
import assert from "node:assert/strict";
import fs from "node:fs";
const server = serve(0);
await once(server, "listening");
const root = "http://127.0.0.1:" + server.address().port;
const dir = "output/d6/final/";
fs.mkdirSync(dir, { recursive: true });
const b = await chromium.launch({
  channel: process.env.BROWSER_CHANNEL || "chrome",
});
const issues = [],
  seen = new Set(),
  violations = [];
try {
  const p = await b.newPage({ viewport: { width: 1366, height: 768 } });
  p.setDefaultTimeout(6500);
  p.on("pageerror", (e) => issues.push(e.message));
  p.on("console", (m) => {
    if (m.type() === "error") issues.push(m.text().slice(0, 220));
  });
  p.on("response", (r) => {
    if (r.status() >= 400) issues.push(r.url());
  });
  await p.route("**/*", (r) => {
    if (
      r
        .request()
        .url()
        .startsWith(root + "/")
    )
      return r.continue();
    issues.push(r.request().url());
    return r.abort();
  });
  const btn = (name) => p.getByRole("button", { name, exact: true });
  const wait = async () => {
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(210);
  };
  const layout = async (name, w, h, shot = true) => {
    await p.setViewportSize({ width: w, height: h });
    await wait();
    const err = await p.evaluate(() => {
      const e = [];
      if (document.documentElement.scrollWidth > innerWidth)
        e.push("width " + document.documentElement.scrollWidth);
      for (const s of document.querySelectorAll(".plot svg")) {
        const r = s.getBoundingClientRect();
        for (const t of s.querySelectorAll("text")) {
          const b = t.getBoundingClientRect();
          if (
            b.left < r.left - 2 ||
            b.right > r.right + 2 ||
            b.bottom > r.bottom + 2 ||
            b.top < r.top - 2
          )
            e.push(t.textContent);
        }
      }
      return e;
    });
    if (err.length) issues.push([name, err]);
    if (shot)
      await p.screenshot({
        path: dir + name + ".png",
        fullPage: name !== "drawer",
      });
  };
  const links = async () => {
    for (const u of await p
      .locator("a[href]")
      .evaluateAll((as) => as.map((x) => x.href)))
      seen.add(u);
  };
  const axe = async (key) => {
    if (!(await p.evaluate(() => !!window.axe)))
      await p.addScriptTag({ path: "node_modules/axe-core/axe.min.js" });
    const findings = await p.evaluate(async () =>
      (
        await window.axe.run({
          runOnly: {
            type: "tag",
            values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"],
          },
        })
      ).violations.map((x) => [
        x.id,
        x.nodes.length,
        x.nodes
          .slice(0, 3)
          .map((n) => [n.target.join(" "), n.failureSummary.slice(0, 180)]),
      ]),
    );
    if (findings.length) violations.push([key, findings]);
    fs.writeFileSync(dir + "axe.json", JSON.stringify(violations));
  };
  const close = async () => {
    await p.keyboard.press("Escape");
    await p.locator("dialog").waitFor({ state: "hidden" });
  };
  const audit = async () => {
    await p.locator("dialog[open]").waitFor();
    assert.match(await p.locator("dialog").innerText(), /[a-f0-9]{64}/);
  };
  await p.goto(root);
  await p.locator(".plot svg").first().waitFor();
  for (const [i, key] of [
    "overview",
    "pipeline",
    "benchmark",
    "inference",
    "privacy-utility",
    "residual-risk",
    "methodology",
  ].entries()) {
    await p.setViewportSize({ width: 1366, height: 768 });
    await p.locator("nav a").nth(i).click();
    await p.locator(".page .cite6").first().waitFor();
    await wait();
    await links();
    await layout(key + "-light", 1920, 1080);
    await axe(key);
    if (i === 0 || i === 2) {
      for (const t of await p.locator(".tools6").all()) {
        await t.locator("button").first().click();
        await t.locator("button").last().click();
        await layout(key + "-zoom", 1366, 768, false);
        await t.locator("button").last().click();
        await t.locator("button").first().click();
      }
    }
    const ref = await p
      .locator(".page .cite6")
      .first()
      .getAttribute("data-record");
    await p.locator(".page .cite6").first().press("Enter");
    await audit();
    assert.equal(await p.locator("dialog select").inputValue(), ref);
    await close();
    await btn("Đổi giao diện").click();
    await layout(key + "-dark", 1366, 768);
    await axe(key + "-dark");
    await btn("Đổi giao diện").click();
    await btn("Trình chiếu").click();
    for (const [w, h] of [
      [1920, 1080],
      [1366, 768],
      [1280, 720],
      [390, 844],
    ])
      await layout(key + "-present" + w, w, h, w === 1280);
    await p.keyboard.press("Escape");
    await layout(key + "-mobile", 390, 844);
    await p.reload();
    await p.locator(".page .cite6").first().waitFor();
    console.log(key, "checked");
  }
  await btn("Tra cứu bằng chứng").press("Enter");
  await audit();
  const search = p.locator("dialog input");
  await search.fill("zzznoresult");
  await p.getByText(/Không tìm thấy/).waitFor();
  await search.fill("geographic logistic raw 42 results");
  await audit();
  assert.match(await p.locator("dialog").innerText(), /manifest lịch sử/);
  await layout("drawer", 390, 844);
  await axe("drawer");
  await close();
  await p.setViewportSize({ width: 1366, height: 768 });
  const go = async (key) => {
    await p.locator('.nav6 a[href$="=' + key + '"]').press("Enter");
    await p.waitForURL("**/?view=" + key);
    await wait();
    await links();
  };
  for (const key of ["splits", "models", "protocol", "terms", "audit"]) {
    await go(key);
    if (key === "models" || key === "protocol") {
      for (const el of await p.locator(".modelRow").all()) await el.click();
    }
    if (key === "terms") {
      assert.equal(await p.locator(".method6 details").count(), 24);
      await p.getByLabel("Tìm thuật ngữ").fill("bootstrap");
      await p.locator(".method6 summary").first().press("Enter");
    }
    if (key === "audit") assert.equal(await p.locator(".flag6").count(), 7);
    await layout(key, 1366, 768);
    await layout(key + "-mobile", 390, 844, false);
  }
  await p.goBack();
  await p.getByLabel("Tìm thuật ngữ").waitFor();
  await p.goForward();
  await p.locator(".flag6").first().waitFor();
  await p.reload();
  await p.locator(".flag6").first().waitFor();
  for (const u of seen) {
    const url = new URL(u);
    assert.equal(url.origin, root);
    if (!(await p.request.get(u)).ok()) issues.push(u);
    if (url.hash) {
      await p.goto(u);
      await wait();
      if (!(await p.locator(url.hash).count()))
        issues.push("anchor " + url.hash);
    }
  }
  console.log("links", seen.size, "issues", JSON.stringify(issues));
  fs.writeFileSync(dir + "axe.json", JSON.stringify(violations, null, 2));
  console.log("axe", JSON.stringify(violations).slice(0, 2300));
  assert.deepEqual(issues, []);
  assert.equal(violations.length, 0);
  console.log("PASS D6");
} finally {
  await b.close();
  server.close();
}
