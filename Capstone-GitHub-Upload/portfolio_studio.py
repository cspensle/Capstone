"""Portfolio Studio controls and allocation views reused from Project 2."""

import json
import math
from dataclasses import asdict

import altair as alt
import pandas as pd
import streamlit as st

from market_data import load_market_data, portfolio_metrics
from optimizer import GAP_TOL, MANDATE, input_fingerprint, optimize_portfolio, rule_checks


FUNDS = {
    "VOO": ("S&P 500", "Equities"),
    "BND": ("Total bond market", "Fixed income"),
    "VGT": ("Information technology", "Equities"),
    "VB": ("Small-cap stocks", "Equities"),
    "VO": ("Mid-cap stocks", "Equities"),
    "VXUS": ("International stocks", "Equities"),
}
COLORS = {"Equities": "#dc454e", "Fixed income": "#3276d2", "Alternatives": "#e5b82e"}
BENCHMARK = {ticker: (0.8 if ticker == "VOO" else 0.2 if ticker == "BND" else 0.0) for ticker in FUNDS}
EQUAL_WEIGHT = dict.fromkeys(FUNDS, 1 / len(FUNDS))
TAB_NAMES = ["Your portfolio", "Equal weight", "80 / 20 benchmark"]


def remember_allocation(ticker):
    """Keep manual weights when Streamlit removes widgets on tab changes."""
    st.session_state.manual_weights[ticker] = st.session_state[f"manual_{ticker}"] / 100


def reset_allocation():
    st.session_state.manual_weights = BENCHMARK.copy()
    for ticker, weight in BENCHMARK.items():
        st.session_state[f"manual_{ticker}"] = weight * 100


def apply_optimized_allocation():
    """Apply exact weights only while the saved result still matches valid inputs."""
    result = st.session_state.get("optimization_result")
    try:
        market = load_market_data()
        if result is None or result.status != "optimal" or result.fingerprint != input_fingerprint(market):
            raise ValueError("Find a new allocation using the current data before applying it.")
        if not all(rule_checks(result.weights, market).values()):
            raise ValueError("The proposed allocation no longer passes every mandate rule.")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        st.session_state.optimizer_notice = str(exc)
        return
    st.session_state.manual_weights = result.weights.copy()
    for ticker, weight in result.weights.items():
        st.session_state[f"manual_{ticker}"] = weight * 100


def show_optimizer_comparison(result, market, amount):
    if result is None:
        return
    if result.status != "optimal":
        st.error(result.message)
        return
    st.subheader("Minimum-risk proposal")
    st.success(result.message)
    st.caption("The proposal uses your confirmed mandate and the same data as both baselines. Apply it from the sidebar to update your portfolio; the search itself does not change your holdings.")
    rows, checks = [], []
    for name, weights in [("Minimum risk", result.weights), ("Equal weight", EQUAL_WEIGHT), ("80 / 20 benchmark", BENCHMARK)]:
        expected, volatility = portfolio_metrics(weights, market)
        rules = rule_checks(weights, market)
        rows.append({"Portfolio": name, "Estimated annual return": f"{expected:.2%}",
                     "Annualized volatility": f"{volatility:.2%}",
                     "Mandate": "PASS" if all(rules.values()) else "FAIL"})
        checks.append({"Portfolio": name, **{rule: "PASS" if passed else "FAIL" for rule, passed in rules.items()}})
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    st.dataframe(pd.DataFrame([{"Holding": ticker, "Proposed weight": f"{weight:.2%}",
                                "Amount ($)": f"${weight * amount:,.2f}"}
                               for ticker, weight in result.weights.items()]), hide_index=True, width="stretch")
    st.caption("Proposed percentages are rounded for display. Apply preserves full precision so the weights total 100%. ")
    with st.expander("Comparison rules and optimizer validation"):
        st.dataframe(pd.DataFrame(checks), hide_index=True, width="stretch")
        st.write("Continuous long-only minimum-variance search using SciPy SLSQP, checked from three starting points. The return floor, full-investment requirement, BND cap, and 10% minimums in both VB and VO are enforced first; the minimum volatility is then checked against the risk ceiling.")
        st.write(f"A separate linear-program calculation bounds the best achievable variance. Optimality gap: {result.optimality_gap:.3g} annual variance units; acceptance tolerance: {GAP_TOL:g}. Weight-sum tolerance: 1e-9. Return and volatility limits use unrounded estimates without relaxing the mandate.")
        st.download_button("Download optimizer result", json.dumps(asdict(result), indent=2), "optimizer_result.json", "application/json")


def allocation_frame(weights, amount):
    rows = [
        {"Holding": ticker, "Asset class": FUNDS[ticker][1], "Weight": weight,
         "Amount": amount * weight}
        for ticker, weight in weights.items()
    ]
    rows.append({"Holding": "Alternatives", "Asset class": "Alternatives", "Weight": 0.0, "Amount": 0.0})
    return pd.DataFrame(rows)


