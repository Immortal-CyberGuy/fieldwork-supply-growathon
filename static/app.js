"use strict";

const $ = (id) => document.getElementById(id);
const pathData = {
  chat: "M20 11a7 7 0 0 1-7 7H8l-5 3 1.2-5.2A7.5 7.5 0 0 1 3 11a8.5 8.5 0 0 1 17 0ZM7.5 10h8m-8 3h5",
  sliders: "M4 6h7m4 0h5M4 12h2m4 0h10M4 18h9m4 0h3M11 4v4m-5 2v4m7 2v4",
  edit: "m14.5 5.5 4 4M4 20l4.5-1 12-12a2.8 2.8 0 0 0-4-4l-12 12L4 20Z",
  send: "M12 19V5m-6 6 6-6 6 6",
  spark: "m12 3 2.1 6.9L21 12l-6.9 2.1L12 21l-2.1-6.9L3 12l6.9-2.1L12 3Z",
  person: "M12 13a4 4 0 1 0 0-8 4 4 0 0 0 0 8ZM5 20a7 5.5 0 0 1 14 0",
  activity: "M3 12h4l3-7 4 14 3-7h4",
  search: "M10.5 17a6.5 6.5 0 1 0 0-13 6.5 6.5 0 0 0 0 13Zm5-1.5 5 5",
  laptop: "M5 6h14v10H5ZM2 19h20l-3-3H5l-3 3Z",
  close: "m6 6 12 12M18 6 6 18",
  file: "M6 3h8l4 4v14H6ZM14 3v5h4M9 12h6m-6 4h6",
  arrow: "M4 12h15m-6-6 6 6-6 6",
  check: "M4.5 12.5 9 17l10-10",
  travel: "M4 8h16v12H4ZM9 8V5h6v3M8 9v10m8-10v10",
  wallet: "M3 7h17v13H3ZM3 7l14-4v4m3 5h-6v4h6",
  people: "M9 11a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7ZM2 20a7 6 0 0 1 14 0m0-15a3 3 0 0 1 .3 6m1 2a5.5 5.5 0 0 1 4.5 6"
};
function icon(name) {
  const ns = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(ns, "svg");
  svg.setAttribute("viewBox", "0 0 24 24");
  svg.setAttribute("class", "icon");
  svg.setAttribute("aria-hidden", "true");
  const path = document.createElementNS(ns, "path");
  path.setAttribute("d", pathData[name] || "");
  svg.append(path);
  return svg;
}
document.querySelectorAll("[data-icon]").forEach((node) => node.append(icon(node.dataset.icon)));
function node(tag, className, text) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  if (text !== undefined && text !== null) element.textContent = text;
  return element;
}
function button(text, style, action) {
  const element = node("button", style, text);
  element.type = "button";
  element.addEventListener("click", action);
  return element;
}
function link(text, href, style) {
  const element = node("a", style, text);
  element.href = href;
  element.tabIndex = 0;
  return element;
}
const numberFormat = new Intl.NumberFormat("en-GB");
const rupees = (paise) => paise == null ? "Unknown" : "₹" + numberFormat.format(paise / 100);
const formatIST = (iso, timeOnly = false) => {
  if (!iso) return "";
  const date = new Date(iso);
  if (Number.isNaN(date.valueOf())) return "";
  const options = {timeZone: "Asia/Kolkata", hour:"2-digit", minute:"2-digit", hour12:true};
  if (!timeOnly) Object.assign(options, {day:"2-digit", month:"short", year:"numeric"});
  return date.toLocaleString("en-IN", options) + " IST";
};
const units = (value, suffix) => value == null ? "Unspecified" : numberFormat.format(value) + " " + suffix;
const sampleBrief = "We need four laptops for the Accounts team. Budget ₹2.4 lakh. At least 16 GB RAM and a 512 GB SSD minimum. We'd prefer each to weigh at most 1.5 kg.";
const examples = [
  {label:"Office team", detail:"4 laptops · ₹2.4 lakh", icon:"people", text:sampleBrief},
  {label:"Frequent travel", detail:"2 laptops · lightest fit", icon:"travel", text:"We need two laptops for travel. Our total budget is ₹120,000. Prefer the lightest laptop."},
  {label:"Lowest cost", detail:"3 laptops · lowest price", icon:"wallet", text:"We need three laptops for our team. Our budget is ₹160,000 total. We prefer the lowest price."}
];
const preferenceFields = {weight_g:"Weight",price_paise:"Unit price",ram_gb:"RAM",ssd_gb:"SSD"};
const preferenceModes = {min:"Lowest",max:"Highest",at_most:"At most",under:"Under",at_least:"At least",over:"Over"};
function preferenceText(pref) {
  const field = preferenceFields[pref.field] || pref.field;
  if (pref.mode === "min" || pref.mode === "max") return preferenceModes[pref.mode] + " " + field.toLowerCase();
  const amount = pref.field === "price_paise" ? rupees(pref.value) : units(pref.value, pref.field === "weight_g" ? "g" : "GB");
  return field + " " + (preferenceModes[pref.mode] || "").toLowerCase() + " " + amount;
}
function pageName() {
  const name = location.hash.slice(1);
  return ["catalog", "quotes"].includes(name) ? name : "workspace";
}
function showPage() {
  const name = pageName();
  for (const page of ["workspace","catalog","quotes"]) $(page + "-page").hidden = page !== name;
  document.querySelectorAll("[data-nav]").forEach((a) => {
    if (a.dataset.nav === name) a.setAttribute("aria-current","page");
    else a.removeAttribute("aria-current");
  });
  document.title = ({workspace:"Buying workspace",catalog:"Catalog",quotes:"Quotations"})[name] + " · Fieldwork Supply";
}
window.addEventListener("hashchange", () => { showPage(); window.scrollTo(0,0); $("main").focus({preventScroll:true}); });
let state, busy = false, transcript = [], editorVersion, currentSession;
const issueKeys = new Map();
function getStorage(key) {
  try { return sessionStorage.getItem(key); } catch { return null; }
}
function saveTranscript() {
  if (!currentSession) return;
  try { sessionStorage.setItem("fieldwork.chat." + currentSession, JSON.stringify(transcript.slice(-40))); } catch { /* The session remains usable in memory. */ }
}
function restoreTranscript(tag) {
  if (tag === currentSession) return;
  currentSession = tag;
  transcript = [];
  if (!tag) return;
  try {
    const stored = JSON.parse(getStorage("fieldwork.chat." + tag) || "[]");
    if (Array.isArray(stored)) transcript = stored.filter(x => x && ["buyer","assistant"].includes(x.role) && typeof x.text === "string").slice(-40);
  } catch { /* A fresh session can start with the current brief. */ }
}
function addMessage(role,text) {
  if (!text) return;
  transcript.push({role,text});
  if (transcript.length > 40) transcript.shift();
  saveTranscript();
}
function showAlert(message) {
  const box = $("alert");
  box.hidden = !message;
  box.replaceChildren();
  if (message) { box.append(node("span","",message)); box.scrollIntoView({block:"nearest"}); }
}
function focusMatches() {
  const target = $("results-title");
  if (target && !$("results").hidden) {
    target.tabIndex = -1;
    target.focus();
    target.scrollIntoView({block:"nearest"});
  } else {
    $("message").focus();
  }
}
function setBusy(value, status) {
  busy = value;
  $("send").disabled = value || !state;
  $("save-brief").disabled = value || !state;
  $("edit-brief").disabled = value || !state;
  $("sample").disabled = value || !state;
  $("composing-status").textContent = value ? status || "Checking your request…" : "Enter to send · Shift + Enter for a new line";
  $("main").setAttribute("aria-busy", value ? "true" : "false");
}
async function readState() {
  const response = await fetch("/api/state", {cache:"no-store", credentials:"same-origin"});
  if (!response.ok) throw new Error("The workspace could not load. Please retry.");
  return response.json();
}
async function refresh() {
  try { setBusy(true,"Opening your workspace…"); showAlert(""); acceptState(await readState()); }
  catch (error) {
    showAlert(error.message);
    $("alert").append(" ",button("Retry","text-button",refresh));
  } finally { setBusy(false); }
}
function acceptState(next) {
  restoreTranscript(next.session_tag);
  state = next;
  render();
}
async function mutate(path, body, options = {}) {
  if (!state || busy) return false;
  const expected = options.version ?? state.version;
  setBusy(true,options.progress);
  showAlert("");
  try {
    const response = await fetch("/api/" + path, {
      method:"POST",credentials:"same-origin",headers:{"Content-Type":"application/json"},
      body:JSON.stringify({...body,version:expected})
    });
    const data = await response.json();
    if (!response.ok) {
      if (response.status === 409) {
        acceptState(await readState());
        if ($("brief-dialog").open) { $("brief-dialog").close(); }
      }
      throw new Error(data.error || "The request could not be saved. Please try again.");
    }
    restoreTranscript(data.session_tag);
    if (options.buyer) addMessage("buyer", options.buyer);
    const reply = data.reply || (options.buyer ? data.question : "");
    if (reply) addMessage("assistant",reply);
    state = data;
    render();
    $("announce").textContent = reply || options.success || "Buying workspace updated.";
    return true;
  } catch (error) {
    const message = error instanceof TypeError ? "The workspace is unreachable. Your last confirmed brief is preserved." : error.message;
    if ($("brief-dialog").open) { $("editor-error").textContent = message; $("editor-error").hidden = false; }
    else showAlert(message);
    return false;
  } finally { setBusy(false); }
}
function messageNode(role,text) {
  const row = node("div","message" + (role === "buyer" ? " user-message" : ""));
  const avatar = node("div","avatar"); avatar.append(icon(role === "buyer" ? "person":"spark"));
  const copy = node("div");
  copy.append(node("div","speaker",role === "buyer" ? "You" : "Fieldwork Assistant"));
  copy.append(node("p","message-text",text));
  row.append(avatar,copy);
  return row;
}
function renderMessages() {
  const panel = $("dialogue"), b = state.brief;
  const started = Boolean(b.quantity || b.team || b.purpose || b.total_paise != null || b.unit_paise != null || b.pending_paise != null || b.flexible || b.ram_gb || b.ssd_gb || b.weight_g || b.unsupported || b.preferences.length);
  const active = started || transcript.length > 0;
  $("workspace-page").classList.toggle("active-order",active);
  $("desk-intro").hidden = active;
  $("examples-section").hidden = active;
  panel.hidden = !active;
  $("message").placeholder = active ? "Ask a follow-up or change a requirement…" : "We need four laptops for our team…";
  panel.replaceChildren();
  if (started && !transcript.length) {
    panel.append(messageNode("assistant",state.question || "Your current brief is ready. You can compare the matches or update a requirement."));
  } else if (transcript.length) {
    for (const message of transcript) panel.append(messageNode(message.role,message.text));
    if (state.question && !transcript.at(-1).text.includes(state.question)) panel.append(messageNode("assistant",state.question));
  }
  panel.scrollTop = panel.scrollHeight;
  const quick = $("quick-actions");
  quick.replaceChildren();
  if (b.pending_paise != null) {
    for (const [label,field] of [["Whole order","total_paise"],["Per laptop","unit_paise"]]) {
      quick.append(button(label,"soft-button",async () => {
        const changed = await mutate("brief",{patch:{
          [field]:b.pending_paise,[field.replace("_paise","_strict")]:!!b.pending_strict,pending_paise:null,pending_strict:false,flexible:false
        }},{buyer:label,success:"Budget basis confirmed."});
        if (changed) focusMatches();
      }));
    }
  }
}
function renderBrief() {
  const b = state.brief, rows = $("brief-fields"), specs = [];
  const caps = [];
  for (const [key,label] of [["total","total"],["unit","each"]]) if (b[key + "_paise"] != null) caps.push((b[key + "_strict"] ? "< " : "≤ ") + rupees(b[key + "_paise"]) + " " + label);
  if (b.pending_paise != null) caps.push(rupees(b.pending_paise) + " · basis needed");
  if (b.flexible) caps.push("Flexible");
  if (b.ram_gb != null) specs.push((b.ram_strict ? "> " : "≥ ") + units(b.ram_gb,"GB RAM"));
  if (b.ssd_gb != null) specs.push((b.ssd_strict ? "> " : "≥ ") + units(b.ssd_gb,"GB SSD"));
  if (b.weight_g != null) specs.push((b.weight_strict ? "< " : "≤ ") + units(b.weight_g,"g"));
  if (b.unsupported) specs.push("Needs verification · " + b.unsupported);
  const values = [["Quantity",b.quantity ? b.quantity + (b.quantity === 1 ? " laptop":" laptops") : "", "Add quantity", "quantity"],["Budget",caps.join("\n"),"Set budget","total_paise"],["Required",specs.join("\n"),"Add requirements","ram_gb"],["Preferred",(b.preferences || []).map(preferenceText).join("\n"),"Add preference","add-pref"]];
  if (b.team) values.unshift(["Prepared for",b.team]);
  if (b.purpose) values.push(["Purpose",b.purpose]);
  rows.replaceChildren();
  for (const [name,value,prompt,field] of values) {
    const item = node("div","brief-row");
    const description = node("dd",value ? "" : "missing",value);
    if (!value && field) {
      const add = button(prompt,"blank-field",() => {
        openEditor();
        const input = field === "add-pref" ? $(field) : form.elements[field];
        if (input) input.focus();
      });
      description.append(add);
    }
    item.append(node("dt","",name),description);
    rows.append(item);
  }
  const budgetReady = b.pending_paise == null && (b.flexible || b.total_paise != null || b.unit_paise != null);
  const needsReady = !b.unsupported && Boolean(b.ram_gb || b.ssd_gb || b.weight_g || b.preferences.length);
  const ready = [Boolean(b.quantity),budgetReady,needsReady].filter(Boolean).length;
  const progress = $("brief-progress");
  progress.replaceChildren();
  const text = node("div","progress-copy");
  text.append(node("strong","",ready === 3 ? "Ready to compare" : "Brief essentials"),node("span","",ready + " of 3 confirmed"));
  const meter = node("progress","brief-meter"); meter.max=3; meter.value=ready;
  meter.setAttribute("aria-label","Confirmed brief essentials");
  progress.append(text,meter);
  const next = $("brief-next");
  next.replaceChildren();
  next.hidden = !state.preview && (Boolean(state.question) || !state.search?.excluded.length && !state.search?.eligible_count);
  const deskReview = $("desk-review");
  deskReview.hidden = next.hidden;
  if (!next.hidden) {
    deskReview.textContent = state.preview ? "Jump to quote ↓" : state.search.eligible_count ? "Jump to matches ↓" : "Jump to alternatives ↓";
    const review = button(state.preview ? "Review quotation" : state.search.eligible_count ? "Review matches" : "Review alternatives","section-link",() => {
      if (state.preview) focusPreview();
      else focusMatches();
    });
    review.append(icon("arrow"));
    next.append(review);
  }
}
function specList(p) {
  const row = node("div","spec-list");
  for (const spec of [units(p.ram_gb,"GB RAM"),units(p.ssd_gb,"GB SSD"),units(p.weight_g,"g")]) row.append(node("span","",spec));
  return row;
}
function tradeoffSummary(matches, quantity) {
  if (matches.length < 2) return null;
  const first = matches[0];
  const cheapest = matches.reduce((best, row) => row.total_paise < best.total_paise ? row : best, first);
  if (cheapest === first) return null;
  const note = node("p","tradeoff");
  note.append(node("strong","","Order comparison"),document.createTextNode(
    cheapest.product.name + " saves " + rupees(first.total_paise - cheapest.total_paise) +
    " across " + quantity + (quantity === 1 ? " laptop" : " laptops") + " compared with " + first.product.name + "."
  ));
  if (first.product.weight_g != null && cheapest.product.weight_g != null && first.product.weight_g < cheapest.product.weight_g) {
    note.append(document.createTextNode(" Each " + first.product.name + " is " + units(cheapest.product.weight_g - first.product.weight_g,"g") + " lighter."));
  }
  return note;
}
function renderResults() {
  const panel = $("results"), search = state.search;
  panel.replaceChildren();
  if (state.question || !search || !state.brief.quantity || !(search.eligible.length || search.excluded.length || search.alternatives.length)) { panel.hidden = true; return; }
  panel.hidden = false;
  const head = node("div","result-head"), copy = node("div");
  const matches = search.eligible.slice(0,3);
  const title = node("h2","",matches.length ? "Recommended laptops" : "No exact match");
  title.id = "results-title";
  const count = search.eligible_count ?? search.eligible.length;
  copy.append(title,node("p","lede",matches.length ? "Showing " + matches.length + " of " + count + " eligible " + (count === 1 ? "model." : "models.") : "Review the constraints below or edit your buying brief."));
  head.append(copy); panel.append(head);
  const list = node("div","result-list");
  for (const [index,match] of matches.entries()) {
    const p = match.product;
    const card = node("article","result-card" + (index === 0 ? " top-match" : "")), heading = node("div","card-top");
    if (index === 0) {
      const rank = node("span","rank-note"); rank.append(icon("check"),document.createTextNode(matches.length === 1 ? "Eligible model" : "First for your preferences"));
      if (!state.brief.preferences.length && matches.length > 1) rank.lastChild.textContent="Lowest eligible total";
      card.append(rank);
    }
    heading.append(node("h3","product-name",p.name),node("span","product-id",p.sku));
    card.append(heading,specList(p),node("span","stock",p.stock + " in stock"));
    if (match.reasons?.length) {
      const ul = node("ul","reasons");
      for (const reason of match.reasons) ul.append(node("li","",reason));
      card.append(ul);
    }
    const foot = node("div","card-foot"), price = node("div");
    price.append(node("span","amount",rupees(match.total_paise) + " total"),node("span","price-caption",rupees(p.price_paise) + " per laptop"));
    const select = button("Select " + p.name,index === 0 ? "primary-button" : "soft-button",async () => {
      if (await mutate("select",{sku:p.sku,product_version:p.version},{buyer:"Select " + p.name + ".",success:"Quote preview ready."})) focusPreview();
    });
    foot.append(price,select); card.append(foot); list.append(card);
  }
  const tradeoff = tradeoffSummary(matches,state.brief.quantity);
  if (tradeoff) panel.append(tradeoff);
  panel.append(list);
  if (matches.length > 1) {
    const details = node("details","exclusions"), summary = node("summary");
    summary.append(node("span","","Compare eligible models"),node("span","chevron","⌄"));
    const scroll = node("div","compare-scroll"); scroll.tabIndex=0; scroll.setAttribute("role","region"); scroll.setAttribute("aria-label","Side-by-side model comparison");
    const table = node("table"), head = node("thead"), heading = node("tr");
    for (const text of ["Specification",...matches.map(m=>m.product.name)]) {
      const th=node("th","",text); th.scope="col"; heading.append(th);
    }
    head.append(heading); const body=node("tbody");
    const rows=[
      ["Unit price", m=>rupees(m.product.price_paise)],["Order total",m=>rupees(m.total_paise)],
      ["RAM",m=>units(m.product.ram_gb,"GB")],["SSD",m=>units(m.product.ssd_gb,"GB")],
      ["Weight",m=>units(m.product.weight_g,"g")],["Availability",m=>units(m.product.stock,"in stock")]
    ];
    for (const [label,format] of rows) {
      const tr=node("tr"),th=node("th","",label); th.scope="row"; tr.append(th);
      for (const match of matches) tr.append(node("td","",format(match)));
      body.append(tr);
    }
    table.append(head,body);scroll.append(table);details.append(summary,scroll);panel.append(details);
  }
  if (search.alternatives.length) {
    const options = node("div","alternatives");
    options.append(node("h3","option-heading","Changes that would work"));
    search.alternatives.forEach((option,index) => options.append(button(option.label,"soft-button",async () => {
      if (await mutate("alternative",{index},{buyer:option.label,success:"Buying requirement updated."})) focusMatches();
    })));
    panel.append(options);
  }
  if (search.excluded.length) {
    const details = node("details","exclusions"), summary = node("summary");
    summary.append(node("span","","Why " + search.excluded.length + " " + (search.excluded.length === 1 ? "model was" : "models were") + " excluded"),node("span","chevron","⌄"));
    const dl = node("dl");
    for (const item of search.excluded) dl.append(node("dt","",item.product.name + " · " + item.product.sku),node("dd","",(item.reasons || []).join(" ")));
    details.append(summary,dl); panel.append(details);
  }
}
function factGrid(pairs) {
  const grid = node("dl","quote-facts");
  for (const [key,value] of pairs) { const div = node("div"); div.append(node("dt","",key),node("dd","",value)); grid.append(div); }
  return grid;
}
function quoteLinks(revision) {
  const actions = node("div","quote-actions");
  const view = link("View quotation","/api/quotes/" + revision + "/view","soft-button");
  view.target = "_blank"; view.rel = "noopener"; view.setAttribute("aria-label","View quotation revision " + revision + " in a new tab");
  const download = link("Download HTML","/api/quotes/" + revision + "/download","primary-button");
  download.download = ""; download.setAttribute("aria-label","Download HTML for revision " + revision);
  actions.append(view,download);
  return actions;
}
function focusPreview() {
  const title = $("preview-title");
  if (title) { title.tabIndex = -1; title.focus(); title.scrollIntoView({block:"nearest"}); }
}
function renderPreview() {
  const area = $("preview-area"), p = state.preview;
  area.replaceChildren();
  if (!p) return;
  const card = node("section","preview");
  const title = node("h2","",p.issued_revision ? "Quotation issued" : "Quote preview"); title.id = "preview-title";
  card.setAttribute("aria-labelledby",title.id);
  const heading = node("div","preview-head"), fileIcon=node("span","doc-icon");
  fileIcon.append(icon("file"));
  heading.append(fileIcon,title);
  if (p.issued_revision) heading.append(node("span","revision-mark","Revision " + p.issued_revision));
  card.append(heading,node("p","preview-model",p.product.name + " · " + p.product.sku + (p.brief?.team ? " · Prepared for " + p.brief.team : "")));
  card.append(factGrid([["Quantity",p.quantity],["Unit price",rupees(p.product.price_paise)],["Order total",rupees(p.total_paise)]]));
  if (p.issued_revision) {
    const actions = quoteLinks(p.issued_revision);
    actions.append(link("Quote history","#quotes","history-link"));
    card.append(actions);
  }
  else {
    card.append(node("p","preview-terms","Confirm to save a seven-day quotation. Stock is checked again when you issue it."));
    const issue = button("Issue quotation","primary-button",async () => {
      if (!issueKeys.has(p.id)) issueKeys.set(p.id, crypto.randomUUID ? crypto.randomUUID() : Date.now().toString(36) + Math.random().toString(36).slice(2));
      if (await mutate("issue",{preview_id:p.id,request_id:issueKeys.get(p.id)},{success:"Quotation issued.",progress:"Checking stock and saving your quote…"})) focusPreview();
    });
    card.append(issue);
  }
  area.append(card);
}
function renderCatalog() {
  const catalog = state.catalog, grid = $("catalog-grid");
  const query = $("catalog-search").value.trim().toLowerCase();
  const stockOnly=$("stock-only").checked, order=$("catalog-sort").value;
  const filtered = catalog.filter(p => (!stockOnly || p.stock > 0) && (p.name + " " + p.sku).toLowerCase().includes(query));
  if (order !== "sku") filtered.sort((a,b) => {
    if (a[order] == null || b[order] == null) return Number(a[order] == null) - Number(b[order] == null);
    return (order === "stock" ? b[order] - a[order] : a[order] - b[order]) || a.sku.localeCompare(b.sku);
  });
  $("catalog-count").textContent = filtered.length + (filtered.length === 1 ? " model" : " models") + (filtered.length !== catalog.length ? " of " + catalog.length : "");
  grid.replaceChildren();
  for (const p of filtered) {
    const card = node("article","catalog-card"), top = node("div","card-top");
    const device = node("span","device-symbol"); device.append(icon("laptop"));
    top.append(device,node("span","product-id",p.sku));
    const foot = node("div","card-foot");
    const price=node("div","catalog-price");
    price.append(node("span","price-caption","Per laptop"),node("span","amount",rupees(p.price_paise)));
    foot.append(price,node("span","stock" + (p.stock ? "" : " out"),p.stock ? p.stock + " in stock" : "Out of stock"));
    card.append(top,node("h2","product-name",p.name),specList(p),foot);
    grid.append(card);
  }
  if (!filtered.length) {
    const empty=node("div","panel empty-pane");
    empty.append(node("h2","","No models match your search."),button("Clear catalog filters","soft-button",() => {
      $("catalog-search").value="";$("stock-only").checked=false;renderCatalog();$("catalog-search").focus();
    }));
    grid.append(empty);
  }
}
function renderQuotes() {
  const list = $("quote-list"); list.className = "quote-list"; list.replaceChildren();
  const count = $("quote-count"); count.textContent = state.quotes.length; count.hidden = !state.quotes.length;
  if (!state.quotes.length) {
    const empty = node("div","panel empty-pane");
    empty.append(node("h2","","No quotations yet"),node("p","empty-copy","Choose a recommended model and confirm its quote preview to save your first revision."),link("Go to workspace","#workspace","soft-button"));
    list.append(empty); return;
  }
  for (const [index,q] of state.quotes.entries()) {
    const card = node("article","quote-card");
    const heading = node("div","quote-head"), names = node("div");
    names.append(node("span","quote-ref",q.family + " / Revision " + q.revision),node("h2","product-name",q.product.name));
    heading.append(names,node("span","amount",rupees(q.total_paise)));
    card.append(heading,factGrid([["Quantity",q.quantity],["Unit price",rupees(q.product.price_paise)],["Prepared for",q.brief?.team || "Buying team"],["Issued",formatIST(q.issued_at)], [q.expired ? "Expired" : "Valid until",formatIST(q.expires_at)],["SKU",q.product.sku]]));
    const prior = state.quotes[index + 1];
    if (prior && prior.family === q.family) {
      const changes = [];
      if (q.product.sku !== prior.product.sku) changes.push(prior.product.name + " → " + q.product.name);
      if (q.quantity !== prior.quantity) changes.push(prior.quantity + " → " + q.quantity + " laptops");
      const delta = q.total_paise - prior.total_paise;
      changes.push(delta === 0 ? "Same total" : rupees(Math.abs(delta)) + (delta < 0 ? " less" : " more") + " overall");
      const change = node("p","revision-change");
      change.append(node("strong","","Since revision " + prior.revision),document.createTextNode(changes.join(" · ")));
      card.append(change);
    }
    card.append(quoteLinks(q.revision)); list.append(card);
  }
}
function render() {
  renderMessages(); renderBrief(); renderPreview(); renderResults(); renderCatalog(); renderQuotes();
  const prices = state.catalog.filter(product => product.stock > 0).map(product => product.price_paise);
  $("inventory-summary").textContent = state.catalog.length + (state.catalog.length === 1 ? " model" : " models") +
    (prices.length ? " · In stock from " + rupees(Math.min(...prices)) : " · Currently out of stock");
  const mode = $("mode");
  mode.replaceChildren();
  mode.title = state.mode || "";
  if (state.mode?.startsWith("Gemini · ")) {
    mode.append(document.createTextNode("Gemini"),node("span","model-detail",state.mode.slice("Gemini".length)));
  } else mode.textContent = state.mode || "";
  const events = $("events"); events.replaceChildren();
  for (const e of state.events) { const li = node("li"); li.append(node("span","",e.label),node("time","",formatIST(e.at,true))); events.append(li); }
  if (!state.events.length) events.append(node("li","","Your confirmed actions will appear here."));
}

