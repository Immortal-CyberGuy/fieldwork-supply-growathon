# Fieldwork Supply — Growathon 2026 submission

**Problem 3 · AI Sales Assistant**

Submit through the official Google Form **before 6:00 PM IST on 24 December 2026**.

[Form answers](#form-answers) · [Recording setup](#recording-setup) · [Video script](#video-script) · [Final checklist](#final-checklist)

## Form answers

| Field | Use this |
|---|---|
| Project | Fieldwork Supply |
| Use case | 3. AI Sales Assistant |
| Live prototype | [https://fieldwork-supply-growathon.vercel.app](https://fieldwork-supply-growathon.vercel.app) |
| Source code | [https://github.com/Immortal-CyberGuy/fieldwork-supply-growathon](https://github.com/Immortal-CyberGuy/fieldwork-supply-growathon) |
| Project PDF | [Download Fieldwork-Supply.pdf](https://github.com/Immortal-CyberGuy/fieldwork-supply-growathon/raw/refs/heads/main/docs/Fieldwork-Supply.pdf) |
| Technical explanation | [Architecture and request flow](https://github.com/Immortal-CyberGuy/fieldwork-supply-growathon/blob/main/docs/ARCHITECTURE.md) |
| Demonstration link | Add the sharing link to your finished recording after checking it while signed out. |

**Project description to paste**

Fieldwork Supply helps a team buyer choose laptops and get a personalised quotation. It clarifies whether the budget covers one device or the whole order, checks stock and specifications, and explains the trade-off between price and weight. When the buyer changes the quantity, it calculates the smallest budget increase that works or how many units fit the existing budget. Gemini interprets the conversation. Python on Vercel checks the catalog and calculates totals. Neon PostgreSQL stores both the original and revised quotes for review, download or printing.

**One-line version for a short field**

Fieldwork Supply turns a laptop request into a priced shortlist and a personalised quote, then recalculates the options when the buyer changes the order.

## Recording setup

The suggested running time is **4 minutes 55 seconds**. The timings include brief pauses. Use the on-screen result as the cue to continue if a response takes longer. Read only the **Say** column.

1. In a fresh private window, open the [laptop catalog](https://fieldwork-supply-growathon.vercel.app/#catalog). Search for **Carry 14**. Leave **₹58,500** and **4 in stock** visible together. Keep this window open for the entire take so both quotes belong to the same buyer.
2. Open the project PDF in another tab. On **page 4**, zoom to the **Production request flow** diagram. Return to the catalog. You will switch to the PDF once, near the end.
3. Record the browser window so the new quotation tabs appear. Hide notifications. At 1080p, use a zoom level that keeps the product cards side by side and the prices readable.
4. In the app, **Office team** fills in message one. Copy message two to the clipboard before recording so you can paste it without switching away.

**Message one · the Office team preset**

If you prefer to type, send the exact text below. The budget is deliberately ambiguous.

```text
We need four laptops for the Accounts team. Budget ₹2.4 lakh. At least 16 GB RAM and a 512 GB SSD minimum. We'd prefer each to weigh at most 1.5 kg.
```

**Message two · the only follow-up**

```text
Actually, five people need one. Same budget.
```

## Video script

### 0:00–0:27 · The fifth laptop

| Time | Show and do | Say |
|---|---|---|
| 0:00 | Start on the filtered **Carry 14** card. Point at **₹58,500**. | This laptop costs fifty-eight thousand five hundred rupees. I’ve budgeted for four. Then my manager asks, “Can we make that five?” |
| 0:11 | Point at **4 in stock**. Hold for a beat. | There are only four in stock. So what should I buy, and how much more should I ask Finance for? |
| 0:21 | Click **Workspace** in the top navigation. | I built Fieldwork Supply for Growathon’s AI Sales Assistant challenge. Let’s find out. |

### 0:27–1:03 · Let the assistant ask a question

| Time | Show and do | Say |
|---|---|---|
| 0:27 | Under **Try a sample brief**, click **Office team**. Show the filled message, then click **Send**. | Here’s the original request from Accounts. Four laptops, at least sixteen gigabytes of RAM and a 512-gigabyte SSD in each. |
| 0:39 | When the reply appears, move to **Buying brief**. Point first at **Required**, then **Preferred**. | People carry these home. A lighter laptop would be nice. Memory and storage are requirements. Fieldwork has picked up the difference. |
| 0:51 | Move back to the budget question. Leave **Per laptop** and **Whole order** visible. Click **Whole order** on the final words. | I said two lakh forty thousand rupees. Did I mean per laptop, or for everyone? Fieldwork asks before recommending anything. It’s for the whole order. |

### 1:03–1:46 · Show why Carry comes first

| Time | Show and do | Say |
|---|---|---|
| 1:03 | On **Recommended laptops**, point to **First for your preferences** on Carry 14. Then point to the Ledger price. | Two models qualify. Ledger is cheaper, so why has Fieldwork put Carry first? |
| 1:12 | Scroll down to **Compare eligible models**. Expand it. Trace the **Order total** row, then **Weight**. | Four Ledgers save twenty-six thousand rupees across the order. But each Carry is 320 grams lighter. Only Carry meets our preferred weight. |
| 1:25 | Expand **Why 4 models were excluded** below the table. Point to **Flex 16** and its ₹4,000 overrun. | What about this Flex? It’s light enough and six are available. Four would put us four thousand rupees over budget. |
| 1:36 | Scroll back to the product cards **above** the comparison. Click **Select Carry 14**. | Both shortlisted models fit the budget. For a team that commutes every day, I’ll choose the lighter one. |

### 1:46–2:22 · Issue a quotation for Accounts

| Time | Show and do | Say |
|---|---|---|
| 1:46 | Pause on **Quote preview**. Point to **Quantity**, **Unit price** and **Order total**, then click **Issue quotation**. | Four Carry laptops come to two lakh thirty-four thousand rupees. I’ll confirm the preview. Fieldwork checks stock again as it issues the quote. |
| 1:59 | Click **View quotation**. In the new tab, point to **Prepared for**, **Valid until**, then the model and SKU **L-102**. | This is the document I can send to Finance. It’s made out to Accounts, names the exact model and is valid for seven days. |
| 2:11 | Show **Total payable**. Scroll down just enough to reveal **Buying brief** and **Fit for this order**. Pause on the remaining budget. | Finance can see why this model fits. And remember this number. We still have six thousand rupees left in the budget. |

### 2:22–3:16 · Change only the headcount

| Time | Show and do | Say |
|---|---|---|
| 2:22 | Close only the quotation tab. Scroll up to the workspace message box. Paste message two and click **Send**. | Now my manager wants that fifth laptop. I’ll just say, “Actually, five people need one. Same budget.” |
| 2:33 | On **Buying brief**, trace **Quantity**, **Budget** and **Required**. Show five laptops, ₹240,000 total and the same two specifications. | I didn’t repeat the specifications or the price limit. The assistant kept them and changed the quantity to five. |
| 2:44 | If needed, click **Jump to alternatives**. Hold **No exact match** for two seconds. Expand **Why 6 models were excluded** and point to Carry 14. | Now nothing qualifies. There’s the stock problem we saw at the beginning. Carry has only four available. |
| 2:55 | Find Ledger 16 in the exclusion list. Point at the budget overrun. Scroll back up to **Changes that would work**. | Ledger has enough stock. Five at fifty-two thousand each would cost two lakh sixty thousand. That’s above the approved budget. |
| 3:06 | Point to **Reduce from 5 to 4 laptops** and then **Raise the order budget by ₹20,000**. Leave both visible. | I can stay within budget and equip four people, or I can ask Finance for enough to cover all five. |

### 3:16–3:51 · Let the buyer make the decision

| Time | Show and do | Say |
|---|---|---|
| 3:16 | Click **Raise the order budget by ₹20,000 to ₹260,000 for 5 × Ledger 16.** Show the newly eligible Ledger card. | Everyone needs a laptop. I’ll use the higher figure to prepare a proposal for Finance. Fieldwork only changes the budget after I choose it. |
| 3:29 | Click **Select Ledger 16**. Check **5** and **₹260,000** in the preview. Click **Issue quotation**. | Five Ledger laptops. Same memory, same storage. They’re a little heavier. I’ll issue the revised quote. |
| 3:39 | Click **Quote history**. On **Your quotations**, move from **Revision 1** to **Revision 2**. Let both totals stay visible. | Here’s the original quote for four. And here’s the new one for five. Both are still available if my manager wants to compare them. |

### 3:51–4:25 · Explain what the AI did

| Time | Show and do | Say |
|---|---|---|
| 3:51 | Switch to the PDF tab, page 4. Point to **Browser**, then **Flask on Vercel** in the diagram. | When I said “five people, same budget,” Gemini helped interpret that as a change in quantity. The Python service checked that change against the buying brief. |
| 4:04 | Point at **Rules and pricing**, then **Neon PostgreSQL**. | Python checked all six models and calculated the smallest budget increase that would work. When I confirmed the quote, the app saved a snapshot in Neon PostgreSQL. |
| 4:17 | Return to **Your quotations**. Point to **View quotation** under revision 1. | That’s why I can reopen the exact offer I started with, even after changing the order. |

If the app reports fallback mode on the second message, replace the first sentence at 3:51 with “The built-in language rules picked up my change to five people on this run. The assistant also supports Gemini.”

### 4:25–4:55 · Answer the opening question

| Time | Show and do | Say |
|---|---|---|
| 4:25 | On revision 2, follow **Since revision 1** to **₹26,000 more overall**. Hold for one beat. | The new quote is twenty-six thousand rupees higher. But remember the six thousand we had left? |
| 4:35 | Click **View quotation** on **Revision 2**. In the new tab, keep **Accounts team**, **Ledger 16** and **Total payable** visible. | So here’s what I’d send to Finance. “Could you approve another **twenty thousand rupees**? That covers all five people and keeps the memory and storage we asked for.” |
| 4:50 | Point at **₹260,000 INR**. Stop moving the cursor. Hold for two seconds after the last word. | Here’s the revised quote. |

## Last rehearsal check

| Checkpoint | Expected result |
|---|---|
| First message | Budget question appears. Choose **Whole order**. |
| Four people | Carry 14 at ₹234,000 ranks ahead of Ledger 16 at ₹208,000 because the buyer prefers a laptop weighing at most 1,500 g. |
| Five people | Zero exact matches. Two feasible changes appear. Choose the budget increase to keep all five people. |
| Two comparisons | The **quote** increases by ₹260,000 − ₹234,000 = **₹26,000**. The **approval request** is ₹260,000 − ₹240,000 = **₹20,000**. |
| Final frame | Revision 2 for Accounts, SKU L-101, five units at ₹52,000 each, total ₹260,000. |

The demo uses six sample catalog records. The assistant quotes one model per revision. Issuing a quotation checks availability and leaves inventory unreserved. The buyer can use **Download HTML** or **View quotation → Print or save as PDF** to keep a copy.

## Final checklist

**Prepared and verified on 24 December 2026**

- [x] Public app, repository, architecture, project PDF, description and timed narration.
- [x] Verified the deployed conversation with Gemini, both quotation totals, a page reload, duplicate issue handling and separate buyer sessions.
- [x] Passed 64 backend tests and 15 browser scenarios across Chromium, Firefox and WebKit. The browser suite also ran seven automated accessibility scans.
- [x] Documented third-party tools, AI assistance and sample data in the [README](https://github.com/Immortal-CyberGuy/fieldwork-supply-growathon#attribution).

**Complete before the deadline**

- [ ] Record the demonstration in your own voice. Check that the budget question, both recommendations and the final quotation are legible on playback.
- [ ] Upload the recording to Google Drive. Set **General access → Anyone with the link → Viewer**. Copy the sharing link. The participant instructions also allow YouTube.
- [ ] Open the video link in a signed-out browser, play the start and finish, and check the audio. Use the video link in the demonstration field.
- [ ] Enter your participant details, use case 3, project description, repository, app and video links in the official Google Form. Include the project PDF if the form accepts supporting files.
- [ ] Submit before **6:00 PM IST, 24 December 2026**. Save the confirmation.
