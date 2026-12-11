# Capstone input inventory

The comparison measures the additional tech concentration and one-time downside when the retirement ETF portfolio moves from a 6% to a 9% return floor. Microsoft's observed closing price is the starting point and the Project 1 base DCF value is the illustrative downside endpoint. The market-holds reference has zero price impact. The downside shock equals base DCF value divided by the observed market price, minus one. Apply the shock first to Microsoft alone and then, in a separate test, to Microsoft, Alphabet, NVIDIA, and Apple together. Both Alphabet share classes count toward the same issuer. Other prices and the opening weights are fixed.

The base DCF and closing price need an aligned review date for the final comparison. The [December 8 example](../output/market-price-repricing-example.json) uses the preserved Project 1 valuation to illustrate the calculation. The [earlier shared-spending experiment](../output/shared-spending-stress.json) records a separate method for reference.

## Sources and date convention

| Input | What is preserved |
|---|---|
| ETF portfolio | The unchanged November 23, 2026 [6% run](project-2-floor-06.json) and [9% run](project-2-floor-09.json), with the six-fund [price data and source receipts](market/README.md). |
| ETF look-through | [Four-company exposure](holdings/four-company-exposure.json) with SEC position counts, security values, issuer weights, and portfolio exposure. [Filing receipts](holdings/source-receipts.json) preserve public availability dates, file hashes, and direct SEC links. The original filing XML is preserved losslessly in [compressed archives](holdings/raw/). |
| Microsoft operating model | [Project 1 base assumptions and executed value](corporate/project-1-base-inputs.json). The opening balances are FY2026. The model carries its dated WACC, terminal growth, forecast units, and source-file hashes. The original [Project 1 scenarios](microsoft-valuation-cases.json) remain historical reference cases. Their cash capex differs between cases. |
| Market reference | [December 8 reference close](corporate/market-price-reference.json), with the quote source and the boundary on comparability to the model date. |
| Evidence for valuation review | [Dated Microsoft disclosures](corporate/microsoft-disclosure-evidence.json) with exact phrases, locators, amount definitions, and context. The October 28 filing provides additional evidence about revenue growth and margin mix. The older Project 1 DCF is still the model starting point. |
| Investor behavior context | [Historical AI-related market episode](investor-response-evidence.json) with ETF price moves, official market commentary, and the distinction between prices and investor flows. |

This is a December 9 retrospective exposure comparison using frozen Project 2 allocation weights. The VOO, BND, VB, and VO schedules describe September 30 positions and were filed November 27, after the November 23 allocation date. The available filed VGT and VXUS schedules describe August 31 and July 31, respectively. VGT has a zero allocation in both saved portfolios. Exposure is therefore a mixed-snapshot estimate with each source date disclosed.

## Reproduce the holdings evidence

From the capstone project directory, run:

```sh
python3 data/holdings/build_snapshot.py
```

The script verifies each archived filing hash, validates the SEC series, scans the complete position lists, checks matched market values against reported net-asset weights, and recalculates both portfolios. Zero weights in the new dataset reflect a complete-file check for the scoped common shares. Derivatives, bonds, and correlated movements in other securities are outside the common-stock shock. The older [Microsoft-only input](microsoft-equity-weights.json) remains with the original reproductions for auditability.

| Return floor | Microsoft | Alphabet | NVIDIA | Apple | Four companies |
|---|---:|---:|---:|---:|---:|
| 6% | 1.35% | 1.29% | 1.96% | 1.72% | 6.32% |
| 9% | 3.20% | 3.06% | 4.64% | 4.08% | 14.98% |

For a 100% Microsoft benchmark, both stress levels have 100% stressed exposure. It is a concentration benchmark outside the ETF mandate.

## Outside context for the Microsoft valuation

On December 9, 2026, the S&P Global analyst consensus reported by Stock Analysis implied Microsoft revenue growth of **19.35% in FY2027** and **20.80% in FY2028**. Project 1 assumed **15% and 13%**. This comparison identifies an operating assumption where the views differ. Morgan Stanley analyst Adam Wood's **$650** 12-month target, dated November 19, is a separate forward-looking opinion. The model uses the December 8 close and the Project 1 DCF for its price endpoints. Analyst estimates are dated context, and the linked pages update over time. [Microsoft consensus](https://stockanalysis.com/stocks/msft/forecast/) · [Morgan Stanley target as reported by TipRanks](https://www.tipranks.com/stocks/msft/forecast) · [Frozen Project 1 assumptions](corporate/project-1-base-inputs.json)

## Evidence checks carried forward from Project 2

- **Data and reproducibility.** The prices, receipts, holdings schedules, source dates, and exact optimizer inputs travel with the result. The portfolio and holdings computations can be rerun independently. The [portfolio validation output](../output/portfolio-validation.json) preserves the earlier range checks, cost and return cushions, and chronological holdout.
- **Financial interpretation.** The standing 6% mandate and the experimental 9% floor remain separate. The source packet distinguishes cash payments from finance-lease additions, consolidated margin from Cloud margin, and observed price moves from investor flows. The prior 2.00% DFII10 level is outside this design.
- **Submission and ownership.** The [submission checklist](../docs/submission-checklist.md) covers the final clean clone, accessible links, matching Brightspace files, two independent AI outputs, the independent source check, and the locked experiment. The data package records source evidence and reproducible calculations.
