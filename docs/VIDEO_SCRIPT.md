# Fieldwork Supply · The fifth laptop

**Growathon 2026 · Problem 3, AI Sales Assistant · Detailed recording script**

Allow about **5 minutes 25 seconds** for this take, including clicks and reading time. The timestamps are rehearsal cues. Read the blockquotes aloud and follow the screen directions between them. The two boxed messages are the exact text to paste.

## Before the first frame

1. Open the [deployed laptop catalog](https://fieldwork-supply-growathon.vercel.app/#catalog) in a fresh private window. Search **Carry 14**. Frame the product name, **₹58,500** and **4 in stock** together. Start the recording there.
2. Keep that same window open as you move through the app. A quotation opens in a second tab. Return to the original **Workspace** tab to continue the conversation.
3. Have the two buyer messages below ready to paste. Leave the budget wording in the first message exactly as written so the audience sees Fieldwork ask what it means. For the technical explanation in scene 7, have the [architecture diagram](ARCHITECTURE.md#production-components) open in a separate tab.

## 1 · 0:00–0:34 · The question from Finance

**Show** the Carry 14 card. Point first at the price and then at the stock count. Hold the card steady for the question.

> This laptop costs fifty-eight thousand five hundred rupees. There are four in stock. I’ve budgeted for four people in Accounts, and my manager asks, “Can we make that five?” Before I ask Finance for more money, I need to know what we can actually buy.
>
> I built Fieldwork Supply for Growathon’s AI Sales Assistant challenge. Let me show you the quote I’d take back to my manager.

## 2 · 0:34–1:16 · Let the buyer leave something out

**Click** **Workspace**. Paste this into **Message the sales assistant** and press **Send**.

```text
We need four laptops for the Accounts team. Budget ₹2.4 lakh. At least 16 GB RAM and a 512 GB SSD minimum. We'd prefer each to weigh at most 1.5 kg.
```

> I’ll start with the original request. Everyone needs at least sixteen gigabytes of memory and a 512-gigabyte SSD. They take their laptops home, so they’d prefer something light. And the budget is two lakh forty thousand rupees.

**Pause** when the question appears. Leave **Whole order** and **Per laptop** visible long enough to read both. Click **Whole order** on the final words.

> Here’s the detail I left out. Is that amount for one laptop or for the whole team? If Fieldwork guesses wrong, every price comparison after this is misleading. That’s the budget for the **whole order**.

## 3 · 1:16–2:07 · Explain why the cheaper laptop ranks second

**Show** **Recommended laptops** and the **First for your preferences** label on Carry 14. Open **Compare eligible models**. Point to **Order total**, then **Weight**.

> Two models qualify. Four Ledger laptops cost two lakh eight thousand rupees. Four Carry laptops cost two lakh thirty-four thousand. Both meet the memory and storage requirements. Why is Carry first? Look at the weight. Each Carry is 320 grams lighter. That matters to a team taking a laptop home every evening.

**Open** **Why 4 models were excluded**. Point to **Flex 16**. Pause on its budget reason. Return to the Carry product card and click **Select Carry 14**.

> Here’s one I might have picked by eye. The Flex is light enough, and the supplier has six. But four would cost two lakh forty-four thousand rupees. It misses our budget by four thousand. Of the two that fit, I’ll choose the lighter Carry.

## 4 · 2:07–2:45 · Give the buyer something they can use

**Show** the quantity, unit price and order total in **Quote preview**. Click **Issue quotation**, then **View quotation**. In the new tab, move from **Prepared for** to **Total payable**, then down to **Fit for this order**.

> This is what I can hand to Finance. It’s made out to Accounts. It names the model, lists the quantity and shows the price for each laptop. The total payable is two lakh thirty-four thousand rupees. That leaves six thousand in the approved budget.
>
> The quote also records why the product fits and when the offer expires. It’s valid for seven days. I can print this document or save it as a PDF.

## 5 · 2:45–3:38 · Change one thing and watch what survives

**Return** to the original workspace. Paste the message and press **Send**.

```text
Actually, five people need one. Same budget.
```

> Now for my manager’s question. I’ll change just the headcount. Watch what happens to the budget, the memory and the storage.

**Point** to the updated **Buying brief** and let **No exact match** sit on screen for two seconds. Open **Why 6 models were excluded** and point to **Carry 14**. Then move to **Changes that would work**.

> Fieldwork has kept the requirements and changed the quantity to five. The Carry falls out because the supplier has only four. The Ledger has eight in stock, but five at fifty-two thousand each comes to two lakh sixty thousand. There’s enough stock for that order. There isn’t enough budget.
>
> Now I have a decision I can take to my manager. Keep the budget and equip four people, or keep all five and raise the cap.

## 6 · 3:38–4:15 · Put the revised offer next to the original

**Click** the option beginning **Raise the order budget by ₹20,000**, then **Select Ledger 16**. Pause on the five-unit preview. Click **Issue quotation**, then **Quote history**. Point first to revision 1 and then to revision 2.

> We need all five laptops, so I’ll price the second option. I’m choosing the higher cap myself. Here’s the new preview. Five Ledger laptops, two lakh sixty thousand rupees. I’ll issue it.
>
> Now both quotes are in the history. The first still shows four Carry laptops at the original price. The second shows five Ledgers. If my manager asks what changed, I can open either document and show the exact offer.

## 7 · 4:15–4:56 · Explain the agent in one pass

**Switch** to the architecture diagram. Trace **Language adapter → Gemini API**, then point to **Matching and pricing rules** and **Neon PostgreSQL**. Return to **Quote history** after the last sentence.

> Here’s how the agent made that decision. When I said “five people, same budget,” Gemini helped the app interpret which part of the buying brief had changed. The Python service on Vercel then checked each model against stock, specifications and the budget. It calculated the prices from the catalog.
>
> When I clicked Issue, the service checked the selected product again and saved that quote in Neon PostgreSQL. That’s why I can reopen the first offer even after changing the order.

*If the workspace reports a fallback during this take, use this sentence in place of the Gemini sentence:* “On this run the built-in language rules picked up the change to five people. The app can also use Gemini to interpret a buyer’s message.”

## 8 · 4:56–5:25 · Answer the question you opened with

**Finish** on revision 2. Point to **₹26,000 more overall** under **Since revision 1**. Pause. Then point to the **₹260,000** total. Keep the cursor still for the final sentence.

> The new quote is twenty-six thousand rupees higher than the first. But we already had six thousand left in the budget. So here’s what I’d actually say to Finance.
>
> “Please approve another **twenty thousand rupees**. That equips all five people with the memory and storage they need. The laptops are slightly heavier. Here’s the revised quote.”

## Figures to keep beside the screen

| If the screen shows | What the figure means |
|---|---|
| ₹208,000 and ₹234,000 | Four Ledgers versus four Carrys. Either fits the original ₹240,000 cap. |
| 1,360 g and 1,680 g | Carry and Ledger respectively. Carry meets the preferred maximum of 1,500 g. Ledger still meets the mandatory specifications. |
| ₹26,000 more overall | Increase from the **original quote** of ₹234,000 to the **revised quote** of ₹260,000. |
| Raise the order budget by ₹20,000 | Increase from the **approved cap** of ₹240,000 to the **revised quote** of ₹260,000. This is the amount to request from Finance. |

**If a judge asks about the catalog or fulfilment after the demo**, the prototype uses six sample catalog records and quotes one model per revision. A confirmed quotation captures stock at the time of issue. Purchasing and stock reservation would be separate steps.
