# Growathon 2026 submission checklist

**Assigned problem 3 — AI Sales Assistant.** The participant PDF asks the agent to interact with customers, understand their requirements and recommend suitable products. The required outputs are product recommendations and a personalized quotation.

| Item | Status | Evidence or remaining action |
|---|---|---|
| Working, publicly accessible implementation | Ready | [Open Fieldwork Supply](https://fieldwork-supply-growathon.vercel.app). The frontend, Flask API and model integration run on Vercel. Neon PostgreSQL stores the buyer records and quotes. |
| Customer interaction and requirements discovery | Ready | A free-text brief collects the buyer, quantity, budget and specifications. A budget without a basis leads to a clarification. Corrections preserve previously confirmed requirements. |
| Suitable recommendations | Ready | In the four-unit example, Carry 14 costs ₹234,000 and meets the weight preference. Ledger 16 costs ₹208,000. The agent explains why four Flex 16 units exceed the buyer's cap by ₹4,000. |
| Personalized quotation | Ready | The buyer selects and confirms a SKU, then receives a printable offline HTML quote. Changing the order produces a new revision and preserves the original. |
| Accessible GitHub source and project description | Ready | [Public repository and README](https://github.com/Immortal-CyberGuy/fieldwork-supply-growathon). The README explains the business problem, approach, tools, workflow, setup, test suite and attribution. |
| Screen demonstration | Recorded | [Watch the captioned demo](https://fieldwork-supply-growathon.vercel.app/demo/fieldwork-demo.mp4). The 2:13 recording shows live Gemini turns, recommendations, quote issue, a budget conflict and the revised quote. |
| Demonstration on an organizer-approved platform | Pending | Upload the supplied MP4 to Google Drive or YouTube. The PDF specifically names Drive. Set anyone-with-link viewing and verify signed-out playback. The hosted MP4 is available as a backup. |
| Official Google Form | Pending | Submit the required links and project description using the organizer's form **before 6:00 PM IST on 24 December 2026**. Retain the confirmation. |
| Individual participant requirements | Participant action | Review the implementation and attribution, confirm eligibility and authorship, and prepare to explain a model decision, a rejected product and the price calculations. |

## Verification record

| Surface | Checks completed |
|---|---|
| Reference backend | The functional suite exercises catalog ingestion, missing specifications, strict and inclusive budgets, ranked preferences, two buyers, rollback, stale replies, concurrent issuance, idempotency, expiry and downloadable snapshots. |
| Matching oracle | 1,000 generated buying briefs checked against an independent implementation, including exhaustive quantity alternatives and exact affordability boundaries. |
| Language behavior | 10/10 live Gemini prompts passed on 24 December 2026. Median 2.07 s, slowest 4.18 s. Offline fixtures also cover invalid model output, negative quantities, currency, “no more than” and RAM/SSD wording that could be mistaken for an order count. |
| Coverage | 64 reference tests passed. Branch-inclusive coverage across the workflow, cloud adapter, domain, language and storage modules was 88%. Mocks used for driver failures are separate from the public HTTPS checks. |
| Public API and PostgreSQL | Unsigned acceptance used two fresh buyers. It confirmed the complete four-to-five-unit workflow, both quotes, isolation, stale-version rejection, concurrent and duplicate confirmations, and an offline-readable HTML download. The first full cloud run took 15.31 s. |
| Release persistence | With the original PC server stopped, the same buyer session recovered both quotations after a Vercel production redeployment. Both full snapshots and both downloaded HTML files matched their pre-release copies exactly. |
| Browser matrix | All 15 engine/scenario combinations passed across Chromium 149, Firefox 151 and WebKit 26.5. Tests cover strict and dual caps, editing and preference order, comparison, both feasible changes, stale tabs, failure recovery, double confirmation and offline exports. Layout checks used widths of 320, 390, 768 and 1366 pixels. |
| Public UI | Fresh, signed-out desktop Chromium (1440 × 900) and mobile WebKit (390 × 844) sessions used live Gemini, issued both quotations and restored them after reload. Neither reported an uncaught browser error. Chromium opened the downloaded file directly offline. The Windows WebKit automation rendered the exact downloaded bytes offline. |
| Accessibility | Seven Chromium axe-core scans reported zero detected WCAG A/AA violations. Keyboard tests covered navigation, model selection, confirmation and download, including a WebKit focus regression. Screen-reader user testing has not been performed. |
| Source and recording access | GitHub returned HTTP 200 without sign-in. The public MP4 returned HTTP 206 for a playback byte range and its full 7,389,988 bytes matched the decoded, captioned recording. |

**Reproduction.** The [README](README.md) documents the test commands. [Hosted acceptance](tests/live_deployment.py) can save a private session checkpoint and compare both quote snapshots and the downloaded HTML after a deployment. Keep the checkpoint outside the repository.
