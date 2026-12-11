# Monthly ETF price snapshot

This is the saved Project 2 Yahoo Finance snapshot downloaded November 23, 2026. It covers six ETFs in USD (VOO, BND, VGT, VB, VO, and VXUS). The snapshot has 61 month-end prices from October 2021 through October 2026 and 60 returns from November 2021 through October 2026.

- [Adjusted close prices](prices.csv) use the last observed trading day in each completed month with calendar month-end labels. [Observation dates and prices](observations.csv) retain each actual trading date.
- [Source metadata](metadata.json) identifies each request, its timestamp, and its SHA-256 hash. [Raw provider responses and receipts](raw/) preserve the original downloads.
- [Monthly returns](monthly_returns.csv) use adjusted-price ratios. [Annual fund estimates](fund_estimates.csv) use the monthly arithmetic means times 12 and the monthly sample standard deviations times the square root of 12. [Annual covariance](annual_covariance.csv) uses the monthly sample covariance times 12.

Adjusted close accounts for applicable splits and distributions. Portfolio returns use that adjustment once. Historical estimates exclude investor trading costs and personal taxes. This download reflects the vendor's November 2026 vintage, so a historical holdout using it assesses sensitivity to the estimation window and inherits the limits of that vintage. [Yahoo Finance adjusted-close methodology](https://help.yahoo.com/kb/SLN28256.html)

The capstone verifies that this price file matches both saved optimizer results. The validation record describes the remaining source review and historical checks. [6% optimizer result](../project-2-floor-06.json) · [9% optimizer result](../project-2-floor-09.json) · [Capstone validation](../../docs/validation-and-ai-use.md)
