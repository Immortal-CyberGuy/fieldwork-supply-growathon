# Growathon 2026 · Problem 3 · AI Sales Assistant

**Implementation plan for an individual submission**  
A buyer can describe a purchase in ordinary language, see which products meet their requirements, understand a trade-off, and leave with a personalized quotation they can check and share.

The proposed setting is a fictional laptop supplier serving small businesses. A buyer ordering four laptops can afford a model that becomes unaffordable when a fifth employee joins. That single change tests whether the agent understood the budget, remembered the requirements, checked stock and can explain a different purchasing decision. One catalog and one end-to-end conversation are enough to demonstrate the whole problem.

| If you are… | Start with |
|---|---|
| Deciding what to build | [Organizer requirements](#1-what-the-organizers-ask-for) · [All 30 assignments](#2-what-all-30-use-cases-reveal) · [Product choice](#3-product-choice-and-boundaries) |
| Writing the first feature | [Seed catalog](#5-catalog-and-requirements-contract) · [Decision logic](#6-agent-and-decision-logic) · [Worked quotation](#7-worked-acceptance-example-and-quotation) |
| Connecting the conversation and quote | [Functional requirements](#4-functional-requirements) · [Technical implementation](#8-technical-implementation) · [Non-functional requirements](#9-non-functional-requirements) |
| Testing or preparing to submit | [Acceptance cases](#10-verification-and-evidence) · [Solo build schedule](#11-implementation-sequence-for-one-participant) · [Demo and submission](#12-demo-submission-and-definition-of-done) |

## 1. What the organizers ask for

**Source basis.** The participant instructions supplied with the request cover originality, individual participation, permitted tools, evaluation and submission. *Growathon_2026_Use_Cases.pdf* contains 30 assignments on pp. 1–5 and the submission checklist on p. 5. The following distinguishes those sources from the proposed implementation.

| Organizer requirement | Consequence for this entry |
|---|---|
| PDF p. 1, **3. AI Sales Assistant**. Customers need help choosing products and obtaining quotes quickly. The agent must interact with customers, understand requirements and recommend suitable products. The expected outputs are product recommendations and a personalized quotation. | A judge should see both outputs for the **same buyer and requirements**. A list of products demonstrates only the first half. A quote from an item chosen without understanding the buyer omits the advisory work. |
| Original work, individual development, work within the official hackathon duration | The participant designs and owns the workflow, catalog, examples and explanation. Credit frameworks, templates, open-source projects and pre-existing code actually used. The supplied materials state the deadline but give no start time. |
| AI coding assistants, models, APIs, languages and workflow tools are allowed. The participant should understand the implementation. | One model and ordinary application code suffice. Be ready to trace a buyer's sentence into a filter, a recommendation and a quoted amount, and to explain where a model error is caught. |
| PDF p. 5 asks for a working implementation and a screen recording. The participant instructions also allow prototypes and incomplete entries. | Aim for a working purchase journey first. If time runs short, record the functioning slice and identify unfinished features accurately. |
| Explain the business problem, intended solution, approach, tools and how the agent works | Include a short project description, launch instructions, a repeatable example and meaningful limitations with the repository. |
| Submit through the official Google Form **before 6:00 PM IST, 24 December 2026**. The form will be shared during the event. The repository must be accessible to evaluators. | Verify repository and video access, then submit early enough to recover from a link or upload problem. The PDF names Google Drive for the video. The participant message permits Drive or YouTube. A Drive screen recording viewable by anyone with the link satisfies both. |
| Keep credentials private, use AI ethically and be prepared to explain the work if shortlisted | Use synthetic products and buyers, keep the API key server-side, and label the sample prices and availability. The Growiota team reviews submissions and shortlists participants for the next round. |

### What the five judging criteria mean for this prototype

The organizers list five criteria without numerical weights. The evidence below is a proposed way to demonstrate each one.

| Criterion | Decision to implement | Evidence to put on screen or in the repo |
|---|---|---|
| Originality | When an order is impossible, compute a specific change that would make it possible. Let the buyer choose. | At five units, show the extra ₹20,000 needed or the effect of returning to four units. Explain how each option was calculated. |
| Problem relevance | Center the experience on a buyer with a real purchasing decision and a whole-order spending limit. | Show the distinction between ₹2.4 lakh for the team and ₹2.4 lakh per laptop. One clarification prevents a consequential mistake. |
| Technical implementation | Separate language understanding, catalog eligibility and quote arithmetic. Persist quote revisions. | Show a seeded catalog row, the corresponding quote line, an exact-boundary test and a previous quote after an edit. |
| AI agent capabilities | Interpret a free-form request, identify missing information, select a next action and react to changed requirements. | Use a fresh paraphrase, answer the clarification, change quantity and observe the change in feasible products. |
| Practical application | Deliver an itemized artifact a buyer can pass to a colleague. | Open the downloaded quotation and verify who it is for, which needs it meets, quantity, unit price, total, validity and terms. |

## 2. What all 30 use cases reveal

The PDF organizes the assignments into six groups of five. Each pairs a business problem with a task and an observable output. The comparison below shows the input-to-output pattern and what it contributes to interpreting problem 3.

| # · PDF page | Assignment | Task → expected evidence | Lesson for the sales assistant |
|---|---|---|---|
| **Customer service and sales** | | | |
| 1 · p. 1 | AI Customer Support Agent | Query + FAQ → answer or human escalation | Ground answers in a source and handle unresolved requests explicitly. |
| 2 · p. 1 | AI Lead Generation Agent | Prospect details + business needs → prioritized prospects | The object ranked in #3 is the product. The customer is already present. |
| **3 · p. 1** | **AI Sales Assistant** | **Customer conversation → suitable products + personalized quotation** | **Retain the buyer's requirements through selection and pricing.** |
| 4 · p. 1 | AI Customer Feedback Analyzer | Review sentiment + complaint categories → improvement report | Aggregate feedback serves the merchant after purchase. #3 serves an individual deciding now. |
| 5 · p. 1 | AI Appointment Booking Agent | Request + available slots → confirmed booking or reschedule | Recheck availability when the user acts on a recommendation. |
| **Finance and business operations** | | | |
| 6 · p. 1 | AI Invoice Processing Agent | Invoice fields → structured spreadsheet | Financial artifacts need explicit line fields. A sales quotation precedes an invoice. |
| 7 · p. 2 | AI Expense Management Agent | Expense submissions → categories and approval flags | Make missing or ambiguous inputs visible. |
| 8 · p. 2 | AI Financial Report Generator | Revenue, expenses and profit → financial summary and insights | Every displayed amount should reconcile with source data. |
| 9 · p. 2 | AI Payment Reminder Agent | Unpaid invoice status → personalized reminders | Personalization comes from the case details. #3 has no collections workflow. |
| 10 · p. 2 | AI Business Decision Assistant | Combined operational and commercial data → actionable insights | A recommendation should enable a specific next decision. |
| **Human resources and recruitment** | | | |
| 11 · p. 2 | AI Resume Screening Agent | Qualifications against a job description → suitability report | Show the relationship between a requirement and a matching fact. |
| 12 · p. 2 | AI Interview Preparation Agent | Resume, role and practice answers → questions and feedback | Ask questions whose answers change the next step. |
| 13 · p. 2 | AI Employee Onboarding Agent | Policies + employee questions → answers and checklist | A visible requirements summary helps the user correct the agent. |
| 14 · p. 3 | AI Employee Leave Management Agent | Policy + sample balances → approval recommendation | Use sample records to verify constraints before making a recommendation. |
| 15 · p. 3 | AI Job Description Generator | Hiring requirements → role description with skills, duties and qualifications | The final document should reflect the specific request. |
| **Education and learning** | | | |
| 16 · p. 3 | AI Student Academic Assistant | Uploaded materials → explanations with source references | Point to the product fields that justify a claim. |
| 17 · p. 3 | AI Automated Assignment Evaluator | Submission + marking rubric → feedback and improvements | Make ranking rules inspectable. |
| 18 · p. 3 | AI Personalised Learning Agent | Learner level → tailored materials, practice and plan | Identical stock can yield different advice for different buyers. |
| 19 · p. 3 | AI Attendance and Performance Analyzer | Attendance + results → report identifying students needing support | Clearly separate recorded facts from interpretation. |
| 20 · p. 3 | AI College Administration Assistant | Institutional questions + knowledge base → grounded answers | Unknown product facts should remain unknown. |
| **Marketing and content creation** | | | |
| 21 · p. 4 | AI Social Media Marketing Agent | Business research + ideas + captions → weekly content calendar | Deliver something usable after the conversation ends. |
| 22 · p. 4 | AI Competitor Analysis Agent | Products, prices and positioning → competitor comparison report | Compare eligible models on consistent dimensions. |
| 23 · p. 4 | AI Email Marketing Agent | Customer interests → targeted email campaigns | Tailor the buying rationale to stated interests. Outreach is outside this purchase. |
| 24 · p. 4 | AI Content Repurposing Agent | Long-form source → channel-specific content | One verified quote snapshot should supply the screen and download. |
| 25 · p. 4 | AI Customer Retention Agent | Purchase history → retention campaign recommendations | A first-time buyer can use #3 without the purchase history needed to predict churn. |
| **Logistics, technology and automation** | | | |
| 26 · p. 4 | AI Inventory Management Agent | Inventory history + low-stock signals → replenishment advice | Use current sample stock for eligibility. Stock forecasting belongs to #26. |
| 27 · p. 4 | AI Logistics and Delivery Assistant | Requests + sample shipment records → delivery status updates | A delivery date needs shipment data the sales catalog does not contain. |
| 28 · p. 5 | AI IT Helpdesk Agent | Classified issue + technical knowledge base → steps or escalation | Offer a useful next step when the available data cannot resolve a request. |
| 29 · p. 5 | AI Software Bug Analysis Agent | Reports + possible causes + severity → structured issue reports | Give specific, inspectable reasons when a product fails a constraint. |
| 30 · p. 5 | AI Business Workflow Automation Agent | Intake → extract, validate, update records and notify | Demonstrate the complete path from a user message to a saved artifact. |

Across these assignments, the expected outputs range from advice to records and confirmations. Problem 3 combines a justified choice with a commercial document. A buyer should be able to challenge the choice, change a requirement and still obtain an accurate quote.

## 3. Product choice and boundaries

| Direction considered | Interesting decision | Solo build trade-off |
|---|---|---|
| Small-business laptop buying | Decide between lighter machines and a cheaper team order under a fixed budget. Quantity changes can invalidate a previous choice. | A handful of numeric attributes can support a meaningful, verifiable conversation. **Selected.** |
| Printed notebooks for an event | Compare minimum quantities, pack sizes and price breaks against an event budget. | Strong quotation mechanics, but a convincing demo also needs reliable tier and customization rules. |
| Employee welcome kits | Compose a kit for each employee within a shared budget. | Attractive use of bundles, but substitutions and stock across multiple line items make the first usable quote slower to build. |

The **primary user** is an office manager purchasing several identical laptops. They need to know which models satisfy the whole order, what choosing the lighter option costs and what to send for internal approval. The **merchant** is a small supplier that maintains a catalog of prices, specifications and available quantities. The proposed benefit is fewer manual comparisons and fewer quote corrections. Measuring actual time saved would require a buyer trial.

The buyer describes the need, resolves a consequential ambiguity, inspects up to three eligible products, selects one, then issues and downloads a quote. The buyer can interrupt the journey to correct a requirement. If every candidate fails, the agent explains what would make the purchase feasible and waits for the buyer's choice.

**Scope decisions for one participant.** Use English conversation, INR and one SKU per quote with any supported whole-number quantity. Prices and stock are synthetic. Anonymous use, an optional buyer/team label and printable HTML are sufficient. Real supplier integrations, multi-SKU carts, discounts, tax calculation, payment, checkout, reservations, CRM, lead generation and outbound messages are outside this build. A second catalog category or a supplier import UI can wait until the full core journey passes acceptance.

## 4. Functional requirements

**Priority.** P0 is the working submission slice. P1 completes the planned prototype after P0 passes. Changes to the brief and fresh quotes belong in P0. A polished revision browser can follow. Each row describes observable behavior.

| ID | Priority | Behavior | Acceptance condition |
|---|---|---|---|
| F01 | P0 | Start an isolated buying session. Offer a free-text entry point and one example prompt. Make the synthetic catalog visible. | Two browser sessions can use different quantities without seeing each other's brief, selection or quote. |
| F02 | P0 | Extract order quantity, intended use/team, budget amount and basis, required specifications and preferences. Interpret “2.4 lakh” as ₹240,000. | The §7 request yields four units, 16 GB RAM minimum, 512 GB SSD minimum and a weight preference. The budget basis is unresolved until the buyer answers. |
| F03 | P0 | Ask one targeted clarification at a time. Required discovery fields are positive quantity, budget basis and amount or explicit flexibility, plus at least one stated need or preference. | “Four laptops, budget 60k” prompts for the budget basis. “Budget is flexible” clears the cap. “For travel” can prompt for a weight limit or a preference for lighter models. |
| F04 | P0 | Show an editable brief with required limits and optional preferences separated. Preserve confirmed fields on follow-ups. Offer neutral addressing such as “Accounts team” when a personal name is unnecessary. | “Actually five” changes only quantity. “Up to 1.5 kg is a must” moves the weight limit from preferred to required. A buyer can remove a previously stated constraint. |
| F05 | P0 | Use validated catalog data to check stock, minimum RAM/SSD, maximum weight if required, and all applicable budget caps. | Every recommended SKU passes every hard check for the entire requested quantity. A candidate with an unknown required attribute is excluded with a reason. |
| F06 | P0 | Rank eligible candidates by the buyer's preferences and show up to three. For each, give SKU, relevant specs, stock, unit price, order total and one grounded fit or trade-off statement. | With the §7 brief, Carry 14 appears first and Ledger 16 is the less expensive alternative. The buyer can verify the ₹26,000 order difference. |
| F07 | P0 | Handle zero matches. Expose relevant exclusions, compute feasible budget or quantity changes and ask the buyer which constraint to revisit. | At five units and ₹240,000, show that five Ledger 16 units require ₹260,000. No substitute is selected or quoted automatically. |
| F08 | P0 | Accept an explicit item choice by SKU, product card or unambiguous reference to the current displayed list. Show a quote preview and an issue action. | “The second one” resolves against the current list only. An unknown SKU, an old list or “that one” with multiple plausible items prompts for selection. |
| F09 | P0 | Issue an itemized, personalized quote only after selection and confirmation. Recheck the latest brief, product row and availability at issue time. | The quote contains the fields in §7. A changed price or insufficient stock requires an updated choice or preview. A repeated issue action returns the existing snapshot for that request. |
| F10 | P0 | Render the issued quote and provide a self-contained HTML download suitable for printing to PDF. | The file opens offline, shows readable INR amounts, and agrees with the saved revision even after the conversation changes. |
| F11 | P0 | Invalidate the active recommendation list, selection and draft preview on a purchasing constraint edit. Keep issued quotes as immutable snapshots. A subsequent issue produces a new revision for the session. | Editing quantity after revision 1 cannot silently issue the previous SKU. Revision 2 uses the new quantity and references the earlier quote family. |
| F12 | P0 | Handle malformed model responses, model unavailability, invalid entries, missing facts and storage failures. Offer a structured correction form for conversational failures. | No invented catalog fact, silent budget assumption or “issued” message on a failed save. The buyer can continue with already confirmed details. |
| F13 | P1 | Offer a compact comparison and an explanation of a chosen exclusion. | “Why not Flex 16?” on the four-unit brief shows a ₹244,000 order and the ₹4,000 excess. A buyer can distinguish price rejection from a soft weight preference. |
| F14 | P1 | Provide an in-session revision view and visible quote timestamps. | The user can reopen the original and revised snapshots and compare quantity, SKU and total. Earlier downloads remain usable in P0. |
| F15 | P1 | Show a concise activity view using validated events from the application. | A demonstration can show “budget basis confirmed”, “6 checked, 2 eligible” and “revision 1 issued” without displaying private model reasoning or API credentials. |

## 5. Catalog and requirements contract

Use this complete seed catalog for the first build. Names, stock and prices are invented for the demonstration. Prices are final per-unit amounts in INR from the sample merchant. Additional fees are zero. All storage figures below are SSD capacity in GB. Weights are per laptop.

| SKU | Model | RAM (GB) | SSD (GB) | Weight (g) | Stock (units) | Final unit price |
|---|---|---:|---:|---:|---:|---:|
| L-101 | Ledger 16 | 16 | 512 | 1,680 | 8 | ₹52,000 |
| L-102 | Carry 14 | 16 | 512 | 1,360 | 4 | ₹58,500 |
| L-103 | Studio 32 | 32 | 1,024 | 1,820 | 3 | ₹72,000 |
| L-104 | Entry 8 | 8 | 256 | 1,440 | 12 | ₹42,500 |
| L-105 | Road 16 | 16 | 512 | 1,280 | 0 | ₹56,000 |
| L-106 | Flex 16 | 16 | 1,024 | 1,480 | 6 | ₹61,000 |

| Brief field | Representation and validation |
|---|---|
| Buyer label and purpose | Optional team/company alias, plus a short stated purpose or use case. Purpose informs questions and quote wording. Only catalog-supported attributes can justify a performance claim. |
| Quantity | Request a positive whole number if the buyer enters zero, a negative number or a fraction. Laptop orders use whole units. |
| Budget | Each cap stores its basis (whole order or per unit), integer amount in paise and operator (at most or strictly under). A separately tracked status distinguishes unknown, ambiguous, confirmed and explicitly flexible. An unresolved amount retains its original text and value for the next turn. Explicit dual caps must both pass. |
| Required attributes | Optional minimum RAM GB, minimum SSD GB and maximum weight g, with comparison operator. Preserve strict wording such as “under” versus inclusive wording such as “at most”. Normalize exactly representable values and clarify unsupported precision or units. |
| Preferences | Ordered list of supported predicates or directions, e.g. weight ≤1,500 g, lightest, more RAM, more SSD or lowest price. Keep the buyer's explicit priority order. If priorities are unstated, preserve mention order and show it in the editable brief. |
| Unsupported or vague needs | Record a pending question. “Must run our accounting package” needs compatibility data the seed lacks. Explain the missing fact, then ask for a known hardware requirement or confirmation that the unsupported condition can be removed. An unverified mandatory need blocks an eligibility claim. |
| Conversation changes | A typed patch specifies set, clear or retain. Bind each changed value to the relevant words in the current message or an explicit form action. A clear instruction such as “forget the weight preference” removes only that preference. |

Use decimal parsing for money and convert to paise once. For example, ₹2.4 lakh becomes 24,000,000 paise and ₹58,500 becomes 5,850,000 paise. Support ₹, INR, k/thousand and lakh with Indian or plain digit grouping. Ask for clarification on another currency, conflicting figures, an ambiguous budget basis or amounts smaller than one paise. A threshold with no qualifier should follow the visible inclusive “maximum/minimum” form choice or be clarified when its meaning affects eligibility.

## 6. Agent and decision logic

```mermaid
flowchart TD
    A[Buyer message or correction] --> B[Model proposes intent and field changes]
    B --> C{Brief valid and sufficient?}
    C -->|No| D[Ask a targeted question or show correction fields]
    D --> A
    C -->|Yes| E[Check stock, required specs and budget]
    E --> F{Any eligible products?}
    F -->|No| G[Explain blockers and test feasible changes]
    G --> A
    F -->|Yes| H[Rank and explain eligible products]
    H --> I[Buyer selects SKU and confirms preview]
    I --> J{Brief and product facts still current?}
    J -->|No| E
    J -->|Yes| K[Save quote revision and offer download]
    K -->|Buyer changes requirement| A
```

### Turn handling

| State | Trigger and grounded action | Buyer sees |
|---|---|---|
| Collecting requirements | The language model proposes a typed intent and patch. Code validates it, merges supported changes and identifies missing facts. | A brief that updates across turns. For a meaningful ambiguity, one specific question with simple answer options. |
| Ready to search | Required inputs are resolved. Code reads the local catalog, evaluates every hard constraint, records per-SKU reasons and ranks eligible rows. | Ranked choices with comparable costs and relevant specs, or a concrete explanation of why none fit. |
| Waiting for a change | No eligible SKU. Code tests one budget change or one quantity change at a time against the full set of hard constraints. | A feasible alternative stated conditionally. A click or an explicit reply applies it, updates the brief and reruns the search. |
| Waiting for selection | The buyer selects from the current results. The controller binds the SKU to the current brief and catalog version. | A preview with fields, totals and “Issue quotation”. Selecting an item alone does not issue it. |
| Issuing | A single transaction validates the preview, rechecks stock and amounts, then persists or retrieves the immutable snapshot. | The issued quote and download, or a precise instruction to review a change and reconfirm. |
| Reviewing or revising | The buyer edits a requirement, chooses a different SKU or requests the current quote. | An edit starts a fresh evaluation. Requesting the existing quote shows its saved snapshot. |

**Clarification order.** Resolve invalid or contradictory information, then missing quantity, then budget basis/cap, then a consequential missing product need. Skip questions the buyer has answered. Where a preference is optional and the present data already yields meaningful choices, present those choices. Explain a missing capability in ordinary language. For example, the catalog cannot certify software compatibility from a product name.

**A buyer who does not know the specifications.** “I have ₹240,000 in total for four staff laptops. The team travels a lot.” Ask, “Would you like the lightest available model, or is keeping the order cost down more important?” If the buyer chooses the lightest, Carry 14 leads at 1,360 g and ₹234,000 for four. If they choose lowest spend, Entry 8 leads at ₹170,000 for four. Show its 8 GB RAM and 256 GB SSD and invite the buyer to add minimums. The agent can help someone make this decision without fabricating a workload requirement.

**Model contract.** Give the model the last buyer turn, the typed brief, the pending question and current choice identifiers where relevant. Ask for an intent from `update_requirements | select | compare | request_quote | other`, field operations, evidence snippets and an optional selection reference. Treat the output as a proposal. Reject values outside the schema, unmentioned numeric caps and identifiers absent from the current context. In isolation, “total” may resolve a pending budget question using the stored amount. “Yes” confirms only the specific action awaiting confirmation. A read-only question about an option must not update the brief. Use a concise model instruction with one example for corrections and one for ambiguities. Keep quote text, prices, inventory and writes under application control.

For “Actually, five people need one. Same budget”, the only field to change is the quantity.

```json
{
  "intent": "update_requirements",
  "operations": [
    {"op": "set", "field": "quantity", "value": 5, "evidence": "five people need one"}
  ]
}
```

The controller retains the confirmed ₹240,000 total cap because no operation changed it. It then invalidates the old selection and checks all six rows at quantity five. The model never supplies prices or eligible SKUs in this response.

### Eligibility, ordering and alternatives

1. **Check mandatory conditions.** For each candidate compute `line_total_paise = unit_price_paise × requested_quantity`. Require sufficient stock, each known required specification and every active budget cap. Use exact integer comparisons. Capture *all* failed conditions, with required and observed values. An empty eligible set is a valid search result.
2. **Order the eligible set.** Apply the preference list lexicographically. A threshold contributes a pass/fail key, and a direction uses the catalog value in its requested order. An unknown soft value sorts behind a known one. Break remaining ties by cheaper order total, then ascending SKU. With no preference the cheapest eligible order is first. No hidden “AI fit score” is required.
3. **Explain the choice.** Populate sentences from the actual values used by the filter and sorter. For two eligible models, compute the cost difference over the requested quantity. Only claim properties present in the catalog. Explain “lighter by 320 g per laptop” from the two recorded weights. Battery life, compatibility and screen size require their own catalog fields.
4. **Find a budget option.** For a candidate that passes stock, required specs and any other cap, test adjusting just the failing budget cap to the exact required price or total for an inclusive cap. For a strict upper budget, use the smallest representable permitted cap above that amount. Re-run all checks. Offer the least increase within that budget basis that produces any eligible model.
5. **Find a quantity option.** For each candidate that passes specs and the per-unit cap, find the largest integer quantity below the request that fits stock and the remaining total cap. For an inclusive total cap this is `min(requested − 1, stock, floor(total_cap / unit_price))`. Omit the price term when there is no total cap. For a strict total cap use one paise below the cap in the calculation. Reject zero, rerun eligibility, and keep the highest feasible quantity. Use normal ranking for ties.
6. **Request a decision.** Money and quantity have different units. Present at most one verified option for each, with the exact change. If neither works, name the blocking facts and ask which requirement the buyer wants to revisit. If stock is zero, a budget increase alone cannot fix it. Never display a near match as eligible.

## 7. Worked acceptance example and quotation

**Buyer** — “We need four laptops for the Accounts team. Budget ₹2.4 lakh. At least 16 GB RAM and a 512 GB SSD minimum. We'd prefer each to weigh at most 1.5 kg.”  
**Assistant** — “Is ₹2.4 lakh the maximum for all four laptops together, or for each laptop?”  
**Buyer** — “For all four together.”

| Result for four | Evidence and buyer-facing explanation |
|---|---|
| **1. Carry 14 · L-102** | 16 GB, 512 GB, 1,360 g, four in stock. Meets the weight preference. ₹58,500 × 4 = **₹234,000**, leaving ₹6,000. |
| **2. Ledger 16 · L-101** | 16 GB, 512 GB, 1,680 g, eight in stock. ₹52,000 × 4 = **₹208,000**. Saves **₹26,000** across the order versus Carry 14, and each unit is 180 g over the preferred limit. Weight is optional, so this is an eligible alternative. |
| Flex 16 | ₹61,000 × 4 = ₹244,000, or ₹4,000 over the order cap. |
| Studio 32 | Only three are available, and four would cost ₹288,000. |
| Entry 8 | 8 GB RAM and 256 GB SSD both fall short of the required minima. |
| Road 16 | Zero available. |

**Buyer selects Carry 14 and confirms the preview.** A sample issued quotation should contain the following. The app generates its own ID and timestamps when it saves the quote.

| Quote field | Revision 1 example |
|---|---|
| Issuer, reference and recipient | Demo Laptop Supply · Q-1001 / revision 1 · Prepared for Accounts team |
| Requirement summary | Four identical laptops with a whole-order cap of ₹240,000, RAM ≥16 GB and SSD ≥512 GB. Preferred weight ≤1,500 g each. |
| Selected configuration and fit | Carry 14 (L-102), 16 GB RAM, 512 GB SSD, 1,360 g. Meets both minimums and the preferred weight. |
| Quantity × final unit price | 4 × ₹58,500.00 |
| Line amount / subtotal | ₹234,000.00 |
| Additional fees | ₹0.00 |
| **Total payable (INR)** | **₹234,000.00** · ₹6,000.00 below the whole-order budget |
| Issued and valid until | Issued 24 Dec 2026 at 12:30 IST and valid until 31 Dec 2026 at 12:30 IST. Proposed merchant term is seven days from issue. |
| Terms | Illustrative merchant quote based on the recorded catalog version. Prices are final demo prices. Stock was checked at issue. Inventory remains unreserved until an order is placed separately. |

**Buyer** — “Actually, five people need one. Same budget.” The current selection clears. Five Carry 14 units exceed both stock and budget. The lowest feasible five-unit order meeting the specifications is Ledger 16 at **₹260,000**. The assistant can offer to raise the total cap by **₹20,000**, or return to **four units** under ₹240,000. Both options must have passed a fresh eligibility check.

**Buyer** — “Five is essential. Raise the total budget to ₹260,000.” Ledger 16 is now eligible at the exact cap. Its weight still exceeds the *preference*. On selection and confirmation, issue **Q-1001 / revision 2** for 5 × ₹52,000 = **₹260,000**. It leaves ₹0 headroom. Revision 1 still displays its original four Carry 14 units at ₹234,000. This is also a test that the application never quietly converted the preference into a mandatory weight limit.

## 8. Technical implementation

**Proposed stack.** Use Python, Streamlit, Pydantic, SQLite, pytest and one structured-output-capable language model via a server-side SDK. Configure the model name and secret through environment variables. This choice keeps the demo in one process, with one database file and no separate frontend build. Direct comparisons cover every search across the six catalog rows and are easy to demonstrate. A fresh clone should run from documented seed and launch commands.

### Interfaces and ownership

| Suggested module | Interface | Responsibility and failure behavior |
|---|---|---|
| `models.py` | `BuyerBrief`, `BriefPatch`, `Product`, `MatchResult`, `QuoteSnapshot` | Validate units, optional values, comparison operators, intent and allowed fields. Disallow unknown model-output keys. |
| `agent.py` | `interpret_turn(message, brief, pending_question, visible_choices) -> TurnProposal` | One model call to interpret language. Supply only the context needed for the turn. Validate the result and request a correction on ambiguity. |
| `workflow.py` | `apply_turn(session, proposal) -> NextAction` | Merge validated fields, advance the brief version on actual changes, choose the next question or tool, bind selection to the displayed result, and manage pending confirmations. |
| `catalog.py` | `evaluate(brief, products) -> SearchResult` | Pure functions for filtering, ordering, factual explanations and counteroffers. Include per-row rejection reasons and the catalog revision in each result. |
| `storage.py` | `seed_catalog()`, `load_products()`, `load_quote(session, id, revision)` | Validate seed data, own DB reads and migrations, and scope private reads to the current session. Reject duplicate SKUs, negative stock and nonpositive prices. |
| `quotes.py` | `preview(session, sku)`, `issue(session, preview_id, request_id)`, `render_html(snapshot)` | Price from trusted rows, enforce confirmation, save one immutable quote per issuance, and render escaped fields into a self-contained document. |
| `app.py` | Chat input, editable fields, product cards, quote panel and download | Render controller outputs, keep state stable across UI reruns, and disable issue until the correct preview is confirmed. |

The module names are an implementation map. A first build can keep the pure catalog and quote functions in two files and add UI modules as needed.

### Persistence and transaction semantics

| Record | Minimum fields |
|---|---|
| Product | SKU, name, RAM GB, SSD GB, weight g, stock units, unit price paise, currency INR, row version. A catalog generation identifies the seeded set. |
| Buying session | Random server-created session identifier, brief JSON, brief version, workflow state, turn sequence, pending question, search generation and selected SKU if any. Scope all reads and writes to the server's session. |
| Preview | Unique preview ID, owning session, brief version, selected SKU and row version, quantity, unit price, total, generation time and confirmation status. |
| Quote | Quote family ID, revision, session, preview ID, issuance request ID, issue and expiry timestamps, currency, brief snapshot, product facts, line amounts, terms, catalog version. Unique keys on (family, revision), (session, request ID) and preview ID. |

1. **Seed and load.** Import the six rows with stable SKUs and a schema version. Rerunning seed on the same initialized demo database must preserve quotes and existing inventory values. Allow a fresh temporary database for tests.
2. **Create preview.** Resolve the current selection on the server. Recalculate from the current brief and product record. Store the preview ID and versions. The browser can submit a selection or confirmation, never a trusted price.
3. **Issue atomically.** Start a SQLite write transaction with `BEGIN IMMEDIATE`. A successful retry for the same preview returns its existing quote. Reject a reused request ID bound to a different preview. For a fresh issue, verify the active selection, confirmation, brief and row versions, and current eligibility. Recalculate totals, allocate the next family revision, save the snapshot and mark the preview used in the same transaction. Roll back on failure. On a transient busy error retry the entire transaction once, then show a retryable error. Issuing a quote leaves inventory available for other buyers.
4. **Revise and export.** A changed requirement invalidates any unissued preview. A changed selected product starts a new preview. An already-used preview can only retrieve its original result. A new issue retains the family ID and increments revision. Store timestamps in UTC and display them in IST. Show expiry on the saved document. A request for fresh terms after expiry requires a new preview against current data.
5. **Handle catalog changes.** If price or stock changed between display and selection, refresh the displayed facts before requesting confirmation. If a selected row changed between preview and issue, explain the difference and request a new confirmation if still eligible. Otherwise return to results or no-match. Previously issued snapshots keep their recorded facts.
6. **Reject stale turns.** Stamp each incoming message, model result, form action and list selection with its session turn sequence and expected brief or search version. Apply a result only if those versions are current. If a later correction arrived during model inference, preserve it and redisplay the latest brief.

**Model outage path.** For a timeout or invalid result, retain the brief. Allow at most one bounded retry for the turn, then expose the same validated fields through an editable form. Label form mode clearly. Ranking and quote generation continue locally from confirmed inputs. Demonstrate the conversational path with a working model in the submission recording so judges can see how it interprets a new request.

**Recommended repository contents when building.** Include the app modules, synthetic seed file, tests and prompt fixtures, pinned dependencies, an example environment file with placeholders, and a README giving setup, model configuration, demo prompts, limitations and attribution. Exclude local databases, exported buyer quotes, real environment files and secrets from version control.

## 9. Non-functional requirements

These are proposed acceptance targets for this build. Record observed results and the test environment before making a performance or quality claim.

| ID | Quality | Target and verification |
|---|---|---|
| N01 | Monetary correctness | Integer paise throughout computation and persistence. Verify exact cap, strict cap, one-paise shortfall, per-unit/whole-order limits, and every saved line sum. Zero mismatches on the deterministic fixture suite. |
| N02 | Grounding and consistency | Every numerical claim about a product maps to a seed field or a reproducible calculation. The same brief and catalog revision return the same SKU ordering on repeated runs. Verify all six products against a hand-labeled example. |
| N03 | Conversational accuracy | Run ten independently phrased prompts covering five intents or ambiguities in §10. Target at least 9/10 expected first actions, with zero silent hard-constraint relaxations and zero incorrect issued quotes. Record model name, date, prompts, expected and actual actions. |
| N04 | Responsiveness and cost | On the demo machine, target local filter plus quote preview under 250 ms at p95 across 50 warm runs of the six-row catalog. For ten live turns, record median and slowest response, with an 8-second median target. Use at most one normal model call per free-text turn, plus one bounded retry on a failure. Card selection and issuance require zero calls. |
| N05 | Reliability and recovery | Set a 10-second model timeout per attempt, show progress, then give the fallback after at most two attempts. Simulate invalid output, provider timeout and a failed DB write. No case may lose confirmed requirements or report an unsaved quote as issued. |
| N06 | Session isolation and data minimization | Scope every preview, quote and revision lookup by owning session. Test two simultaneous browsers and a crossed reference. Keep API keys on the server, render buyer text safely, and avoid persistent raw prompt/transcript logs by default. Use a team alias in the demo. |
| N07 | Accessible interaction and export | Complete the core journey by keyboard, including clarification, selection, issue and download. Use explicit labels and textual eligibility reasons, distinguish required/preferred with words, and check the quote at narrow screen width and A4 print preview. |
| N08 | Reproducibility | A second clean run from the documented seed and configuration yields the §7 totals. Unit tests use local fixtures and a fake model adapter. A separate live-model smoke run verifies conversational behavior. |
| N09 | Explainability and observability | Show brief fields, selected SKU and applied constraints to the user. Record operational events with action name, durations, result counts and error category. Exclude credentials, raw chat and personal identifiers from event payloads. |
| N10 | Maintainability and contained failure | Catalog ingestion validates row shape and field units before replacing a dataset. A malformed import fails as a unit and reports the row and field. Domain and quoting tests run independently of the UI and model. |

## 10. Verification and evidence

Use the §5 catalog as the test fixture. Build deterministic tests first and keep a separate worksheet for live conversations. The cases below are specifications for future tests.

| Case | Input or change | Expected result |
|---|---|---|
| T01 · Ambiguous budget | Four units, “budget ₹2.4 lakh”, stated RAM and SSD minimums | Ask whether the cap is per unit or for the order. “Together” resolves the pending amount to 24,000,000 paise and retains all other fields. |
| T02 · Ranking and evidence | Original §7 brief | Eligible SKUs in order L-102, L-101. Totals ₹234,000 and ₹208,000. Remaining four receive the reasons in §7. |
| T03 · Budget boundary | Four units, 16 GB/512 GB, total cap ₹234,000 inclusive, then ₹233,999.99 | L-102 qualifies at equality and fails the second case by one paise. With “strictly under ₹234,000” it also fails at equality. |
| T04 · Per-unit and dual caps | Four units, 16 GB/512 GB, ₹60,000 each. Then add a ₹210,000 total cap. | Exactly L-101 and L-102 qualify under the per-unit cap, with order totals of ₹208,000 and ₹234,000. After the total cap is added, only L-101 qualifies. |
| T05 · Hard versus soft weight | Original §7 brief, then make ≤1,500 g mandatory, then remove the limit | L-101 is eligible with a soft penalty, excluded with a hard cap, then eligible again. No price, quantity or RAM requirement changes. |
| T06 · No eligible product | Increase original order to five with the same total cap | Zero eligible. The two verified options are five Ledger 16 at ₹260,000, or a four-unit order within the current cap. An unaccepted suggestion cannot change the brief. |
| T07 · Revised purchase | Accept ₹260,000 total for five and select L-101 | Revision 2 after §7 revision 1 totals ₹260,000. Revision 1 still totals ₹234,000. Only the newly selected SKU can enter the revised quote. |
| T08 · Missing facts | “Must have verified 12-hour battery life” or a fixture with missing RAM and a hard RAM minimum | Explain lack of battery evidence and seek a decision. For the missing RAM exclude that candidate. No fabricated specification or compatibility assurance. |
| T09 · Stale inventory or price | With L-102 previewed at four units, change stock from 4 to 3. In a separate run change price to ₹59,000 | Insufficient stock blocks issue. Price change within the budget requires review of the new ₹236,000 total. Neither stale preview issues a new quote. |
| T10 · Invalid input / repeated issue | Enter 0, −1 or 2.5 as quantity. Double-click issue on a valid preview | Invalid quantities require correction. Two issue requests for one preview produce the same quote and revision. Stock is unchanged. |
| T11 · Read-only comparison and selection | “Why isn't Flex 16 listed?” followed by “pick the second one” on the original results | Explanation gives the ₹4,000 shortfall without altering the brief. Selection resolves to L-101 on this list. After an edit, ask the buyer to choose from the updated results. |
| T12 · Failure and privacy | Return invalid model JSON, fail a DB write and attempt to open another buyer's quote in three separate runs | Preserve confirmed fields and enable form correction. Show a retryable issuance error without creating a partial record. The other session receives no quote data. |
| T13 · Nothing can be fixed with money or quantity | Make ≥64 GB RAM mandatory with a flexible budget | No candidate has the required RAM. A budget increase or reduced quantity cannot solve the mismatch. Ask whether the hardware requirement can change. |
| T14 · Export and expiry | Download revision 1, revise the brief, open the saved HTML offline, then inspect a quote past expiry | Download still shows the original snapshot, total, issue time and expiry. Mark an expired saved quote accordingly in the app and revalidate for a fresh quote. |
| T15 · Strict specification and stable ties | Set a hard limit at most 1,360 g, then under 1,360 g. In a separate test, use two in-stock fixture rows with equal specs and price | L-102 passes the inclusive weight check and fails the strict one. Tied eligible rows appear in ascending SKU order on every run. |
| T16 · Concurrent actions | Submit one preview from two overlapping issue requests. Reuse an already bound request ID for a different preview. Deliver an old model response after a newer quantity edit. | Overlapping issues return one revision. The conflicting request ID fails without a write. The late response cannot restore the old quantity. |

**Live language check.** Write two paraphrases each for ambiguous budget, resolving the pending budget basis, quantity correction, hard-vs-preferred weight and selection from a displayed list. Keep the same starting brief for each pair. For example, compare “Make that five, everything else stays” with “One more person joined the four, keep our overall spend the same.” Both should set quantity to five and preserve the total cap. Record the proposed patch and next visible action. Run a separate operator-assisted walkthrough from a blank session so the actual model, UI, database and download are exercised together.

**Validation with a buyer.** If time permits, ask one person unfamiliar with the app to choose a model and obtain the four-unit quote unaided. Record whether they correctly identify the total, the weight trade-off and who the quote is for. Time the task and report the observed result with the sample size. Treat expected commercial benefits as hypotheses until measured.

## 11. Implementation sequence for one participant

The times below form a proposed work-back schedule in IST on **24 December 2026**, assuming the participant is authorized to work during these hours. Only the submission deadline is set by the organizers. If starting later, preserve the P0 journey and move directly to the recording gate once it works.

| Proposed time (IST) | Build in this order | Exit gate |
|---|---|---|
| 12:15–12:40 | Create the Python project, seed six products, validate units and write typed requirements. Start the local UI and run one real model call using an environment-provided key. | All six rows load. A test phrase returns a typed patch or a diagnosed configuration error. Resolve model access early. |
| 12:40–13:25 | Implement filtering, preference ordering, exclusion reasons and the budget/quantity alternatives as pure functions. | T02–T06 and T13 reproduce the expected eligibility, ordering and amounts without any model call. |
| 13:25–14:15 | Connect free text to the model adapter, validated patch, pending clarification and editable brief. Protect confirmed fields on follow-up. | From a fresh session, a paraphrase of the worked prompt gets a budget question and answering it produces the correct two choices. |
| 14:15–15:05 | Build the results cards, current selection, preview, transaction and printable download. | A buyer selects Carry 14, issues revision 1, downloads it and reopens it offline at ₹234,000. A second click reuses the issued quote. |
| 15:05–15:45 | Wire edits, no-match recovery, revision 2 and stale-preview handling. | The whole five-unit story works live. Changing stock during preview blocks a stale issue. The original quote remains verifiable. |
| 15:45–16:25 | Run deterministic and live conversational cases, check session isolation, keyboard path and download. Fix failures that can change eligibility or price before styling. | Record actual pass/fail counts and observed latency. Run the app once from the written setup steps with a clean demo database. |
| 16:25–16:45 | Add P1 only if the P0 gates pass. Otherwise use this slot for recovery. Finish README, attribution and a concise project description. | A reviewer can start the app, reproduce the example and identify the participant's own work. |
| 16:45–17:20 | Record the working screen demonstration, upload to Drive and set “Anyone with the link can view”. | Open the video from a signed-out browser and check the audio or readable captions, workflow and final quote. |
| 17:20–17:40 | Check repository access, secret hygiene and final form fields. Submit accessible links and the description via the official form. | Verify that the form accepted the submission. Aim to finish by **17:40 IST** to leave a 20-minute buffer before the official cutoff. |

**Short-time cut.** If only 90 minutes of build and submission time remain, use the first hour for three 20-minute blocks covering catalog matching, conversational clarification, and quote selection and issuance. Spend ten minutes checking the journey, then use the final twenty for recording, verifying links and submitting. If there is insufficient time for safe revisions, restrict that partial prototype to one issued quote per session, start a fresh session for a new request and disclose the limitation. Drop comparison polish, history browsing and activity views first. Never describe a simulated run or missing feature as a completed live capability.

| Most likely delivery risk | Earliest signal | Response |
|---|---|---|
| Model access or parsing blocks the demo | First model call fails, or a paraphrase silently changes the budget basis | Fix configuration in the first milestone, bound retries, retain the clarifying question and expose the validated fields. Record which path actually worked. |
| The assistant appears persuasive but is wrong | A recommendation violates budget or a reason mentions an absent spec | Trace the SKU's eligibility record, enforce evidence-based explanations and rerun the strict-boundary fixtures before recording. |
| An edit leaves a stale quote in view | Increasing quantity still offers “Issue” on the old preview | Invalidate the preview on an actual brief change, visibly label the earlier issued revision and rerun T07/T09. |
| Packaging consumes submission time | The first full recording has not begun by 16:45 in the proposed schedule | Freeze features, demonstrate the working slice, and use the remaining time for upload, access checks and the official form. |

## 12. Demo, submission and definition of done

**Suggested screen recording, about three minutes.** The organizers give no prescribed duration. Use a fresh session, legible text and the actual app.

| Time | Show | Explain in the participant's own words |
|---|---|---|
| 0:00–0:20 | A buyer's request beside the small catalog | “Our office manager needs four laptops. A model can meet the specs and still be too expensive for the whole team.” Identify the two deliverables. |
| 0:20–0:55 | Type the §7 request, answer the budget question and inspect the updated brief | Explain why the agent retained the amount and asked what it applied to. Point to a hard spec and a preference. |
| 0:55–1:30 | Compare Carry 14 with Ledger 16, select Carry 14, issue and open the download | Show the ₹26,000 trade-off, the four-unit line, the ₹234,000 total, the recipient and the quote terms. |
| 1:30–2:20 | Change four to five, show no eligible result and the two feasible changes. Accept ₹260,000 total and select Ledger 16. | Explain why increasing the cap by ₹20,000 works, then issue the revised quote. Show the original still reads ₹234,000. |
| 2:20–3:00 | Show the model patch or visible brief, one catalog row and the matching test | Explain what the model interprets, what code verifies and how a stale preview is caught. Identify synthetic stock and the single-SKU scope. |

**Definition of done for the proposed full prototype**

- [ ] A buyer can complete F01–F12 from a blank session through the normal UI. Record the status of P1 features separately.
- [ ] Both expected outputs are visible in the same journey. Each recommendation traces to a catalog fact and the personalized quotation can be read without opening the app.
- [ ] The original, impossible and revised orders reproduce the outcomes in §7. Every monetary, eligibility and issuance integrity case passes. Save actual failures and limitations alongside measured results.
- [ ] The participant can explain one model decision, one deterministic rule, one rejected candidate and one limitation using their own example.

**Organizer submission checklist**

- [ ] Identify **problem 3, AI Sales Assistant**, the business problem and intended solution. Give a brief description of the approach, tools and workflow.
- [ ] Provide the evaluation team with an accessible GitHub repository. In the README identify original work, third-party libraries, templates and any pre-existing code actually used, plus setup instructions and the synthetic-data notice.
- [ ] Check tracked files and repository history for credentials before making access public. Use placeholders in sample configuration.
- [ ] Record the agent's workflow in action. Upload the demonstration, enable anyone-with-link viewing and verify playback from a signed-out browser. Verify repository access using the access method provided to evaluators.
- [ ] Use the **official submission Google Form shared during the hackathon**, confirm acceptance and retain the confirmation if shown. Submit **before 6:00 PM IST on 24 December 2026**.

**Project description to adapt after building.** “This AI Sales Assistant helps a small-business buyer choose laptops and obtain an itemized quotation. It asks whether a budget covers one device or the order, checks the buyer's requirements against a sample catalog, and explains the price and weight trade-offs. If the order is impossible, it calculates a feasible change for the buyer to consider. A language model interprets the conversation. Application code checks inventory, ranks eligible products and calculates the quote.” Keep only the capabilities demonstrated by the submitted build.