const dimensions = [
  ["total_paise","Order budget (₹)","total_strict","maximum",true],
  ["unit_paise","Per-laptop budget (₹)","unit_strict","maximum",true],
  ["ram_gb","Minimum RAM (GB)","ram_strict","minimum",false],
  ["ssd_gb","Minimum SSD (GB)","ssd_strict","minimum",false],
  ["weight_g","Maximum weight (g)","weight_strict","maximum",false]
];
const form = $("brief-form");
function fieldLabel(text, control) { const e = node("label","",text); e.append(control); return e; }
function selectInput(name,options) {
  const control = node("select");
  if (name) control.name = name;
  for (const [value,text] of Object.entries(options)) { const opt = node("option","",text); opt.value=value; control.append(opt); }
  return control;
}
for (const [key,caption,flag,direction,currency] of dimensions) {
  const section = $(currency ? "budget-fields" : "spec-fields");
  const input = node("input"); input.type="number"; input.name=key; input.min=currency ? "0" : "1"; input.step=currency ? "0.01" : "1"; input.placeholder="Optional";
  const condition = direction === "minimum" ? {inclusive:"At least (≥)",strict:"Strictly over (>)"} : {inclusive:"At most (≤)",strict:"Strictly under (<)"};
  section.append(fieldLabel(caption,input),fieldLabel(caption.split(" (")[0] + " rule",selectInput(flag,condition)));
}
function amountFromInput(input, currency) {
  const str = input.value.trim();
  if (!str) return null;
  if (currency && !/^\d+(\.\d{1,2})?$/.test(str)) throw new Error("Use whole rupees or up to two decimal places.");
  const [whole,cents=""] = str.split(".");
  const value = currency ? Number(whole) * 100 + Number(cents.padEnd(2,"0")) : Number(str);
  if (!Number.isSafeInteger(value) || value < 0) throw new Error("One of the numbers is outside the supported range.");
  return value;
}
function toggleBudgets() {
  const flexible = form.elements.flexible.checked;
  $("budget-fields").querySelectorAll("input,select").forEach(control => {control.disabled = flexible;});
  const pending = form.elements.pending_basis;
  if (pending) pending.disabled = flexible;
}
function addPreference(pref={field:"weight_g",mode:"min",value:null}) {
  const row = node("div","pref-line");
  const field = selectInput("",preferenceFields), mode = selectInput("",preferenceModes);
  field.className="pref-field"; mode.className="pref-mode"; field.value = pref.field; mode.value=pref.mode;
  const value = node("input"); value.type="number"; value.min="0"; value.className="pref-value";
  value.value=pref.value == null ? "" : String(pref.field === "price_paise" ? pref.value / 100 : pref.value);
  const threshold=fieldLabel("",value); threshold.className="threshold";
  const unitLabel = node("span"); threshold.prepend(unitLabel);
  const remove=button("×","icon-button",() => {row.remove(); $("add-pref").focus();});
  remove.setAttribute("aria-label","Remove preference");
  function configure() {
    const price = field.value === "price_paise";
    value.step=price ? "0.01" : "1";
    unitLabel.textContent = "Threshold (" + (price ? "₹" : field.value === "weight_g" ? "g" : "GB") + ")";
    const compare = !["min","max"].includes(mode.value);
    threshold.hidden = !compare; value.disabled=!compare; value.required=compare;
  }
  field.addEventListener("change",configure); mode.addEventListener("change",configure);
  row.append(fieldLabel("Attribute",field),fieldLabel("Preference",mode),threshold,remove);
  $("pref-rows").append(row); configure();
}
function openEditor() {
  if (!state || busy) return;
  const b = state.brief;
  editorVersion = state.version;
  const elements = form.elements;
  for (const name of ["team","quantity","purpose","unsupported"]) elements[name].value = b[name] ?? "";
  for (const [key,,flag,,currency] of dimensions) {
    elements[key].value = b[key] == null ? "" : (currency ? b[key] / 100 : b[key]);
    elements[flag].value = b[flag] ? "strict" : "inclusive";
  }
  elements.flexible.checked = !!b.flexible;
  const pending = $("pending-budget"); pending.replaceChildren(); pending.hidden = b.pending_paise == null;
  if (b.pending_paise != null) pending.append(fieldLabel("Apply the pending " + rupees(b.pending_paise) + " budget to",selectInput("pending_basis",{pending:"Keep pending",total:"Whole order",unit:"Per laptop",clear:"Remove pending amount"})));
  toggleBudgets();
  $("pref-rows").replaceChildren();
  for (const pref of b.preferences || []) addPreference(pref);
  $("editor-error").hidden = true;
  $("brief-dialog").showModal();
}
function editorPatch() {
  const elements=form.elements,b=state.brief, patch={};
  for (const name of ["team","purpose","unsupported"]) patch[name]=elements[name].value.trim() || null;
  patch.quantity=amountFromInput(elements.quantity,false);
  patch.flexible=elements.flexible.checked;
  for (const [key,,flag,,currency] of dimensions) {
    patch[key] = currency && patch.flexible ? null : amountFromInput(elements[key],currency);
    patch[flag] = patch[key] != null && elements[flag].value === "strict";
  }
  if (patch.flexible || elements.pending_basis?.value === "clear") { patch.pending_paise=null; patch.pending_strict=false; }
  const basis = elements.pending_basis?.value;
  if (!patch.flexible && ["total","unit"].includes(basis)) {
    const key = basis + "_paise";
    if (patch[key] != null && patch[key] !== b.pending_paise) throw new Error("Clear the existing limit or remove the pending amount before applying a different limit to that basis.");
    patch[key]=b.pending_paise; patch[basis + "_strict"]=!!b.pending_strict; patch.pending_paise=null; patch.pending_strict=false;
  }
  patch.preferences = [...$("pref-rows").querySelectorAll(".pref-line")].map(row => {
    const field=row.querySelector(".pref-field").value,mode=row.querySelector(".pref-mode").value;
    const value=["min","max"].includes(mode) ? null : amountFromInput(row.querySelector(".pref-value"),field === "price_paise");
    return {field,mode,value};
  });
  return Object.fromEntries(Object.entries(patch).filter(([field,value]) => JSON.stringify(value) !== JSON.stringify(b[field])));
}
$("edit-brief").addEventListener("click",openEditor);
$("cancel-editor").addEventListener("click",() => $("brief-dialog").close());
$("discard-editor").addEventListener("click",() => $("brief-dialog").close());
$("add-pref").addEventListener("click",() => { addPreference(); $("pref-rows").lastElementChild.querySelector("select").focus(); });
form.elements.flexible.addEventListener("change",toggleBudgets);
form.addEventListener("submit", async (event) => {
  event.preventDefault();
  try {
    const patch=editorPatch();
    if (!Object.keys(patch).length || await mutate("brief",{patch},{version:editorVersion,buyer:"I updated my buying brief.",success:"Brief updated."})) $("brief-dialog").close();
  } catch (error) { $("editor-error").textContent = error.message; $("editor-error").hidden = false; }
});
$("catalog-search").addEventListener("input",() => { if (state) renderCatalog(); });
for (const id of ["stock-only","catalog-sort"]) $(id).addEventListener("change",() => {if (state) renderCatalog();});
function useExample(text) {
  $("message").value=text;
  $("message").focus();
  $("announce").textContent="Example added to the message field. Edit it or send it to the assistant.";
}
for (const [index,example] of examples.entries()) {
  const choice = button("","starter",() => useExample(example.text));
  if (index === 0) choice.id = "sample";
  choice.setAttribute("aria-label",example.label);
  const copy = node("span","starter-copy");
  copy.append(node("strong","",example.label),node("small","",example.detail));
  choice.append(icon(example.icon),copy,icon("arrow"));
  $("starters").append(choice);
}
$("desk-review").addEventListener("click",() => state?.preview ? focusPreview() : focusMatches());
$("message").addEventListener("keydown",event => {
  if (event.key === "Enter" && !event.shiftKey && !event.isComposing) { event.preventDefault(); if (!busy) $("chat-form").requestSubmit(); }
});
$("chat-form").addEventListener("submit", async event => {
  event.preventDefault();
  const input = $("message"), message = input.value.trim();
  if (!message || busy) return;
  if (await mutate("turn",{message},{buyer:message,progress:"Reading your request…"})) {
    if (input.value.trim() === message) input.value="";
    input.focus({preventScroll:true});
  }
});
showPage();
refresh();
