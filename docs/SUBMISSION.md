# Growathon 2026 submission checklist

| Form item | Submission material |
|---|---|
| Assigned use case | **3. AI Sales Assistant** |
| Project name | **Fieldwork Supply** |
| Working implementation | [Public Vercel app](https://fieldwork-supply-growathon.vercel.app) |
| Source and attribution | [Public GitHub repository](https://github.com/Immortal-CyberGuy/fieldwork-supply-growathon) |
| Implementation explanation | [Architecture and request flow](ARCHITECTURE.md) |
| Demo video link | **Pending participant recording and upload.** Use the [timed script and screen cues](VIDEO_SCRIPT.md). |

### Short project description for the form

Fieldwork Supply helps a team buyer turn a laptop request into a quotation. It clarifies whether a budget is per device or for the whole order, then checks stock, specifications and prices. When nothing fits, it calculates feasible changes and lets the buyer decide. Selecting a model produces an itemized, downloadable quotation. The Vercel-hosted app uses Gemini for language understanding, Python for matching and pricing, and Neon PostgreSQL for buyer sessions and quote revisions.

### Evidence to show the judges

| Criterion | Moment to demonstrate |
|---|---|
| Originality | Increasing the order from four to five makes every existing option fail. Show how the assistant computes the exact ₹20,000 increase that makes five Ledger 16 laptops feasible. |
| Problem relevance | Show the question about the ₹2.4 lakh budget. Interpreting it per laptop would give different advice from interpreting it for the whole team. |
| AI agent capabilities | Change only the quantity in ordinary language. Check that the buyer's RAM, SSD and budget requirements survive the edit. |
| Technical implementation | Compare the two quotes. Revision 1 stays at four Carry 14 units for ₹234,000. Revision 2 records five Ledger 16 units for ₹260,000. |
| Practical application | Open the personalized quotation and point out the buyer, SKU, quantity, final unit price, payable total and validity. |

### Participant actions

- [ ] Record the screen demonstration in your own voice, showing the problem, agent workflow, recommendations and issued quote. The suggested timing is a production choice.
- [ ] Upload your finished video to Google Drive or YouTube. Set access to **Anyone with the link can view** and check playback while signed out. The PDF specifically names Google Drive.
- [ ] Verify the repository and app links while signed out. Review the attribution in the [README](../README.md) and be ready to explain the implementation and its limits.
- [ ] Paste the repository, final video link and project description into the **official Google Form**. Submit **before 6:00 PM IST on 24 December 2026** and retain the confirmation.