def allocation_chart(frame, amount):
    base = alt.Chart(frame).encode(
        x=alt.X("Holding:N", sort=list(FUNDS) + ["Alternatives"], title=None,
                axis=alt.Axis(labelAngle=0, labelFontSize=14)),
        y=alt.Y("Amount:Q", title="Allocation ($)",
                scale=alt.Scale(domain=[0, amount * 1.12]),
                axis=alt.Axis(format="$,~s", gridOpacity=0.12)),
        tooltip=[alt.Tooltip("Holding:N"), alt.Tooltip("Asset class:N"),
                 alt.Tooltip("Weight:Q", format=".2%"), alt.Tooltip("Amount:Q", format="$,.2f")],
    )
    bars = base.mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5, size=46).encode(
        color=alt.Color("Asset class:N", title=None,
                        scale=alt.Scale(domain=list(COLORS), range=list(COLORS.values())),
                        legend=alt.Legend(orient="top", labelFontSize=13, symbolType="square"))
    )
    labels = base.mark_text(dy=-13, fontSize=14, color="#475569").encode(
        text=alt.Text("Weight:Q", format=".2%")
    )
    return (bars + labels).properties(height=290).configure_view(strokeWidth=0)


def show_statistics(weights, amount, market):
    total = math.fsum(weights.values())
    bond = weights["BND"]
    equity = math.fsum(weight for ticker, weight in weights.items() if ticker != "BND")
    fully_invested = math.isclose(total, 1.0, abs_tol=1e-9)
    metrics = portfolio_metrics(weights, market) if market is not None and fully_invested else None
    st.subheader("Portfolio statistics")
    cols = st.columns(4)
    cols[0].metric("Portfolio amount", f"${amount:,.2f}")
    cols[1].metric("Allocated", f"${amount * total:,.2f}", help="Portfolio amount × sum of entered weights.")
    cols[2].metric("Equities", f"{equity:.2%}")
    cols[3].metric("Fixed income", f"{bond:.2%}")
    cols = st.columns(3)
    cols[0].metric("Estimated annual return", f"{metrics[0]:.2%}" if metrics else "Not available",
                   help="12 × average monthly adjusted-price return, weighted by your allocations. Historical arithmetic estimate, before investor trading costs and taxes; not a forecast or CAGR.")
    cols[1].metric("Annualized volatility", f"{metrics[1]:.2%}" if metrics else "Not available",
                   help="Square root of wᵀΣw, where Σ is 12 × the sample monthly covariance matrix. Mandate maximum: 20%.")
    cols[2].metric("Alternatives", "0.00%", help="No alternatives are included in the eligible universe.")

    st.subheader("Mandate checks")
    if fully_invested:
        st.success("PASS · Fully invested — allocations total 100.00%.")
    elif total < 1:
        st.error(f"FAIL · Fully invested — allocations total {total:.2%}. Assign the remaining {1-total:.2%} (${amount * (1-total):,.2f}).")
    else:
        st.error(f"FAIL · No leverage — allocations total {total:.2%}, exceeding 100% by {total-1:.2%} (${amount * (total-1):,.2f}). Reduce your allocations.")
    if bond > MANDATE.maximum_bnd:
        st.error(f"FAIL · BND limit — {bond:.2%} allocated; maximum permitted is 20.00%.")
    else:
        st.success(f"PASS · BND limit — {bond:.2%} allocated; maximum permitted is 20.00%.")
    st.success("PASS · Eligible holdings and long-only weights — all holdings are permitted and all weights are nonnegative.")
    for ticker, name, minimum in [("VB", "Small-cap exposure", MANDATE.minimum_vb), ("VO", "Mid-cap exposure", MANDATE.minimum_vo)]:
        passed = weights[ticker] >= minimum
        (st.success if passed else st.error)(f"{'PASS' if passed else 'FAIL'} · {name} — {weights[ticker]:.2%} in {ticker}; minimum required is {minimum:.2%}.")
    if metrics is not None:
        expected, volatility = metrics
        return_pass = expected >= MANDATE.minimum_return
        volatility_pass = volatility <= MANDATE.maximum_volatility
        (st.success if return_pass else st.error)(f"{'PASS' if return_pass else 'FAIL'} · Estimated annual return — {expected:.2%}; minimum required is 6.00%.")
        (st.success if volatility_pass else st.error)(f"{'PASS' if volatility_pass else 'FAIL'} · Annualized volatility — {volatility:.2%}; maximum permitted is 20.00%.")
        if all(rule_checks(weights, market).values()):
            st.success("PASS · All quantitative allocation rules met under this historical estimate.")
        else:
            st.error("FAIL · This allocation does not satisfy every quantitative mandate rule.")
        st.caption("Estimates use 60 monthly returns. Decisions use unrounded values. ")
    else:
        reason = "Correct the allocation total to 100%" if not fully_invested else "Restore a valid price dataset"
        st.info(f"NOT EVALUATED · Return ≥ 6% and volatility ≤ 20%. {reason} to calculate these metrics. Overall mandate compliance is not established.")
    if not fully_invested:
        st.caption("Bars show your entered allocations without rescaling. This is an invalid allocation until the total equals 100%; any unassigned balance is not a cash holding.")


