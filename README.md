# Fieldwork Supply

**Growathon 2026 · Problem 3 · AI Sales Assistant**

[Open the live app](https://fieldwork-supply-growathon.vercel.app) · [Architecture](docs/ARCHITECTURE.md) · [Recording script](docs/VIDEO_SCRIPT.md) · [Submission checklist](docs/SUBMISSION.md)

An office manager buying four laptops needs to know which models meet the team's requirements, whether the supplier has four in stock and what the *whole order* will cost. Fieldwork asks clarifying questions, explains the trade-offs and issues a personalized quotation the buyer can download or print.

## Try it as a buyer

1. Enter **“We need four laptops for the Accounts team. Budget ₹2.4 lakh. At least 16 GB RAM and 512 GB SSD. We prefer each to weigh at most 1.5 kg.”**
2. Confirm that the budget covers the **whole order**. Carry 14 meets the weight preference for **₹234,000**. Ledger 16 also meets the required specs and saves **₹26,000** across the four units.
3. Select a model, review the quantity and total, then issue the quote. Open or download the itemized document.
4. Change the order to **five laptops with the same budget**. The assistant explains why none qualify. Pay attention to what changes only after the buyer accepts a feasible alternative, and how the first quote remains available under **Quotations**.

## Implementation

Vercel serves the Flask backend and browser interface. Gemini interprets customer language. Python checks the six-product catalog and computes prices in integer paise. Neon PostgreSQL stores briefs, stock, selections and immutable quote revisions. The public app operates independently of the participant's computer. The [architecture guide](docs/ARCHITECTURE.md) traces a buyer turn and a quotation through the deployed system.

The prototype supports English, INR and one SKU per quote. Prices and stock are fictional. Quotes are valid for seven days and do not reserve inventory. If model access fails, the hosted service offers a rule-based parser and an editable brief.

## Verify or deploy

Use Python 3.12. The first two commands below install dependencies and run the backend tests against isolated fixtures. The last command exercises the public app as two new synthetic buyers, including a live Gemini turn and both quotation revisions.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python tests/live_deployment.py https://fieldwork-supply-growathon.vercel.app --require-live
```

For the cross-browser suite, activate the Python environment and run the following from the repository root.

```sh
cd tests/browser
npm ci
npx playwright install chromium firefox webkit
npm run test:e2e:all
```

To deploy a copy, use the Vercel Flask preset, connect a Neon database that supplies `DATABASE_URL`, add `GEMINI_API_KEY` as a sensitive production variable, then run `vercel deploy --prod`. The first request initializes and seeds the database. Configuration names are in [.env.example](.env.example).

## Attribution

The buying workflow, synthetic catalog, matching rules, quotation engine, interface and tests were created for this entry with AI coding assistance. The laptop image was generated with OpenAI ImageGen. Third-party components include Flask, Jinja, psycopg, Gemini, Neon PostgreSQL, Vercel, Playwright and axe-core.
