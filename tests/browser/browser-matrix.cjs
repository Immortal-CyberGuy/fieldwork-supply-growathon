/* Normal buyer actions against a real HTTP server. Interception is confined to explicitly named failure tests. */
"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs/promises");
const path = require("node:path");
const { pathToFileURL } = require("node:url");
const { chromium, firefox, webkit } = require("playwright");

const SAMPLE = "We need four laptops for the Accounts team. Budget INR 2.4 lakh. At least 16 GB RAM and 512 GB SSD minimum. Prefer each to weigh at most 1.5 kg.";
const productIds = s => s.search.eligible.map(x => x.product.sku);

async function load(page, base, hash = "workspace") {
  await page.goto(base + "/#" + hash, {waitUntil:"domcontentloaded"});
  await page.waitForFunction(() => document.querySelector("#mode")?.textContent.trim());
}

async function act(page, endpoint, trigger, expected = 200) {
  const [response] = await Promise.all([
    page.waitForResponse(r => r.request().method() === "POST" && new URL(r.url()).pathname === "/api/" + endpoint),
    trigger(),
  ]);
  const data = await response.json();
  assert.equal(response.status(), expected, JSON.stringify(data));
  await page.waitForFunction(() => document.querySelector("main")?.getAttribute("aria-busy") !== "true");
  return data;
}

async function send(page, message) {
  await page.locator("#message").fill(message);
  return act(page, "turn", () => page.locator("#message").press("Enter"));
}

async function openEditor(page) {
  await page.locator("#edit-brief").click();
  await page.locator("#brief-dialog[open]").waitFor();
}

async function fields(page, values) {
  for (const [name, value] of Object.entries(values)) {
    const control = page.locator(`#brief-form [name="${name}"]`);
    if (typeof value === "boolean") await control.setChecked(value);
    else if ((await control.evaluate(e => e.tagName)) === "SELECT") await control.selectOption(value);
    else await control.fill(value);
  }
}

async function applyEditor(page, values) {
  await openEditor(page);
  await fields(page, values);
  return act(page, "brief", () => page.locator("#save-brief").click());
}

async function editorPreference(page, field, mode, threshold) {
  await page.locator("#add-pref").click();
  const row = page.locator("#pref-rows .pref-line").last();
  await row.locator(".pref-field").selectOption(field);
  await row.locator(".pref-mode").selectOption(mode);
  if (threshold !== undefined) await row.locator(".pref-value").fill(threshold);
}

async function noOverflow(page, label) {
  const bounds = await page.evaluate(() => ({
    width: document.documentElement.clientWidth, content: document.documentElement.scrollWidth,
  }));
  assert.ok(bounds.content <= bounds.width + 1, label + " " + JSON.stringify(bounds));
}

async function tabTo(page, target) {
  await target.waitFor({ state: "visible" });
  const direction = await target.evaluate(el => el.compareDocumentPosition(document.activeElement) &
    Node.DOCUMENT_POSITION_FOLLOWING ? "Shift+Tab" : "Tab");
  const path = [];
  for (let i = 0; i < 55; i++) {
    if (await target.evaluate(e => e === document.activeElement)) return;
    if(i < 25) path.push(await page.evaluate(()=>document.activeElement.id || document.activeElement.getAttribute("aria-label") || document.activeElement.tagName));
    await page.keyboard.press(direction);
  }
  throw Error("Unable to reach "+await target.textContent()+" using "+direction+". Focus path "+path.join(", "));
}

async function keyAction(page, target) {
  await tabTo(page, target);
  await page.keyboard.press("Enter");
}

async function openDetails(page, label) {
  const summary = page.locator("summary").filter({hasText:label});
  if (!(await summary.evaluate(el => el.parentElement.open))) await summary.click();
}

async function setupBrief(page) {
  return applyEditor(page, { quantity: "4", team: "Finance team", total_paise: "240000",
    ram_gb: "16", ssd_gb: "512" });
}

async function openSavedHTML(page, file, engine) {
  if (engine === "webkit") {
    // Windows WebKit rejects file:// navigation in Playwright's offline network mode.
    // Render the exact downloaded file in a new offline page instead.
    await page.setContent(await fs.readFile(file,"utf8"),{waitUntil:"domcontentloaded"});
    return "downloaded bytes, offline renderer";
  }
  await page.goto(pathToFileURL(file).href,{waitUntil:"domcontentloaded"});
  return "offline file URL";
}

