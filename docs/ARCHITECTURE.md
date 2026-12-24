# Fieldwork Supply architecture

For Growathon problem 3, Fieldwork turns an office manager's purchase request into a shortlist that explains which laptops fit the **whole order** and a personalized quotation for the model the buyer selects. Gemini interprets the buyer's words. Python checks catalog facts and calculates prices. PostgreSQL records exactly what the buyer confirmed. [Live application](https://fieldwork-supply-growathon.vercel.app)

## Production components

```mermaid
flowchart LR
    B["Buyer in a browser"]
    subgraph V["Vercel"]
      H["Flask HTTP workflow"]
      L["Language adapter"]
      D["Matching and pricing rules"]
      Q["Quotation renderer"]
    end
    G["Gemini API"]
    P[("Neon PostgreSQL")]
    B -->|"Message or buyer action"| H
    H --> L
    L <-->|"Request and structured interpretation"| G
    H --> D
    H <-->|"Catalog, session and quote transactions"| P
    H -->|"Saved revision"| Q
    Q -->|"Printable HTML"| B
```

The browser displays the conversation, editable buying brief, recommendations and revisions. All calls go to the same Vercel application. GitHub holds the source. Vercel deploys the Flask service and provides its server-side model key and database connection. Neon holds the production records across deployments. The built-in rule-based language interpreter also runs on the server. SQLite is available for isolated tests. [Browser client](../static/app.js) · [Flask application](../app.py) · [Vercel configuration](../vercel.json) · [PostgreSQL adapter](../cloud_store.py)

## One turn, from words to a decision

1. **Capture context.** Flask reads the buyer's current brief, the next unanswered question and up to three visible product identifiers. It assigns the turn a sequence number and ends that transaction before calling the model.
2. **Interpret the message.** The adapter parses recognized expressions and, when enabled, asks Gemini for an intent, a product reference and pieces of the buyer's message supporting proposed field changes. It checks the returned structure and source text. Python normalizes quantities, units and currency. For example, “₹2.4 lakh” becomes 24,000,000 paise. The amount stays pending until the buyer resolves its budget basis.
3. **Choose the next action.** Flask checks that the original session version and turn are still current, then applies a validated change. A pending question takes priority over search. A comparison reads the current catalog. Selecting an eligible SKU prepares a preview. Editing a purchasing requirement clears that preview.
4. **Check eligibility.** Each product must have sufficient stock, satisfy all mandatory specifications and fit each applicable budget. A missing mandatory product fact prevents a match. Order total equals unit price in integer paise multiplied by quantity. A strict cap excludes equality.
5. **Rank and explain.** Eligible rows are sorted by the buyer's preferences in priority order, followed by lower order total and ascending SKU. Missing preference values rank behind known ones. With zero matches, the engine tries a change to just one budget cap or the quantity and rechecks all conditions. Only a buyer action applies a proposed change.

Gemini receives the current message, structured brief, pending question and displayed model names and SKUs. The adapter uses a ten-second provider timeout and allows one retry for transient failures or malformed output. If interpretation is unavailable, the app identifies the fallback mode and offers rule-based conversation or the editable brief. [Language adapter](../language.py) · [Eligibility, ranking and alternative calculations](../domain.py)

## Worked decision for the presentation

The Accounts team asks for four laptops with at least 16 GB RAM and 512 GB SSD, preferably at most 1.5 kg each. The buyer confirms that ₹240,000 covers all four.

| Decision | What the buyer can verify |
|---|---|
| Recommend Carry 14 | Four are in stock. Each weighs 1,360 g. Four × ₹58,500 totals **₹234,000**, leaving ₹6,000. |
| Explain the trade-off | Ledger 16 also meets the hard requirements. Four × ₹52,000 totals **₹208,000**, saving ₹26,000. Each is 320 g heavier than Carry 14. |
| Explain an exclusion | Flex 16 costs ₹61,000 per laptop. Four total ₹244,000, exceeding the order budget by ₹4,000. |
| Revise to five units | No model qualifies at ₹240,000. Carry 14 has only four in stock. The buyer can return to four units under the existing cap, or raise the **whole-order** cap by ₹20,000 to afford five Ledger 16 units. |
| Accept the new cap | Five Ledger 16 units cost **₹260,000**, exactly the new inclusive cap. After selection and confirmation, revision 2 records that order. Revision 1 still shows four Carry 14 units for ₹234,000. |

These results can be reproduced from the six synthetic catalog records. The prototype quotes one SKU per revision in INR. [Catalog fixture](../data/catalog.json)

## What makes a quote reliable

```mermaid
sequenceDiagram
    participant B as Buyer
    participant A as Flask on Vercel
    participant P as PostgreSQL
    B->>A: Select a recommended SKU
    A->>P: Check brief and product versions, save preview
    A-->>B: Preview with quantity and payable total
    B->>A: Confirm preview
    A->>P: Lock buyer session and check issue receipt
    alt Preview already issued
        P-->>A: Existing revision
    else New confirmation
        A->>P: Recheck stock, specs, price and brief
        A->>P: Commit quote snapshot and receipt together
    end
    A-->>B: Issued revision
    B->>A: Download a revision
    A->>P: Read this buyer's saved snapshot
    A-->>B: Itemized HTML with A4 print styling
```

| Stored records | Responsibility |
|---|---|
| `products`, `catalog_meta` | Hold product facts, prices, stock and catalog generation. The first production request creates and seeds an empty catalog under a database lock. |
| `sessions` | Hold the quote family, buyer brief, current preview, language mode, catalog generation, state version and turn sequence. PostgreSQL advisory locks serialize conflicting work for the same buyer. |
| `quotes`, `receipts` | A snapshot freezes the requirements, selected product facts, fit explanations, quantities, prices, issue time, expiry and terms. A unique preview ID prevents duplicate issuance. Reusing a request ID for a different preview returns a conflict. |
| `events` | Record workflow events such as result counts, quote issuance, interpreter mode and elapsed time. The browser keeps up to 40 conversation messages in tab-scoped session storage. |

A stale edit or preview returns HTTP 409 and requires the buyer to review current data. A failed database transaction rolls back. The app fetches a quote by the requesting session and revision, then renders the saved snapshot. The document includes its seven-day validity and states that issuing a quote leaves inventory unreserved. [Storage operations and schema](../storage.py) · [Cloud transaction implementation](../cloud_store.py) · [Quotation template](../templates/quotation.html)

## HTTP surface

| Endpoint | Action |
|---|---|
| `GET /api/state` | Open or restore the cookie-scoped buyer session and return the current workspace. |
| `POST /api/turn` | Interpret free text, including a clarification, comparison, selection or explicit confirmation. |
| `POST /api/brief` · `POST /api/alternative` | Validate a manual edit or apply a currently feasible alternative chosen by the buyer. |
| `POST /api/select` · `POST /api/issue` | Bind a preview to the current SKU and versions, then confirm it using a request ID. |
| `GET /api/quotes/{revision}/view` · `/download` | Return the buyer's saved quotation as inline or downloadable HTML. The browser's print action produces a PDF. |

The session uses an opaque HTTP-only cookie. API responses request private, uncached delivery. Quote retrieval checks ownership on the server, and the Gemini key stays in the hosted backend. [HTTP handlers](../app.py)
