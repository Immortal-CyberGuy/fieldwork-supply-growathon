# Fieldwork Supply · The fifth laptop

**A three-minute screen demo for Growathon 2026, problem 3: AI Sales Assistant**

Before recording, open the [live app](https://fieldwork-supply-growathon.vercel.app/#catalog) in a fresh private window. In **Catalog**, search for **Carry 14** so its unit price and stock are already on screen. Keep the same private window for the whole take. The blockquotes below are your spoken lines. The two code blocks are buyer messages to send.

## 0:00–0:19 · Start with the price tag

**On screen** — Rest the pointer beside the Carry 14’s **₹58,500** unit price. Leave its stock count visible.

> This laptop costs fifty-eight thousand five hundred rupees. I’ve budgeted for four. My manager asks, “Can we make that five?” How much more should I ask Finance for? Let’s price the order in Fieldwork Supply.

## 0:19–0:47 · Give the assistant a real buying brief

**On screen** — Open **Workspace**, paste the request and send it. As you speak, point to the RAM and SSD in the buying brief. When the budget question appears, pause for a beat and click **Whole order**.

```text
We need four laptops for the Accounts team. Budget ₹2.4 lakh. At least 16 GB RAM and a 512 GB SSD minimum. We'd prefer each to weigh at most 1.5 kg.
```

> Accounts needs sixteen gigs of memory and a 512-gig SSD in every laptop. Lighter would be nice because people carry them home. Fieldwork picks up on something I left out. Is two lakh forty thousand rupees for each laptop, or for all four together? For all four.

## 0:47–1:13 · Make a choice the buyer can explain

**On screen** — Hold on **Order comparison**. Open **Compare eligible models** and point to the **Order total** and **Weight** rows. Choose **Select Carry 14** on the last line.

> Both models meet our requirements. Ledger saves the team twenty-six thousand rupees across the order. Carry takes 320 grams out of each person’s bag, every day. Four of the lighter ones still fit my budget, so I’ll choose Carry.

## 1:13–1:38 · Hand Finance an actual quotation

**On screen** — In **Quote preview**, click **Issue quotation**, then **View quotation**. In the new tab, show **Prepared for**, the line item and **Total payable**. Let the total sit on screen before returning to the workspace.

> Here’s what I can send to Finance. It’s made out to Accounts. Four Carry laptops come to two lakh thirty-four thousand rupees, and the quote is valid for seven days. That leaves six thousand rupees in my approved budget.

## 1:38–2:12 · Add the fifth person

**On screen** — Return to the original tab. Send the short correction below. Leave **No exact match** visible for two seconds. Point to the two buttons under **Changes that would work** before clicking either one.

```text
Actually, five people need one. Same budget.
```

> Now my manager wants that fifth laptop. I’ll change just the headcount.

*[Pause for the result.]*

> The catalog has only four Carry laptops. Ledger is the cheapest model with five available that still meets our specs. At fifty-two thousand each, that’s two lakh sixty thousand. Fieldwork gives me a choice. Keep the budget and equip four people, or keep all five and ask Finance for the difference.

## 2:12–2:40 · Show what the agent did and what the buyer decides

**On screen** — Click **Raise the order budget by ₹20,000…**, then **Select Ledger 16** and **Issue quotation**. Open **Quote history**. Point to revision 2, then to the still-visible revision 1. Keep both on screen during the explanation.

> Everyone needs a laptop, so I’ll choose the higher budget and issue the revised quote. Under the hood, Gemini reads the change in headcount. Python checks stock and prices all five from the catalog. Here are both quotes in the history. PostgreSQL keeps the original available alongside the revision.

## 2:40–3:00 · Answer the opening question

**On screen** — On revision 2, point to **₹26,000 more overall**, then to the **₹260,000** total for five Ledger laptops. Hold the frame for a second after the final word.

> The quote went up twenty-six thousand. We already had six thousand left. So here’s my answer for Finance. “Please approve another twenty thousand rupees. That equips all five people. Same memory, same storage, slightly heavier laptops. Here’s the revised quote.”

---

**Rehearsal note.** Emphasize **₹20,000** in the final line. The new quote is ₹260,000 and the approved budget is ₹240,000. The first quote left ₹6,000 unspent. If time runs short, use the visible **Order comparison** summary and skip opening the table. Give the no-match result and the revised quotation time to be read. The [architecture guide](ARCHITECTURE.md) has the diagram for follow-up questions.