def apply_studio_style():
    st.markdown("""<style>
        .block-container {padding-top: 2rem; max-width: 1380px;}
        [data-testid="stSidebar"] {min-width: 310px; max-width: 350px;}
        [data-testid="stMetricValue"] {font-size: 1.65rem;}
        [data-testid="stMetric"] {border: 1px solid #dbe3ed; border-radius: 14px; padding: 16px; box-shadow: 0 3px 12px #1833530a;}
        .stTabs [data-baseweb="tab"] {font-size: 1rem; padding-left: 20px; padding-right: 20px;}
        .stTabs [aria-selected="true"] {font-weight: 650;}
        </style>""", unsafe_allow_html=True)


def portfolio_sidebar(active, market, default_weights):
    """Display the Project 2 allocation controls and preserve exact optimizer weights."""
    editable = active == TAB_NAMES[0]
    if "manual_weights" not in st.session_state:
        st.session_state.manual_weights = default_weights.copy()
    if active == TAB_NAMES[1]:
        weights = EQUAL_WEIGHT.copy()
    elif active == TAB_NAMES[2]:
        weights = BENCHMARK.copy()
    else:
        weights = st.session_state.manual_weights.copy()

    with st.sidebar:
        st.header("Portfolio simulation")
        amount = st.number_input("Portfolio amount ($)", min_value=1.0, max_value=1_000_000_000.0,
                                 value=10000.0, step=1000.0, format="%.2f", key="portfolio_amount")
        st.divider()
        st.subheader("Holdings")
        st.caption("Adjust weights to update the chart." if editable else "Allocation shown for reference.")
        if editable:
            st.button("Reset to 80 / 20", on_click=reset_allocation, width="stretch")
            if st.button("Find minimum-risk allocation", key="find_minimum_risk",
                         type="primary", width="stretch"):
                st.session_state.optimization_result = optimize_portfolio(market)
            proposal = st.session_state.get("optimization_result")
            if proposal is not None and proposal.status == "optimal":
                st.caption(f"Proposal: {proposal.expected_return:.2%} return · {proposal.volatility:.2%} volatility")
                st.button("Apply allocation", key="apply_allocation", on_click=apply_optimized_allocation, width="stretch")
        for ticker, (name, asset_class) in FUNDS.items():
            label = f"{ticker} · {name}"
            if editable:
                key = f"manual_{ticker}"
                if key not in st.session_state:
                    st.session_state[key] = weights[ticker] * 100
                weights[ticker] = st.slider(
                    label, 0.0, 100.0, step=0.1, format="%.2f%%", key=key,
                    on_change=remember_allocation, args=(ticker,),
                ) / 100
            else:
                st.slider(label, 0.0, 100.0, value=weights[ticker] * 100, step=0.1,
                          format="%.2f%%", key=f"locked_{active}_{ticker}", disabled=True)
            st.caption(f"${amount * weights[ticker]:,.2f} · {asset_class}")
        total = math.fsum(weights.values())
        st.metric("Total allocation", f"{total:.2%}")
        if not math.isclose(total, 1.0, abs_tol=1e-9):
            st.error("Allocations must total 100%.")
    return weights, amount


def show_portfolio(active, weights, amount, market):
    st.subheader(active)
    st.caption({
        "Your portfolio": "Adjust the ETF weights or apply a minimum-risk proposal from the sidebar.",
        "Equal weight": "One-sixth per fund. Displayed percentages are rounded.",
        "80 / 20 benchmark": "Fixed benchmark · 80% VOO and 20% BND.",
    }[active])
    frame = allocation_frame(weights, amount)
    st.altair_chart(allocation_chart(frame, amount), width="stretch")
    show_statistics(weights, amount, market)
    if active == TAB_NAMES[0]:
        show_optimizer_comparison(st.session_state.get("optimization_result"), market, amount)
    with st.expander("Holding details"):
        st.dataframe(frame, hide_index=True, width="stretch", column_config={
            "Weight": st.column_config.NumberColumn("Weight (fraction)", format="%.6f"),
            "Amount": st.column_config.NumberColumn("Amount ($)", format="$%.2f"),
        })
