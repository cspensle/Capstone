# Validation and AI use

## Current method and sources

The app compares Microsoft's observed closing price with the FCFF DCF estimate from the Project 1 model. The price shock equals DCF value divided by market price, minus one. The market-holds scenario has zero repricing. I apply the DCF shock once to Microsoft alone and once to Microsoft, Alphabet, NVIDIA, and Apple together. I use issuer-level common-stock weights from archived SEC fund schedules and hold other security prices flat. The price reference, WACC inputs, and holdings have separate dates. [Data inventory](../data/README.md) · [Saved app run](../output/app-baseline.json)

The existing Project 2 market data and optimizer code support the mandate checks. The frozen allocations isolate the relationship between exposure and the valuation shock. Earlier checks tested both endpoints of the 6% portfolio range, a two-point return haircut and trading costs, a chronological holdout, and the 9% experiment. I compare each portfolio with its own return floor. [Portfolio validation](../output/portfolio-validation.json)

The primary comparison subtracts the 6% portfolio's issuer weight or signed portfolio impact from the corresponding 9% value. Using unrounded holdings, four-company exposure rises by 8.66 percentage points. Multiplying that exposure change by the common −50.06% shock gives −4.33 percentage points of additional impact. The same check for Microsoft alone gives −0.93 percentage points using unrounded inputs. The market-holds difference is zero. The approved DCF input can change the shock and the losses. Exposure stays fixed until ETF weights or holdings change. The tests measure a one-time price move. Long-term retirement success, contagion, and upside participation remain unmeasured. [Executed app baseline](../output/app-baseline.json)

## Disclosure review and validation

The AI component is `ai_evidence.py`, function `request_purdue_review`. The app asks the model to classify evidence as supporting the DCF, supporting stronger assumptions, mixed, or insufficient. A structured finding gives an exact source passage, driver, and direction. The guard checks schema, verifies the quoted text against the selected passage, and checks the driver on curated entries. A matching quote establishes that the text is present. The approval step checks whether the interpretation merits a change.

AI Risk opens the earnings review from the DCF value. A verified finding may propose a fiscal year and signed percentage-point change. Python previews the resulting DCF automatically. Applying it to the portfolio requires approval and a rationale. The screen refreshes the completed MSFT close and labels the dated backup if refresh is unavailable. Saved December 8 results use the frozen reference. Cash capex and finance-lease additions remain on the original Project 1 path. The download preserves the exact prompts, raw response, model, route, guard decision, and approved change. Purdue configuration reads variable names from the environment. [AI integration](../ai_evidence.py) · [App approval workflow](../app.py)

For example, an earnings release could report stronger Azure growth alongside margin pressure from infrastructure spending. The review can identify evidence in both directions. A segment growth figure requires judgment before it can inform a consolidated revenue assumption. I can retain the original inputs. Analyst targets supply context only.

## Executed checks

The baseline reproduces $238.17 per share and the same 6% and 9% exposure and loss values as the earlier price-gap illustration. The reverse DCF solves for a parallel change to the growth path at the frozen reference price and reports whether the resulting linked forecast passes the workbench checks. Automated app tests use synthetic responses to reject a fabricated quote, verify that an approved revenue input updates the DCF and stress, and withhold portfolio results when a required holding is removed. [Baseline output](../output/app-baseline.json) · [App tests](../tests/test_capstone_app.py)

An isolated local copy installed from the dependency file into a new Python 3.14 environment and regenerated the baseline JSON byte for byte. The Portfolio Studio integration passed ten tests in that environment, including the opening view, allocation amount, and optimizer controls. The local Streamlit server responded to its health check. Repeat the installation and reproduction from the final published GitHub commit before submission.

## AI-use record and remaining evidence

On December 9, 2026, OpenAI Codex helped locate sources, prepare and verify holding calculations, implement the app, and draft technical documentation. The workspace did not expose a model version in this record. The synthetic app fixtures document software behavior. The live Purdue response is documented below. The comparison with a second system and the disposition of the proposed adjustment still require evidence. I uploaded my prediction to GitHub before running the experiment. The prediction and result appear below. The commit link and my independent source check are still missing from this record.

The original Project 1 multi-driver DCF cases and the earlier capstone shared-spending stress are retained as references. [Original DCF cases](../data/microsoft-valuation-cases.json) · [Shared-spending experiment](../output/shared-spending-stress.json)

On December 9, the request “ok I like this approach, update everything and ill begin making the app prompt” approved the concentration framing. OpenAI Codex updated the working documents and added the signed 9%-minus-6% comparison to the baseline and approved-rerun output. Verification regenerated the saved baseline and passed all ten tests, including a check that an approved revenue change moves the modeled loss while the saved holdings stay fixed. The five-year experiment below records my allocation decision.

## My prediction before the five-year revenue growth experiment

I chose 17.8% because that was the revenue growth rate Microsoft reported for FY2026. I’m curious what happens to the valuation if that growth continues and AI stays at max capacity for the next five years. I expect the valuation to change, but by how much? I think the DCF will come a lot closer to Microsoft’s closing price and still fall short. My guess is around $400 per share.

I think the stress loss will be much less noticeable in both the 6% and 9% target portfolios. In that case, my vote is for the 9% portfolio. My thinking is that AI keeps going at its current pace. I’m not predicting a boom, either. That differs from my view in Project 1, where I thought growth was at its peak and would slow because of policy and spending that revenue wouldn’t cover.

