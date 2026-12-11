**AI use:** I used OpenAI Codex to help calculate and document the initial exposure scenario. I own the analysis and final decisions.

**Education only. This material does not constitute investment advice.**

# Committee memo — AI expectations and ETF concentration

## Decision and evidence

**I recommend keeping the 6% return target for my retirement portfolio.** The standing allocation targets at least 6% estimated annual return. The experimental allocation raises that floor to 9%. In the saved optimizer runs, the estimated return rises from 7.83% to 9.00%, a gain of 1.17 percentage points. VOO rises from 23.39% to 55.41% as VXUS falls from 36.61% to 4.59%. The dedicated technology ETF has zero weight in both. The additional exposure comes through the broad U.S. index fund. [6% allocation](../data/project-2-floor-06.json) · [9% allocation](../data/project-2-floor-09.json)

My cash-flow model asks how much cash Microsoft can generate after paying for AI infrastructure. Project 1 assumes revenue growth fades from 15% to 10% over five years and values a share at $238.17. The stress asks what happens **if** the market reprices Microsoft from the December 8, 2026 reference close of $476.88 to that value, a decline of 50.06%. Growth, margins, reinvestment, discount rates, and terminal growth all contribute to the valuation. The June financials, September discount-rate inputs, and December close make this an illustrative comparison. Analyst growth estimates and price targets provide outside context. [Project 1 inputs](../data/corporate/project-1-base-inputs.json) · [Market close](../data/corporate/market-price-reference.json) · [Dated analyst comparison](../data/README.md#outside-context-for-the-microsoft-valuation)

| Return floor | Microsoft equity exposure | Four-company exposure | Market holds | Microsoft reprices | All four reprice |
|---|---:|---:|---:|---:|---:|
| 6% standing mandate | 1.35% | 6.32% | 0.00 pp | −0.68 pp | −3.17 pp |
| 9% experiment | 3.20% | 14.98% | 0.00 pp | −1.60 pp | −7.50 pp |

The higher target adds **8.66 percentage points of four-company exposure** and **4.33 percentage points of loss** under the common decline. On a $10,000 starting portfolio, the four-company losses are about **$317 versus $750**. Microsoft alone accounts for about **$68 versus $160** of loss. The two tests are alternatives. Adding them would count Microsoft twice. Alphabet includes both share classes. All other prices and portfolio weights stay fixed. Company-specific valuations for Alphabet, NVIDIA, and Apple, investor selling, spillovers, recovery, and upside capture fall outside this calculation. [ETF exposure](../data/holdings/four-company-exposure.json) · [Executed stress](../output/app-baseline.json)

The annual mandate check is a secondary illustration. Adding the four-company impact once to each portfolio's historical annual arithmetic estimate gives 4.66% and 1.50%. Each misses its own target in that illustration. Volatility stays fixed. Retirement funding and future annual returns would require a multi-year analysis. [Portfolio validation](../output/portfolio-validation.json)

The app can review a Microsoft earnings report or public disclosure against the operating assumptions. A verified AI finding can prompt a review of growth or margin. The app previews the revised DCF and applies the change to the portfolios after I approve the input and record my rationale. That changes the valuation gap and modeled loss. The portfolio's ownership of the four companies stays fixed. [Validation and AI use](validation-and-ai-use.md)

## Five-year growth experiment and system evidence

Before the experiment, I expected sustained growth to favor the 9% portfolio. Even with Microsoft revenue growing 17.8% annually for five years, the DCF reached $323.86, below my $400 prediction. In the four-company stress, the 6% portfolio lost 2.03% and the 9% portfolio lost 4.81%. For each $10,000 invested, that is about $278 of additional one-time downside at the higher target. I still have exposure to potential gains with the 6% portfolio, and I prefer its smaller modeled loss. The experiment measured downside only. [Five-year experiment](../output/sustained-growth-result.json)

Adding each one-time loss to its portfolio’s estimated annual return gives 5.80% for the 6% portfolio and 4.19% for the 9% portfolio. Both miss their respective floors in this illustration. My choice of the 6% target reflects the trade-off between return and concentration, even when both portfolios miss. [Saved mandate checks](../output/sustained-growth-result.json)

## When I would reconsider my allocation

I would reconsider the 9% portfolio if updated earnings and valuation evidence reduced its modeled downside enough that I considered the additional estimated return worth the added concentration.

## My recommendation on using the system

I approve the app for basic scenario exploration with human review. I think it is well made, and its results depend on human assumptions. I would use it when new information supports quantitative changes that can be measured. It gives me a starting point for a decision, and I use my qualitative outlook to judge whether the assumptions make sense.

The app does a good job of showing the direct effect of an assumed price change on my portfolio. It helps me explore what the portfolio could look like if AI expectations disappoint. A bubble popping could also affect other holdings and investor behavior, so the modeled impact captures only part of that possibility. I see the app as a useful exploration, with human review guiding the final decision.

The live Purdue review correctly identified reported quarterly revenue growth, but I challenged its use of that rate as a full-year assumption. I accepted the revised DCF as an exploratory scenario and would need more evidence before adopting the assumption as my forecast. The saved run and my challenge show why human review matters. [AI review and my assessment](validation-and-ai-use.md#my-challenge-to-the-ais-full-year-growth-proposal)
