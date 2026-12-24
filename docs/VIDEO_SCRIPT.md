# Recording script · Fieldwork Supply

**Growathon 2026 · Problem 3, AI Sales Assistant · Target runtime 3 minutes**

Open the [live buying workspace](https://fieldwork-supply-growathon.vercel.app) in a fresh private window so the first quote is revision 1. Keep the same window throughout. Paste the three buyer messages below as you reach them. The timings leave room for clicks and short model responses. Only the quoted narration is meant to be spoken.

### 0:00–0:16 · Give the buyer a real decision

**Show** the empty Workspace and the buying brief beside it. Keep the cursor still while introducing the problem.

**Say** “Four people in Accounts need laptops. Their manager needs to know which models fit the whole order and what price to send to Finance. This is Fieldwork Supply, my entry for Growathon’s AI Sales Assistant problem. I’ll play the buyer.”

### 0:16–0:42 · Let the assistant ask the question

**Send** the following message. Leave the clarification on screen long enough to read.

> We need four laptops for the Accounts team. Budget ₹2.4 lakh. At least 16 GB RAM and a 512 GB SSD minimum. We'd prefer each to weigh at most 1.5 kg.

**Say** “I gave it the quantity, two minimum specifications and a weight preference. I left one detail open. Is two lakh forty thousand rupees for each machine or for all four? The assistant asks before it recommends anything.”

**Reply** with the second message and let the shortlist appear.

> For all four together.

### 0:42–1:12 · Make the trade-off visible

**Show** Carry 14 and Ledger 16. Open **Compare eligible models** and point to the order total and weight rows. Then reveal the exclusions and point to Flex 16.

**Say** “Both models meet the memory and storage requirements. Four Carry 14s cost ₹2,34,000 and each weighs 1.36 kilos. Four Ledger 16s save ₹26,000, but each weighs 1.68 kilos. Ledger still qualifies because weight was a preference. Flex 16 looks promising until you multiply its unit price by four. It is ₹4,000 over budget.”

### 1:12–1:36 · Put the personalized quote on screen

**Click** **Select Carry 14**, then **Issue quotation**. Open **View quotation**. Pause on **Prepared for**, the itemized line and **Total payable**. Return to the original Workspace tab.

**Say** “I’ll choose the lighter model. Here is the document I can send to Finance. It names the Accounts team, records their requirements and shows four units at ₹58,500 each. The total is ₹2,34,000, valid for seven days. I can download the quote or print it.”

### 1:36–2:07 · Change the order after the quote

**Send** the third message. Show **No exact match** and the two proposed changes. Pause before choosing either option.

> Actually, five people need one. Same budget.

**Say** “One more person is joining. Carry has only four units in stock. Even the cheaper Ledger now costs ₹2,60,000 for five. The assistant keeps my requirements and gives me a choice. I can stay at four laptops within budget, or keep all five and approve another ₹20,000.”

### 2:07–2:33 · Show who controls the change

**Click** the option to **raise the order budget by ₹20,000**, then **Select Ledger 16** and **Issue quotation**. Open **Quotations**. Place both revisions on screen.

**Say** “The fifth laptop is essential, so I’ll approve the increase. Revision two is five Ledger laptops at ₹52,000 each. Revision one is still here at its original price. The extra budget was ₹20,000. The difference between the two quotes is ₹26,000 because the first order had ₹6,000 left over.”

### 2:33–3:00 · Explain the architecture using the two prices

**Show** the two revisions while explaining the calculation. If using a second tab for the [architecture diagram](ARCHITECTURE.md), return to the revision list for the closing sentence.

**Say** “Gemini interprets the buyer’s words. Python on Vercel checks the catalog, ranks eligible models and calculates the prices in integer paise. When I confirm, the app checks stock and price again and saves the quote in PostgreSQL. This demo uses six sample products. The buyer leaves with a recommendation they can explain and a quotation they can actually use.”

**Presenter’s number cue.** The interface displays ₹234,000 and ₹260,000. In Indian grouping these are ₹2,34,000 and ₹2,60,000. The quote reference and timestamps will be generated for your recording.