**Experiment setup.** The original FY2027–FY2031 revenue growth rates are 15%, 13%, 12%, 11%, and 10%. The experiment uses 17.8% in each year and compares both valuations with the December 8 close of $476.88. AI capacity is part of my reasoning. The model input is Microsoft’s consolidated revenue growth.

**Editing note.** I supplied the prediction, the $400 estimate, and the vote for the 9% portfolio. Codex edited the wording for grammar and saved it before the experiment.

## My decision after the five-year growth experiment

I originally picked the 9% portfolio. I expected a DCF value around $400 and smaller stress losses for both portfolios. At 17.8% annual revenue growth for five years, the DCF rose from $238.17 to $323.86, or $76.14 below my estimate. The four-company stress loss fell from 3.17% to 2.03% for the 6% portfolio and from 7.50% to 4.81% for the 9% portfolio.

Revenue grew faster in the model, but capital spending, margin assumptions, the discount rate, and terminal growth followed the original forecast. The additional cash flow narrowed the valuation gap without closing it.

After the test, I chose the 6% portfolio. Even with five years of consistently high growth, the 9% portfolio offered too little additional estimated return for the risk I would take. The 6% portfolio still gives me exposure to potential upside, and it lost less under the four-company stress. The test measured the downside. [Saved experiment](../output/sustained-growth-result.json)


## Purdue review of the FY2027 first-quarter filing

The Purdue GenAI Studio API returned a review from `gpt-oss:120b` on December 10, 2026. The model proposed raising FY2027 consolidated revenue growth from 15% to 19%. It cited quarterly year-over-year growth and a passage attributing Agents and Infra revenue growth to Azure. The quote passed the app’s source check. The filing reports a single quarter, while the proposed assumption covers the full fiscal year. The export contains the proposal and no approved adjustment or revised DCF. [Prompt, source passages, and original response](../output/purdue-disclosure-review.json)

## Disclosure source audit

On December 10, Codex retrieved all five bundled original disclosures and matched every saved quote to its source text. The audit checked the fiscal periods, publication dates, financial amounts, guidance periods, and currency conventions. The FY2026 annual margin excerpt required a context correction because it describes Microsoft Cloud margin. The app now identifies that scope explicitly. The FY2026 Q1 excerpt includes the verified 40% Azure growth passage. The FY2027 Q1 filing remains the source for the 19% consolidated quarterly growth review. [Verification receipts](../data/corporate/disclosure-verification.json)

The link and pasted-excerpt options accept new material at runtime. The saved quote check establishes textual support, while the source date, metric scope, and financial interpretation still require review for each new input.

## Approved Purdue review

I accepted the Purdue proposal based on the FY2026 Q1 Form 10-Q, with the rationale “This matches with the documents information.” The saved run changes FY2027 consolidated revenue growth from 15% to 18%. The DCF rises from $238.17 to $248.14. At the run’s $441.60 reference close, the four-company stress losses are 2.77% for the 6% portfolio and 6.56% for the 9% portfolio. Codex independently reproduced the approved valuation and both stress calculations from the exported inputs. [Approved run, prompt, response, and rationale](../output/purdue-approved-review.json)

This run uses the quarter ending September 2025 as evidence for a FY2027 assumption. It differs from the earlier FY2027 Q1 review that proposed 19%. The approved run documents acceptance of the 18% assumption. A challenged interpretation and comparison with a second AI system require separate evidence.

## My challenge to the AI’s full-year growth proposal

I think the AI made a big jump from one quarter’s reported growth to using that rate as a full-year forecast. I like how it reads the statements and identifies numbers that could affect the DCF. However, this disclosure does not provide sufficient evidence for that full-year growth assumption. The AI is making a prediction, and I cannot rely on AI to predict the market.

I still see value in using this feature to explore how earnings reports, news, and other information could change a DCF as new evidence becomes available. I can then see how a revised valuation changes the modeled impact on my portfolio and consider whether it changes which portfolio I would choose.

I initially accepted the 18% assumption in the app. After reviewing the result and the period it covered, I challenged the move from quarterly reported growth to a full-year assumption. I would treat this approved run as an exploratory scenario. I would need more evidence before adopting 18% as my FY2027 forecast. The source reports FY2026 Q1, the quarter ending September 30, 2025. [Original response and approved scenario](../output/purdue-approved-review.json)

Codex corrected the grammar of my assessment and clarified the distinction between a reported quarterly result and a forecast.

## My recommendation on system use

I approve the app for basic scenario exploration with human review. I think it is well made, and its results depend on human assumptions. I would use it when new information supports quantitative changes that can be measured. It gives me a starting point for a decision, and I use my qualitative outlook to judge whether the assumptions make sense.

The app does a good job of showing the direct effect of an assumed price change on my portfolio. It helps me explore what the portfolio could look like if AI expectations disappoint. A bubble popping could also affect other holdings and investor behavior, so the modeled impact captures only part of that possibility. I see the app as a useful exploration, with human review guiding the final decision.

Codex corrected the grammar of my assessment and recorded approval for scenario exploration with human review.

## My allocation reversal condition

I would reconsider the 9% portfolio if updated earnings and valuation evidence reduced its modeled downside enough that I considered the additional estimated return worth the added concentration.
