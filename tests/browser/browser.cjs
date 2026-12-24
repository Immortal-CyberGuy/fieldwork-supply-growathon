/* Run against a temporary database using the local interpreter; no keys or live data are needed. */
const assert = require("node:assert/strict");
const fs = require("node:fs/promises");
const os = require("node:os");
const path = require("node:path");
const net = require("node:net");
const { spawn } = require("node:child_process");
const { setTimeout: delay } = require("node:timers/promises");
const { chromium } = require("playwright");
const { runMatrix } = require("./browser-matrix.cjs");

async function availablePort() {
  const server = net.createServer();
  await new Promise((resolve,reject) => server.once("error",reject).listen(0,"127.0.0.1",resolve));
  const port = server.address().port;
  await new Promise((resolve,reject) => server.close(err=>err ? reject(err) : resolve()));
  return port;
}

async function main() {
  const dir = await fs.mkdtemp(path.join(os.tmpdir(), "fieldwork-ui-"));
  const base = process.env.FIELDWORK_TEST_URL || "http://127.0.0.1:" + await availablePort();
  const root = path.resolve(__dirname, "../..");
  const child = process.env.FIELDWORK_TEST_URL ? null : spawn(process.env.PYTHON || "python",
    ["app.py", "--port", new URL(base).port, "--db", path.join(dir, "demo.sqlite3")],
    { cwd: root, env: { ...process.env, SALES_LANGUAGE_MODE: "local" }, windowsHide: true, stdio: "ignore" });
  let browser;
  try {
    let ready = false;
    for (let i = 0; i < 50; i++) {
      if (child && child.exitCode !== null) throw Error("The test server failed to start.");
      try { ready = (await fetch(base)).ok; } catch {}
      if (ready) break;
      await delay(150);
    }
    assert.ok(ready, "test server ready");
    browser = await chromium.launch({ headless: true, downloadsPath: dir });
    const context = await browser.newContext({ viewport: { width: 1380, height: 900 }, acceptDownloads: true });
    const page = await context.newPage();
    const errors = [];
    page.on("pageerror", err => errors.push(err.message));
    await Promise.all([page.waitForResponse(r => r.url().endsWith("/api/state")), page.goto(base)]);
    async function action(route, trigger) {
      const [r] = await Promise.all([page.waitForResponse(x => x.url().endsWith("/api/" + route)), trigger()]);
      const data = await r.json();
      assert.equal(r.status(), 200, JSON.stringify(data));
      return data;
    }
    async function send(text) {
      await page.locator("#message").fill(text);
      return action("turn", () => page.locator("#message").press("Enter"));
    }
    async function keyboardActivate(locator) {
      await locator.waitFor({ state: "visible" });
      for (let i = 0; i < 80; i++) {
        if (await locator.evaluate(el => el === document.activeElement)) {
          await page.keyboard.press("Enter");
          return;
        }
        await page.keyboard.press("Tab");
      }
      assert.fail("Action was unreachable using Tab");
    }
    await page.getByRole("link", { name: "Catalog", exact: true }).click();
    await page.getByRole("searchbox").fill("L-102");
    assert.ok(await page.locator("#catalog-grid").getByText("Carry 14").isVisible());
    await page.getByRole("link", { name: "Workspace", exact: true }).click();
    await page.getByRole("button", { name: "Edit buying brief" }).click();
    await page.locator("#brief-dialog").waitFor({ state: "visible" });
    await page.keyboard.press("Escape");
    await page.locator("#brief-dialog").waitFor({ state: "hidden" });
    await send("We need four laptops for the Accounts team. Budget INR 2.4 lakh. At least 16 GB RAM and 512 GB SSD minimum. Prefer each to weigh at most 1.5 kg.");
    await page.locator("#dialogue").getByText(/whole order or to each laptop/).last().waitFor();
    const shortlist = await send("For all four together.");
    assert.deepEqual(shortlist.search.eligible.map(x => x.product.sku), ["L-102", "L-101"]);
    await page.getByRole("button", { name: "Select Carry 14" }).waitFor();
    await action("select", () => keyboardActivate(page.getByRole("button", { name: "Select Carry 14" })));
    const first = await action("issue", () => keyboardActivate(page.getByRole("button", { name: "Issue quotation" })));
    assert.equal(first.quotes[0].total_paise, 23400000);
    const [download] = await Promise.all([page.waitForEvent("download"),
      keyboardActivate(page.getByRole("link", { name: "Download HTML" }).first())]);
    if (await download.failure()) {
      const check = await context.request.get(download.url());
      throw Error(`Browser download failed (${await download.failure()}) for ${download.url()}; direct response ${check.status()} ${check.headers()["content-type"]}, ${(await check.body()).length} bytes.`);
    }
    const file = path.join(dir, download.suggestedFilename());
    await download.saveAs(file);
    const html = await fs.readFile(file, "utf8");
    assert.match(html, /Accounts team/);
    assert.match(html, /234,000/);
    const none = await send("Actually, five people need one. Same budget.");
    assert.equal(none.search.eligible_count, 0);
    await action("alternative", () => page.getByRole("button", { name: /Raise the order budget/ }).click());
    await action("select", () => page.getByRole("button", { name: "Select Ledger 16" }).click());
    const second = await action("issue", () => page.getByRole("button", { name: "Issue quotation" }).click());
    assert.deepEqual(second.quotes.map(q => q.total_paise), [26000000, 23400000]);
    await page.getByRole("link", { name: /Quotations/ }).click();
    await page.locator("#quote-list").getByText("Carry 14", { exact: false }).first().waitFor();
    assert.equal(await page.locator("#quote-list").getByRole("link", { name: "Download HTML" }).count(), 2);
    await page.reload();
    await page.locator("#quote-list").getByText("Ledger 16", { exact: false }).first().waitFor();
    const quote = await context.newPage();
    await quote.goto(base + "/api/quotes/2/view");
    await quote.emulateMedia({ media: "print" });
    assert.ok((await quote.pdf({ format: "A4" })).length > 2000);
    const isolated = await browser.newContext({ viewport: { width: 375, height: 812 } });
    const mobile = await isolated.newPage();
    await mobile.goto(base);
    await mobile.locator("#mode").getByText(/Local|Gemini/).waitFor();
    for (const hash of ["workspace", "catalog", "quotes"]) {
      await mobile.goto(base + "/#" + hash);
      assert.equal(await mobile.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true,
        "mobile page fits its viewport: " + hash);
    }
    assert.equal((await mobile.request.get(base + "/api/quotes/1/view")).status(), 404);
    assert.equal(errors.length, 0, errors.join("\n"));
    console.log("Browser checks passed: conversation, catalog, editor, revisions, offline download, A4 print, mobile layout and session isolation.");
    await browser.close();
    browser = null;
    const requested = process.argv.find(arg=>arg.startsWith("--engine="));
    const engines = requested ? [requested.slice("--engine=".length)] :
      process.argv.includes("--all") ? ["chromium", "firefox", "webkit"] : ["chromium"];
    await runMatrix({ base, dir, engines });
  } finally {
    if (browser) await browser.close();
    if (child && child.exitCode === null) {
      const stopped = new Promise(resolve => child.once("exit", resolve));
      child.kill();
      await stopped;
    }
    await fs.rm(dir, { recursive: true, force: true, maxRetries: 3 });
  }
}

main().catch(err => { console.error(err); process.exitCode = 1; });
