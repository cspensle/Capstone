# Validation and AI use

## Current method and sources

The app compares Microsoft's observed closing price with the FCFF DCF estimate from the Project 1 model. The price shock equals DCF value divided by market price, minus one. The market-holds scenario has zero repricing. Apply the DCF shock once to Microsoft alone and once to Microsoft, Alphabet, NVIDIA, and Apple together. Use issuer-level common-stock weights from archived SEC fund schedules. Hold other security prices flat. The price reference, WACC inputs, and holdings have separate dates. [Data inventory](../data/README.md) · [Saved app run](../output/app-baseline.json)

The existing Project 2 market data and optimizer code support the mandate checks. The frozen allocations isolate the relationship between exposure and the valuation shock. Earlier checks tested both endpoints of the 6% portfolio range, a two-point return haircut and trading costs, a chronological holdout, and the 9% experiment. Preserve the standing 6% floor and experimental 9% floor as distinct comparisons. [Portfolio validation](../output/portfolio-validation.json)

The primary comparison subtracts the 6% portfolio's issuer weight or signed portfolio impact from the corresponding 9% value. Using unrounded holdings, four-company exposure rises by 8.66 percentage points. Multiplying that exposure change by the common −50.06% shock gives −4.33 percentage points of additional impact. The same check for Microsoft alone gives −0.93 percentage points using unrounded inputs. The market-holds difference is zero. The approved DCF input can change the shock and the losses. Exposure stays fixed until ETF weights or holdings change. The tests measure a one-time price move. Long-term retirement success, contagion, and upside participation remain unmeasured. [Executed app baseline](../output/app-baseline.json)

## Disclosure review and validation

The AI component is `ai_evidence.py`, function `request_purdue_review`. The app asks the model to classify evidence as supporting the DCF, supporting stronger assumptions, mixed, or insufficient. A structured finding gives an exact source passage, driver, and direction. The guard checks schema, verifies the quoted text against the selected passage, and checks the driver on curated entries. A matching quote establishes that the text is present. The approval step checks whether the interpretation merits a change.

AI Risk opens the earnings review from the DCF value. A verified finding may propose a fiscal year and signed percentage-point change. Python previews the resulting DCF automatically. Applying it to the portfolio requires approval and a rationale. The screen refreshes the completed MSFT close and labels the dated backup if refresh is unavailable. Saved December 8 results use the frozen reference. Cash capex and finance-lease additions remain on the original Project 1 path. The download preserves the exact prompts, raw response, model, route, guard decision, and approved change. Purdue configuration reads variable names from the environment. [AI integration](../ai_evidence.py) · [App approval workflow](../app.py)

For example, an earnings release could report stronger Azure growth alongside margin pressure from infrastructure spending. The review can identify evidence in both directions. A segment growth figure requires judgment before it can inform a consolidated revenue assumption. A reviewer can retain the original inputs. Analyst targets supply context only.

## Executed checks

The baseline reproduces $238.17 per share and the same 6% and 9% exposure and loss values as the earlier price-gap illustration. The reverse DCF solves for a parallel change to the growth path at the frozen reference price and reports whether the resulting linked forecast passes the workbench checks. Automated app tests use synthetic responses to reject a fabricated quote, verify that an approved revenue input updates the DCF and stress, and withhold portfolio results when a required holding is removed. [Baseline output](../output/app-baseline.json) · [App tests](../tests/test_capstone_app.py)

An isolated local copy installed from the dependency file into a new Python 3.14 environment and regenerated the baseline JSON byte for byte. The Portfolio Studio integration passed ten tests in that environment, including the opening view, allocation amount, and optimizer controls. The local Streamlit server responded to its health check. Repeat the installation and reproduction from the final published GitHub commit before submission.

## AI-use record and remaining evidence

On December 9, 2026, OpenAI Codex helped locate sources, prepare and verify holding calculations, implement the app, and draft technical documentation. The workspace did not expose a model version in this record. The synthetic app fixtures document software behavior. A live Purdue response, a second independent system response, and an actual challenged or corrected result are needed for the AI comparison. The independent source review and the AI-off prediction, commit, run and decision reconciliation each require their own evidence.

The original Project 1 multi-driver DCF cases and the earlier capstone shared-spending stress are retained as references. [Original DCF cases](../data/microsoft-valuation-cases.json) · [Shared-spending experiment](../output/shared-spending-stress.json)

On December 9, the request “ok I like this approach, update everything and ill begin making the app prompt” approved the concentration framing. OpenAI Codex updated the working documents and added the signed 9%-minus-6% comparison to the baseline and approved-rerun output. Verification regenerated the saved baseline and passed all ten tests, including a check that an approved revenue change moves the modeled loss while the saved holdings stay fixed. The committee judgments remain open.

## My prediction before the five-year revenue growth experiment

I chose 17.8% because that was the revenue growth rate Microsoft reported for FY2026. I’m curious what happens to the valuation if that growth continues and AI stays at max capacity for the next five years. I expect the valuation to change, but by how much? I think the DCF will come a lot closer to Microsoft’s closing price and still fall short. My guess is around $400 per share.

I think the stress loss will be much less noticeable in both the 6% and 9% target portfolios. In that case, my vote is for the 9% portfolio. My thinking is that AI keeps going at its current pace. I’m not predicting a boom, either. That differs from my view in Project 1, where I thought growth was at its peak and would slow because of policy and spending that revenue wouldn’t cover.

**Experiment setup.** The original FY2027–FY2031 revenue growth rates are 15%, 13%, 12%, 11%, and 10%. The experiment uses 17.8% in each year and compares both valuations with the December 8 close of $476.88. AI capacity is part of my reasoning. The model input is Microsoft’s consolidated revenue growth.

**Editing note.** I supplied the prediction, the $400 estimate, and the vote for the 9% portfolio. Codex edited the wording for grammar and saved it before the experiment.
