# Fieldwork Supply

**Growathon 2026 · Problem 3 · AI Sales Assistant**

[Live app](https://fieldwork-supply-growathon.vercel.app) · [Project PDF](docs/Fieldwork-Supply.pdf) · [Architecture](docs/ARCHITECTURE.md) · [Submission guide and recording script](docs/SUBMISSION.md)

An office manager has a quotation for four laptops. A fifth colleague joins, but the preferred model has only four units in stock. How much more should Finance approve?

Fieldwork Supply asks clarifying questions, checks the whole order against the catalog and explains the trade-offs. The buyer chooses a model and confirms a personalised quotation they can print or download. When the request changes, the assistant calculates feasible alternatives and keeps the original offer available for comparison.

## Try it as a buyer

1. In a fresh [workspace](https://fieldwork-supply-growathon.vercel.app/#workspace), choose **Office team** and **Send**. The brief asks for 16 GB RAM and a 512 GB SSD, with a preference for laptops weighing at most 1.5 kg.
2. Choose **Whole order** for the ₹240,000 budget. Compare the two eligible models. Carry 14 is 320 g lighter per laptop. Ledger 16 costs less.
3. Choose **Select Carry 14 → Issue quotation → View quotation** to see the offer for Accounts.
4. Return to the workspace and send **“Actually, five people need one. Same budget.”** Open **Why 6 models were excluded** to check stock and prices.
5. Choose **Raise the order budget by ₹20,000**, then **Select Ledger 16 → Issue quotation → Quote history**.

| Quotation | Model | Quantity | Unit price | Total |
|---|---|---:|---:|---:|
| Revision 1 | Carry 14 | 4 | ₹58,500 | ₹234,000 |
| Revision 2 | Ledger 16 | 5 | ₹52,000 | ₹260,000 |

The revised quotation costs ₹26,000 more. The original budget still had ₹6,000 available, so Finance needs to approve **₹20,000**.

## Implementation

Vercel serves the Flask backend and browser interface. Gemini interprets customer language. Python checks the six-product catalog and computes prices in integer paise. Neon PostgreSQL stores briefs, stock, selections and immutable quote revisions. The public app operates independently of the participant's computer. The [architecture guide](docs/ARCHITECTURE.md) traces a buyer turn and a quotation through the deployed system.

The prototype supports English, INR and one SKU per quote. Prices and stock are fictional. Quotes are valid for seven days and do not reserve inventory. If model access fails, the hosted service offers a rule-based parser and an editable brief.

## Verification

On 24 December 2026, 64 backend tests and 15 browser scenarios passed. The [matching test](tests/test_matching_oracle.py) checked 1,000 generated orders against an independent exhaustive search. The [deployed workflow check](tests/live_deployment.py) verified live interpretation, duplicate confirmations, separate buyer sessions and quote retrieval after reconnecting.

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

## Deployment

To deploy a copy, use the Vercel Flask preset, connect a Neon database that supplies `DATABASE_URL`, add `GEMINI_API_KEY` as a sensitive production variable, then run `vercel deploy --prod`. The first request initializes and seeds the database. Configuration names are in [.env.example](.env.example).

## Attribution

The buying workflow, synthetic catalog, matching rules, quotation engine, interface and tests were created for this entry with AI coding assistance. The laptop image was generated with OpenAI ImageGen. Third-party components include Flask, Jinja, psycopg, Gemini, Neon PostgreSQL, Vercel, Playwright and axe-core. The project PDF uses screenshots of the deployed prototype and a QR code generated with qrcode-terminal.
