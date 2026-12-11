**AI use:** I used OpenAI Codex for project setup, research assistance, and the initial stress calculation. I own the analysis and final decisions.

**Education only. This material does not constitute investment advice.**

# Portfolio Studio — Capstone

**Is the additional tech concentration in the 9% target portfolio acceptable for a retirement strategy?** The standing 6% and experimental 9% return floors produce different ETF allocations. Looking through the ETFs, Microsoft, Alphabet, NVIDIA, and Apple together account for **6.32%** of the first allocation and **14.98%** of the second. Moving to the higher target adds **8.66 percentage points** of exposure. [Saved comparison](output/app-baseline.json)

Project 1 supplies a downside scenario in which AI investment continues but its cash payoff disappoints. If Microsoft falls from the December 8 reference price to the Project 1 base DCF value, the one-time portfolio losses are **0.68% and 1.60%**. Applying the same percentage decline to all four companies gives losses of **3.17% and 7.50%**, or **4.33 percentage points more downside** at the higher target. The market-holds reference has zero price impact. The test measures the immediate effect on the holdings. Measuring upside capture or the probability of reaching a retirement goal would require additional scenarios and a time horizon. [Method and limits](docs/decision-memo.md)

## Run locally

From the capstone directory with Python 3.12 or later:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

**Your portfolio** opens with the saved 6% allocation, the Project 2 allocation sliders, dollar chart, optimizer, and mandate checks. **Equal weight** and **80 / 20 benchmark** retain the fixed allocations. AI Risk also shows the stress on the editable allocation.

**AI Risk** refreshes the latest completed MSFT close and displays the date and source status. A dated December 9 close is available offline. The published December 8 baseline below remains reproducible. The screen compares concentration, downside and mandate results for both targets. Click the DCF value to open the valuation review. Paste a public news or earnings URL to retrieve readable text through Jina Reader, select a bundled disclosure, or paste an excerpt. A sourced numerical AI proposal previews the rerun automatically. Approve or edit the adjustment to apply it to both portfolios. Download the run evidence from AI Risk.

For a live Purdue review, set `PURDUE_GENAI_API_KEY` and `PURDUE_GENAI_MODEL` in your terminal environment before starting Streamlit. The official API base is the default. The optional `PURDUE_GENAI_BASE_URL` is shown in the blank `.env.example`. Use **Paste an AI response** when the API is unavailable. The review tab displays the exact system and user prompts. [Purdue API documentation](https://docs.rcac.purdue.edu/services/genai/api/)

## Check the result

```sh
python capstone_model.py
python -m unittest discover -s tests -v
```

The [executed app baseline](output/app-baseline.json) uses the December 8, 2026 reference close, the frozen Project 1 DCF inputs, and the saved 6% and 9% portfolios. The quote date and the DCF input dates differ. The percentages are isolated repricing impacts, holding the other securities flat. The growth implied by the market price is a sensitivity calculation that varies the five annual growth inputs together.

| Files | Purpose |
|---|---|
| `app.py` and `ai_evidence.py` | Review a disclosure, check the AI output, approve an input, and export evidence |
| `portfolio_studio.py` | Reuse the Project 2 allocation interface, controls, chart, and mandate checks |
| `capstone_model.py`, `workbench.py`, `proforma.py`, `dcf.py` | Reuse the Project 1 forecast, calculate the DCF and growth sensitivity, and apply ETF look-through |
| [Data and source receipts](data/README.md) | Microsoft disclosures, market quote, ETF filing archives, and saved Project 2 allocations |
| [Decision memo](docs/decision-memo.md) and [validation record](docs/validation-and-ai-use.md) | Current analysis and demonstration evidence |
| [Submission checklist](docs/submission-checklist.md) | Clean clone, reproducibility, source checks, and final package |

The earlier stress calculations remain available as archived evidence. [Historical portfolio validation](output/portfolio-validation.json) · [Earlier shared-spending experiment](output/shared-spending-stress.json) · [Official capstone brief](https://raw.githubusercontent.com/CinderZhang/FIN43900-Fall2026/main/projects/capstone-integrated-financial-analysis-system.md)
