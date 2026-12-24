/* Explicit opt-in. Uses fresh anonymous buyer sessions on the supplied deployment. */
"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs/promises");
const os = require("node:os");
const path = require("node:path");
const { chromium, webkit } = require("playwright");
const { openSavedHTML } = require("./browser-matrix.cjs");

async function postThroughUI(page, endpoint, action) {
  const [response] = await Promise.all([
    page.waitForResponse(r => new URL(r.url()).pathname === "/api/" + endpoint && r.request().method() === "POST"),
    action(),
  ]);
  assert.equal(response.status(), 200, endpoint + " returned " + response.status());
  const state = await response.json();
  await page.waitForFunction(() => document.querySelector("main")?.getAttribute("aria-busy") !== "true");
  return state;
}

async function smoke(url, engine, viewport, dir) {
  const browser = await engine.launch({downloadsPath:dir});
  try {
    const context = await browser.newContext({viewport,acceptDownloads:true,hasTouch:viewport.width<600});
    assert.deepEqual(await context.cookies(), []);
    const page = await context.newPage();
    page.setDefaultTimeout(45000);
    const errors = [];
    page.on("pageerror",e=>errors.push(e.message));
    const [initial] = await Promise.all([
      page.waitForResponse(r=>new URL(r.url()).pathname==="/api/state"), page.goto(url,{waitUntil:"domcontentloaded"}),
    ]);
    assert.equal(initial.status(),200);
    const firstState = await initial.json();
    assert.equal(firstState.quotes.length,0); assert.equal(firstState.catalog.length,6);
    await page.locator("#message").fill("Our Accounts team needs four laptops. Budget INR 2.4 lakh. Minimum 16 GB RAM and 512 GB SSD. We prefer each laptop to weigh at most 1.5 kg.");
    let s = await postThroughUI(page,"turn",()=>page.locator("#message").press("Enter"));
    const mode=s.mode;
    assert.equal(s.brief.pending_paise,24000000,"Ambiguous budget");
    await page.getByRole("button",{name:"Whole order",exact:true}).waitFor();
    s = await postThroughUI(page,"brief",()=>page.getByRole("button",{name:"Whole order",exact:true}).click());
    assert.deepEqual(s.search.eligible.map(x=>x.product.sku),["L-102","L-101"]);
    await postThroughUI(page,"select",()=>page.getByRole("button",{name:"Select Carry 14",exact:true}).click());
    s = await postThroughUI(page,"issue",()=>page.getByRole("button",{name:"Issue quotation",exact:true}).click());
    assert.equal(s.quotes[0].total_paise,23400000);
    const [download] = await Promise.all([page.waitForEvent("download"),page.locator("#preview-area a[download]").click()]);
    const file = path.join(dir,engine.name()+"-"+download.suggestedFilename());
    await download.saveAs(file);
    const offline = await browser.newContext({offline:true,viewport});
    let renderMethod;
    try {
      const saved=await offline.newPage(); renderMethod=await openSavedHTML(saved,file,engine.name());
      const text=await saved.locator("body").innerText();
      assert.match(text,/234,000/); assert.match(text,/L-102/);
    } finally { await offline.close(); }
    await page.locator("#message").fill("Actually, five people need one. Same budget.");
    s=await postThroughUI(page,"turn",()=>page.locator("#message").press("Enter"));
    assert.equal(s.search.eligible_count,0);
    assert.match(await page.locator("#results").innerText(),/20,000/);
    await postThroughUI(page,"alternative",()=>page.getByRole("button",{name:/Raise the order budget/}).click());
    await postThroughUI(page,"select",()=>page.getByRole("button",{name:"Select Ledger 16",exact:true}).click());
    s=await postThroughUI(page,"issue",()=>page.getByRole("button",{name:"Issue quotation",exact:true}).click());
    assert.deepEqual(s.quotes.map(q=>q.total_paise),[26000000,23400000]);
    await page.locator('[data-nav="quotes"]').click();
    await page.reload({waitUntil:"domcontentloaded"});
    await page.locator('#quote-list a[href$="/2/download"]').waitFor();
    assert.equal(await page.locator("#quote-list a[download]").count(),2);
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
    assert.deepEqual(errors,[]);
    console.log(JSON.stringify({deployment:new URL(url).origin,engine:engine.name(),version:browser.version(),viewport,
      languageMode:mode, secondTurnMode:s.mode,anonymousEntry:initial.status(),eligible:["L-102","L-101"],
      firstQuoteINR:234000,revisedQuoteINR:260000,persistedRevisions:2,offlineHTMLBytes:(await fs.stat(file)).size,
      offlineRenderMethod:renderMethod,uncaughtBrowserErrors:0}));
  } finally { await browser.close(); }
}

async function main() {
  const url = process.argv[2];
  if (!url || !/^https?:\/\//.test(url)) throw Error("Supply the HTTP(S) deployment URL to test.");
  const dir = await fs.mkdtemp(path.join(os.tmpdir(),"fieldwork-deployed-ui-"));
  try {
    const target=process.argv[3];
    if (!target || target==="desktop") await smoke(url,chromium,{width:1440,height:900},dir);
    if (!target || target==="mobile") await smoke(url,webkit,{width:390,height:844},dir);
    if (target && !["desktop","mobile"].includes(target)) throw Error("Choose desktop, mobile, or omit the argument to run both.");
  } finally { await fs.rm(dir,{recursive:true,force:true,maxRetries:3}); }
}

main().catch(e=>{console.error(e);process.exitCode=1;});