async function runMatrix({ base, dir, engines }) {
  const failures = [];
  let passed = 0, scanCount = 0;
  async function audit(page, label, engine) {
    if (engine !== "chromium") return;
    await page.addScriptTag({path: require.resolve("axe-core/axe.min.js")});
    const findings = await page.evaluate(async () => {
      const result = await window.axe.run(document, {runOnly: {type: "tag",
        values: ["wcag2a","wcag2aa","wcag21a","wcag21aa","wcag22aa"]}, resultTypes: ["violations"]});
      return result.violations.map(v => ({rule:v.id, impact:v.impact,
        elements:v.nodes.slice(0, 5).map(n => ({target:n.target,reason:n.failureSummary}))}));
    });
    scanCount++;
    if (findings.length) {
      console.error("  Accessibility findings",label,JSON.stringify(findings));
      failures.push("Accessibility scan " + label + ": " + JSON.stringify(findings));
    }
  }
  for (const engine of engines) {
    const browserType = {chromium,firefox,webkit}[engine];
    assert.ok(browserType, "Unknown engine " + engine);
    const browser = await browserType.launch({downloadsPath:dir});
    console.log("\n" + engine + " " + browser.version());
    async function scenario(name, execute, options = {}) {
      const context = await browser.newContext({viewport:{width:1366,height:900},acceptDownloads:true, ...options});
      const jsErrors = [];
      context.on("page", page => page.on("pageerror", err => jsErrors.push(err.message)));
      const page = await context.newPage();
      page.setDefaultTimeout(20000);
      page.setDefaultNavigationTimeout(45000);
      try {
        await execute(page, context);
        assert.deepEqual(jsErrors, [], "Uncaught browser exceptions");
        console.log("  PASS",name);
        passed++;
      } catch (err) {
        console.error("  FAIL",name,err.message);
        failures.push(engine + " / " + name + ": " + err.stack);
      } finally {
        await context.close();
      }
    }
    try {
      await scenario("Unassisted keyboard purchase, grounded comparison, two revisions and offline quotation", async (page, context) => {
        await load(page,base);
        await audit(page,"empty workspace",engine);
        await tabTo(page,page.locator("#message"));
        await page.keyboard.insertText(SAMPLE);
        const pending = await act(page,"turn",() => page.keyboard.press("Enter"));
        assert.equal(pending.brief.pending_paise,24000000);
        assert.equal(pending.brief.total_paise,null);
        assert.equal(await page.locator("#results").isVisible(),false);
        const s = await act(page,"brief",() => keyAction(page,page.getByRole("button",{name:"Whole order",exact:true})));
        assert.deepEqual(productIds(s), ["L-102","L-101"]);
        const tradeoff = await page.locator("#results .tradeoff").innerText();
        assert.match(tradeoff, /Ledger 16 saves ₹26,000/);
        assert.match(tradeoff, /Carry 14 is 320 g lighter/);
        await openDetails(page,/compare eligible models/i);
        const table = page.locator("#results table");
        assert.match(await table.innerText(),/Carry 14/);
        assert.match(await table.innerText(),/234,000/);
        assert.match(await table.innerText(),/208,000/);
        await openDetails(page,/models were excluded/i);
        assert.match(await page.locator("#results").innerText(),/4,000 over/);
        await audit(page,"shortlist and expanded comparison",engine);
        const comparison = await send(page,"Compare Carry 14 and Ledger 16.");
        assert.equal(comparison.version,s.version);
        assert.match(comparison.reply,/26,000/);
        await act(page,"select",() => keyAction(page,page.getByRole("button",{name:"Select Carry 14",exact:true})));
        let issued = await act(page,"issue",() => keyAction(page,page.getByRole("button",{name:"Issue quotation",exact:true})));
        const ref = issued.quotes[0].family;
        assert.equal(issued.quotes[0].total_paise,23400000);
        const historyLink = page.locator("#preview-area").getByRole("link",{name:"Quote history"});
        assert.equal(await historyLink.getAttribute("href"), "#quotes");
        const [download] = await Promise.all([page.waitForEvent("download"),keyAction(page,page.locator("#preview-area a[download]"))]);
        const file=path.join(dir,engine+"-"+download.suggestedFilename());
        await download.saveAs(file);
        const offline = await browser.newContext({offline:true,viewport:{width:375,height:812}});
        try {
          const filePage=await offline.newPage();
          await openSavedHTML(filePage,file,engine);
          const quoteText=(await filePage.locator("body").innerText()).replaceAll("\u00a0"," ");
          for(const expectation of [ref,/Revision 1/i,"Accounts team","L-102","234,000","58,500","INR",/valid until/i]) {
            if (typeof expectation === "string") assert.ok(quoteText.includes(expectation),expectation);
            else assert.match(quoteText,expectation);
          }
          await noOverflow(filePage,"offline quote on a phone");
          await audit(filePage,"issued offline quotation",engine);
          await filePage.emulateMedia({media:"print"});
          assert.equal(await filePage.getByRole("button",{name:/print|PDF/i}).count(),0);
          if(engine==="chromium") assert.ok((await filePage.pdf({format:"A4"})).length>2000);
        } finally { await offline.close(); }
        const none=await send(page,"Actually, five people need one. Same budget.");
        assert.equal(none.search.eligible_count,0);
        assert.equal(none.preview,null);
        assert.equal(await page.getByRole("button",{name:/^Select (Carry|Ledger)/}).count(),0);
        assert.match(await page.locator("#results").innerText(),/20,000/);
        await audit(page,"no match and counteroffers",engine);
        await act(page,"alternative",()=>page.getByRole("button",{name:/Raise the order budget/}).click());
        await act(page,"select",()=>page.getByRole("button",{name:"Select Ledger 16",exact:true}).click());
        issued=await act(page,"issue",()=>page.getByRole("button",{name:"Issue quotation",exact:true}).click());
        assert.deepEqual(issued.quotes.map(q=>[q.revision,q.family,q.total_paise]),[[2,ref,26000000],[1,ref,23400000]]);
        await page.locator('[data-nav="quotes"]').click();
        await page.reload();
        await page.locator("#quote-list a[download]").first().waitFor();
        assert.equal(await page.locator("#quote-list a[download]").count(),2);
        assert.match(await page.locator("#quote-list .revision-change").innerText(),/26,000 more overall/);
        const [popup]=await Promise.all([page.waitForEvent("popup"),page.locator('#quote-list a[href$="/1/view"]').click()]);
        assert.match(await popup.locator("body").innerText(),/234,000/);
        await popup.close();
        await audit(page,"quotation history",engine);
        await page.locator('[data-nav="workspace"]').click();
        assert.match(await page.locator("#dialogue").innerText(),/five people/);
        await openDetails(page,/session activity/i);
        assert.match(await page.locator("#events").innerText(),/revision 2/i);
        const isolated=await browser.newContext();
        try {
          const other=await isolated.newPage(); await load(other,base,"quotes");
          assert.equal(await other.locator("#quote-list a[download]").count(),0);
          assert.equal((await other.request.get(base+"/api/quotes/1/download")).status(),404);
        } finally { await isolated.close(); }
      });
      await scenario("Editor validates before save, represents strict and dual budgets, ordered preferences and unknown facts",async page=>{
        await load(page,base);
        await openEditor(page);
        await fields(page,{quantity:"0",team:"Editor team",purpose:"Travel",total_paise:"234000",unit_paise:"58500",ram_gb:"16",ssd_gb:"512",weight_g:"1360"});
        await audit(page,"brief dialog",engine);
        await page.locator("#save-brief").click();
        assert.equal(await page.locator('#brief-form [name="quantity"]').evaluate(e=>e.validity.rangeUnderflow),true);
        await fields(page,{quantity:"2.5"});
        assert.equal(await page.locator('#brief-form [name="quantity"]').evaluate(e=>e.validity.stepMismatch),true);
        await fields(page,{quantity:"4"});
        await editorPreference(page,"weight_g","at_most","1500");
        await editorPreference(page,"price_paise","min");
        let s=await act(page,"brief",()=>page.locator("#save-brief").click());
        assert.deepEqual(productIds(s),["L-102"]);
        assert.deepEqual(s.brief.preferences.map(x=>x.field),["weight_g","price_paise"]);
        s=await applyEditor(page,{total_strict:"strict"}); assert.deepEqual(productIds(s),[]);
        s=await applyEditor(page,{total_strict:"inclusive",total_paise:"233999.99"}); assert.deepEqual(productIds(s),[]);
        assert.equal(s.brief.total_paise,23399999);
        s=await applyEditor(page,{total_paise:"234000",unit_strict:"strict"}); assert.deepEqual(productIds(s),[]);
        s=await applyEditor(page,{unit_strict:"inclusive",weight_strict:"strict"}); assert.deepEqual(productIds(s),[]);
        s=await applyEditor(page,{weight_strict:"inclusive",ssd_strict:"strict"}); assert.deepEqual(productIds(s),[]);
        s=await applyEditor(page,{ssd_strict:"inclusive",ram_strict:"strict"}); assert.deepEqual(productIds(s),[]);
        s=await applyEditor(page,{ram_strict:"inclusive",weight_g:"",unsupported:"verified 12-hour battery"});
        assert.equal(s.search.eligible_count,0); assert.match(s.question,/battery/);
        assert.equal(await page.locator("#results").isVisible(),false);
        await openEditor(page);
        await fields(page,{unsupported:"",flexible:true});
        assert.equal(await page.locator('[name="total_paise"]').isDisabled(),true);
        await page.locator(".pref-line").first().getByRole("button",{name:/remove preference/i}).click();
        await editorPreference(page,"weight_g","min");
        s=await act(page,"brief",()=>page.locator("#save-brief").click());
        assert.equal(s.brief.flexible,true); assert.equal(s.brief.total_paise,null); assert.equal(s.brief.unit_paise,null);
        assert.deepEqual(s.brief.preferences.map(x=>x.field),["price_paise","weight_g"]); assert.equal(productIds(s)[0],"L-101");
        await openEditor(page); await fields(page,{quantity:"9"}); await page.keyboard.press("Escape");
        assert.equal(await page.locator("#brief-dialog").isVisible(),false);
        assert.equal((await (await page.request.get(base+"/api/state")).json()).brief.quantity,4);
      });
      await scenario("Conflicting tabs, failed load, failed save and lost issuance response recover without losing or duplicating the order",async (page,context)=>{
        await page.route("**/api/state",route=>route.fulfill({status:503,json:{error:"Temporary failure."}}),{times:1});
        await page.goto(base);
        await page.getByRole("button",{name:"Retry",exact:true}).click();
        await page.waitForFunction(()=>document.querySelector("#mode")?.textContent.trim());
        await setupBrief(page);
        const second=await context.newPage(); await load(second,base);
        await openEditor(page); await fields(page,{quantity:"7"});
        await applyEditor(second,{quantity:"5"});
        await act(page,"brief",()=>page.locator("#save-brief").click(),409);
        await page.locator("#alert").waitFor({state:"visible"});
        assert.match(await page.locator("#brief-fields").innerText(),/5 laptops/);
        assert.equal(await page.locator("#brief-dialog").isVisible(),false);
        await openEditor(page); await fields(page,{quantity:"4"});
        await page.route("**/api/brief",route=>route.fulfill({status:503,json:{error:"Storage is temporarily unavailable. Please retry."}}),{times:1});
        await act(page,"brief",()=>page.locator("#save-brief").click(),503);
        assert.match(await page.locator("#editor-error").innerText(),/Storage/);
        assert.equal((await(await page.request.get(base+"/api/state")).json()).brief.quantity,5);
        await act(page,"brief",()=>page.locator("#save-brief").click());
        await act(page,"select",()=>page.getByRole("button",{name:"Select Carry 14",exact:true}).click());
        await page.route("**/api/issue",async route=>{const saved=await route.fetch(); assert.equal(saved.status(),200); await route.abort("failed");},{times:1});
        await page.getByRole("button",{name:"Issue quotation",exact:true}).click();
        await page.locator("#alert").waitFor({state:"visible"});
        const s=await act(page,"issue",()=>page.getByRole("button",{name:"Issue quotation",exact:true}).click());
        assert.deepEqual(s.quotes.map(q=>q.revision),[1]); assert.equal(s.quotes[0].total_paise,23400000);
        await second.close();
      });
      await scenario("Catalog search and responsive layouts across phone, tablet and desktop",async page=>{
        await load(page,base,"catalog");
        const search=page.locator("#catalog-search");
        await search.fill("l-102"); assert.match(await page.locator("#catalog-grid").innerText(),/Carry 14/);
        await search.fill("Missing model"); assert.equal(await page.locator("#catalog-grid article").count(),0);
        await search.fill(""); assert.equal(await page.locator("#catalog-grid article").count(),6);
        await page.locator("#stock-only").check();
        assert.equal(await page.locator("#catalog-grid article").count(),5);
        assert.doesNotMatch(await page.locator("#catalog-grid").innerText(),/Road 16/);
        for(const [sort,expectedFirst] of [["price_paise","Entry 8"],["weight_g","Carry 14"],["stock","Entry 8"],["sku","Ledger 16"]]) {
          await page.locator("#catalog-sort").selectOption(sort);
          assert.match(await page.locator("#catalog-grid article").first().innerText(),new RegExp(expectedFirst));
        }
        await page.locator("#stock-only").uncheck();
        await audit(page,"catalog",engine);
        for(const [width,height] of [[320,640],[390,844],[768,1024],[1366,900]]) {
          await page.setViewportSize({width,height});
          for(const key of ["workspace","catalog","quotes"]){
            await page.locator('[data-nav="'+key+'"]').click();
            await page.waitForFunction(k=>document.querySelector('[data-nav="'+k+'"]').getAttribute("aria-current")==="page",key);
            await noOverflow(page,key+" at "+width);
            assert.equal(await page.locator('[data-nav="'+key+'"]').getAttribute("aria-current"),"page");
          }
          await page.locator('[data-nav="workspace"]').click(); await openEditor(page);
          await noOverflow(page,"dialog at "+width);
          const box=await page.locator("#brief-dialog").boundingBox();
          assert.ok(box.width<=width+1);
          await page.keyboard.press("Escape");
        }
        await page.setViewportSize({width:390,height:844});
        const s=await setupBrief(page); assert.equal(s.search.eligible_count,2);
        await openDetails(page,/compare eligible models/i);
        await noOverflow(page,"mobile comparison at 390");
        await act(page,"select",()=>page.getByRole("button",{name:"Select Carry 14",exact:true}).click());
        await act(page,"issue",()=>page.getByRole("button",{name:"Issue quotation",exact:true}).click());
        await noOverflow(page,"mobile issue at 390");
        await page.locator('[data-nav="quotes"]').click(); await noOverflow(page,"mobile history at 390");
      },{viewport:{width:390,height:844},hasTouch:true});
      await scenario("Editable sample, multiline draft, in-flight submit guard, pending-budget editor and quantity counteroffer",async page=>{
        await load(page,base);
        await page.locator("#sample").click();
        const field=page.locator("#message");
        assert.match(await field.inputValue(),/four laptops/i);
        await field.press("End"); await field.press("Shift+Enter");
        assert.ok((await field.inputValue()).includes("\n"));
        assert.equal((await(await page.request.get(base+"/api/state")).json()).brief.quantity,null);
        let release, started;
        const gate = new Promise(resolve=>{release=resolve;});
        const pending = new Promise(resolve=>{started=resolve;});
        let posted=0;
        await page.route("**/api/turn",async route=>{posted++;started();await gate;await route.continue();});
        const action=act(page,"turn",()=>field.press("Enter"));
        try {
          await pending;
          assert.ok(await page.locator("#send").isDisabled());
          assert.equal(await page.locator("main").getAttribute("aria-busy"),"true");
          await field.press("Enter");
        } finally {release();}
        const ambiguous=await action;
        assert.equal(ambiguous.brief.pending_paise,24000000); assert.equal(posted,1);
        await page.unroute("**/api/turn");
        await openEditor(page);
        await fields(page,{pending_basis:"total"});
        const confirmed=await act(page,"brief",()=>page.locator("#save-brief").click());
        assert.equal(confirmed.brief.total_paise,24000000); assert.equal(confirmed.brief.pending_paise,null);
        const none=await send(page,"Make that five, everything else stays.");
        assert.equal(none.search.eligible_count,0);
        const choice=none.search.alternatives.find(a=>a.patch.quantity===4);
        assert.ok(choice);
        const four=await act(page,"alternative",()=>page.getByRole("button",{name:choice.label,exact:true}).click());
        assert.equal(four.brief.quantity,4); assert.equal(four.brief.total_paise,24000000);
        assert.deepEqual(productIds(four),["L-102","L-101"]);
      });
    } finally { await browser.close(); }
  }
  console.log(`Matrix: ${passed} browser scenarios passed across ${engines.join(", ")}. ${scanCount} axe accessibility scans performed.`);
  if(failures.length) throw Error(failures.join("\n\n"));
}

module.exports={runMatrix,openSavedHTML};
