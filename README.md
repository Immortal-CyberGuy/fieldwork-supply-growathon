# Fieldwork Supply · AI Sales Assistant

[Open the live app](https://fieldwork-supply-growathon.vercel.app) · [Watch the captioned demo](https://fieldwork-supply-growathon.vercel.app/demo/fieldwork-demo.mp4) · [Submission checklist and test results](SUBMISSION.md)

**Growathon 2026, problem 3.** An office manager needs laptops for a team. Unit prices alone cannot tell them whether enough stock exists or whether the whole order fits the budget. Fieldwork asks for the missing information, recommends eligible products and issues a personalized quotation the buyer can print or share.

### Try the purchase

1. In **Workspace**, try the office-team brief and send it. Four laptops need at least 16 GB RAM and 512 GB SSD each. The buyer prefers a weight of at most 1.5 kg.
2. Answer **“For all four together.”** The whole-order budget is ₹240,000. Carry 14 ranks first at ₹234,000. Ledger 16 costs ₹208,000 and weighs 320 g more per laptop. Ask **“Why not Flex 16?”** to see its ₹4,000 shortfall.
3. Select Carry 14, review the preview and issue the quotation. Download the HTML or print to PDF. Each revision records the recipient, requirements, SKU, quantity, unit price, fees, total, issue time, expiry and terms.
4. Send **“Actually, five people need one. Same budget.”** Every product now fails at least one condition. The assistant verifies two possible changes. Four units still fit, or a ₹20,000 budget increase makes five Ledger 16 laptops feasible.
5. Accept the budget change, select Ledger 16 and issue revision 2 for ₹260,000. **Quotations** retains both snapshots and shows what changed.

### What runs in the cloud

| Component | Implementation |
|---|---|
| Web interface and HTTP API | Vercel hosts the Flask application, browser assets, catalog, conversation workflow and quote renderer. |
| Database | A dedicated **Neon PostgreSQL** database provisioned through the Vercel Marketplace stores stock, buyer sessions, brief versions, previews, immutable quotes and issue receipts. The hosted service requires its cloud database connection. |
| Language understanding | The Vercel backend calls Gemini using a sensitive production-only environment variable. It checks the structured response against evidence in the buyer's words. A rule-based interpreter and editable form are available on the server if the provider times out. |
| Isolation and integrity | A private browser cookie identifies the buyer. PostgreSQL transactions serialize conflicting actions for that buyer. A quote is issued once per preview, after the app rechecks stock, price and the brief. |
| Recommendation and pricing | Python compares every required specification, stock level and budget cap. It sorts eligible models using the buyer's ordered preferences, then total and SKU. It calculates every price in integer paise. |

The public application operates independently of the developer's computer. Only offline tests use temporary SQLite fixtures. An issued quote remains available for that browser session, including after a new Vercel deployment. The catalog is synthetic and contains six laptops. Prices are INR, and each quote covers one SKU. The seven-day quotation does not reserve stock or place an order.

### Implementation map

- [Language adapter](language.py) interprets buyer intent and validates field changes.
- [Buying rules](domain.py) check hard constraints, rank candidates and verify feasible budget or quantity changes.
- [HTTP workflow](app.py) handles questions, recommendations, comparisons, previews, confirmation, revision history and downloads.
- [Cloud persistence](cloud_store.py) and [shared storage operations](storage.py) implement transactions and immutable quotes.
- [Catalog](data/catalog.json), [web interface](static/index.html) and [printable quotation](templates/quotation.html) provide the buyer experience.
- [Original implementation plan](IMPLEMENTATION_PLAN.md) includes the analysis of all 30 assignments, requirements and acceptance scenarios. PostgreSQL is the deployed storage choice.

### Reproduce the tests

Use Python 3.12 and Node.js with a recent Playwright-supported version. From the project directory in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
npm ci
npx playwright install chromium firefox webkit
$env:PYTHON = (Resolve-Path '.\.venv\Scripts\python.exe').Path
npm run test:e2e:all
```

The offline suite has no dependency on the production database or a model key. The matching oracle compares the implementation with independently enumerated choices. The browser suite exercises the rendered UI and downloads. One test intentionally fails a database write and expects the warning.

For a live acceptance run, the following command creates fresh synthetic buyers on the deployed app and uses the production model. The ten-turn language evaluation can also be repeated separately with a configured test key.

```powershell
.\.venv\Scripts\python.exe tests/live_deployment.py https://fieldwork-supply-growathon.vercel.app --require-live
node tests/browser-production.cjs https://fieldwork-supply-growathon.vercel.app
.\.venv\Scripts\python.exe tests/live_language_eval.py
```

### Deploy your own copy using the CLIs

Link the repository directory to a Vercel project using the Flask preset. Connect a dedicated Neon PostgreSQL database in the Vercel Marketplace and make its `DATABASE_URL` available in Production. Add `GEMINI_API_KEY` as a sensitive Production variable. Optionally set `GEMINI_MODEL` to override the tested `gemini-3.5-flash-lite` model. Deploy with `vercel deploy --prod`. The first cloud request creates and seeds the database atomically. The app reads credentials only on the server. Keep environment files and runtime data outside source control.

### Attribution

The buying workflow, six-product catalog, ranking and counteroffer rules, quotation engine, UI and tests were created for this entry with AI coding assistance. The unbranded laptop illustration was generated with OpenAI ImageGen. Runtime tools include Python, Flask, Jinja, psycopg, Neon PostgreSQL, Vercel and Gemini. Testing uses unittest, Playwright, Chromium, Firefox, WebKit and axe-core. The included captioned screen recording demonstrates the functioning application.
