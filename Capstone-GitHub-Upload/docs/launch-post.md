**AI use:** I used OpenAI Codex to help build and document this analysis, and Purdue GenAI Studio to review Microsoft disclosures. The analysis and decisions are mine.

**Education only. This material is not investment advice.**

# How much AI exposure is inside my ETF portfolio?

I wanted to understand what happens when I raise my portfolio’s return target from 6% to 9%. I invest through ETFs, so I do not own only the companies I choose by name. The funds hold companies underneath. My capstone measures how much Microsoft, Alphabet, NVIDIA, and Apple exposure comes with each target, and what a shared decline in those companies could mean for my portfolio.

I built the capstone by connecting two projects I had already completed. Project 1 contains my Microsoft discounted cash flow model. Project 2 contains Portfolio Studio, the ETF allocations, and the investment mandate. In the capstone, the DCF produces a hypothetical downside for Microsoft. I apply that price change to the Microsoft holdings inside each ETF, then widen the test to the four companies together. This lets me see the connection from a company valuation to my own portfolio exposure.

The portfolios differ in the return floor they are built to meet. The 6% allocation has a saved estimated annual return of 7.83%. The 9% allocation reaches a 9% estimate. To do that, it invests more in VOO and less in VXUS. The four companies make up 6.32% of the 6% portfolio and 14.98% of the 9% portfolio. The technology ETF has no allocation in either saved portfolio. Much of the change comes through a broad U.S. stock index fund.

My original Microsoft DCF estimated $238.17 per share. For the saved baseline, I compared that value with a $476.88 closing price from December 8, 2026. The implied decline is about 50%. This is a scenario based on my assumptions about growth, margins, spending, and the discount rate. It is not a prediction that Microsoft will trade at that value. The inputs have different dates, and I disclose that boundary in the app and supporting files.

The first stress applies the decline to Microsoft alone. The second applies the same decline to Microsoft, Alphabet, NVIDIA, and Apple. The four-company test is a common-shock concentration measure. It does not use separate valuations for those other businesses. It holds the rest of the portfolio flat, so it measures the direct impact of those stock moves rather than a full market reaction.

The baseline four-company stress produced estimated one-time losses of about 3.17% for the 6% portfolio and 7.50% for the 9% portfolio. I then tested whether my Microsoft growth assumptions were too conservative. My prediction was that holding revenue growth at 17.8% for five years would bring the DCF near $400 and make me favor the 9% portfolio. The DCF reached $323.86. Under the same four-company stress, losses were about 2.03% and 4.81%. I changed my allocation recommendation to the 6% target because the higher target’s additional estimated return did not justify its larger downside in this test.

The app also reviews Microsoft disclosures with generative AI. It identifies passages relevant to revenue growth or margins and may propose a change to a forecast input. A quote check confirms whether the cited words appear in the selected source. Python then recalculates the valuation. I decide whether the evidence supports changing the assumption and whether to apply the change to the portfolio comparison.

A live Purdue review proposed increasing a full-year revenue growth assumption based on one quarter’s reported result. I challenged that inference. The filing’s quarterly growth figure was real, and the quote matched the source, but one quarter did not give me enough evidence to use that same rate as a full-year forecast. I kept the calculation as an exploratory scenario and would want more evidence before adopting it as my forecast. This is why I use AI to help inspect disclosures while keeping the judgment about the forecast with me.

I recommend keeping the 6% portfolio target. I would reconsider the 9% target if updated earnings and valuation evidence reduced its modeled downside enough that I considered its additional estimated return worth the added concentration. I approve the app for scenario exploration with human review. The app helps me connect measurable changes to portfolio outcomes, while my qualitative outlook helps determine whether those assumptions make sense.

The analysis has limits. It does not estimate how other holdings respond, how investors might sell during a downturn, how quickly prices could recover, or whether either portfolio will meet a retirement goal over time. It also does not measure upside participation. The results show what follows from the assumptions I chose. They help me explore the decision, but they do not make it for me.
