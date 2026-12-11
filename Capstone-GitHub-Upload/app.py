"""Streamlit entry point for the Microsoft valuation and ETF stress test."""

import json
import os
from datetime import date
from urllib.parse import urlparse

import requests
from risk_sources import read_article, latest_close
import pandas as pd
import streamlit as st

from ai_evidence import SYSTEM_PROMPT, make_prompt, record_review, request_purdue_review
from capstone_model import DRIVERS, EXPOSURE_FILE, baseline, market_implied_growth, stress_allocation, stress_portfolios, valuate
from exposure_baseline import read_input
from optimizer import Limits, rule_checks
from market_data import load_market_data
from portfolio_studio import TAB_NAMES, apply_studio_style, portfolio_sidebar, show_portfolio
from proforma import YEARS


VIEW_LABELS = {
    "supports_dcf": "Supports the DCF assumptions",
    "supports_market": "Supports stronger assumptions",
    "mixed": "Mixed evidence",
    "insufficient": "Insufficient evidence",
}
PUBLIC_SOURCE = "Paste a public disclosure"
STRESS_TAB = "AI Risk"
EVIDENCE_TAB = "Disclosure review"


def pick_source():
    docs = read_input("corporate/microsoft-disclosure-evidence.json")["documents"]
    labels = {
        "msft-fy26-q1-10q": "Microsoft FY2026 Q1 Form 10-Q",
        "msft-fy26-10k": "Microsoft FY2026 Form 10-K",
        "msft-fy26-q4-call": "Microsoft FY2026 Q4 earnings call",
        "msft-fy27-q1-10q": "Microsoft FY2027 Q1 Form 10-Q",
        "msft-fy27-q1-call": "Microsoft FY2027 Q1 earnings call",
    }
    selected = st.selectbox("Disclosure source", ["News or earnings link"] + [labels[doc["id"]] for doc in docs] + [PUBLIC_SOURCE])
    if selected == "News or earnings link":
        url = st.text_input("News or earnings report URL", placeholder="https://").strip()
        if st.button("Load article", disabled=not url):
            st.session_state.pop("article", None)
            try:
                with st.spinner("Reading the linked source"):
                    st.session_state.article = read_article(url)
            except (ValueError, requests.RequestException) as exc:
                st.error(f"Could not read the link. Select Paste a public disclosure to enter the excerpt. {exc}")
        article = st.session_state.get("article")
        return article if article and article["url"] == url else None
    if selected == PUBLIC_SOURCE:
        first, second = st.columns([2, 1])
        url = first.text_input("Public source URL")
        available = second.date_input("Publication date", value=None, max_value=date.today())
        excerpt = st.text_area("Public disclosure excerpt", max_chars=10000)
        if urlparse(url).scheme != "https" or not urlparse(url).hostname or available is None or not excerpt.strip():
            st.info("Enter an HTTPS source, publication date, and excerpt to review.")
            return None
        return {"title": selected, "url": url, "available_date": available.isoformat(),
                "passages": [{"id": "P1", "text": excerpt.strip(), "driver": "unclassified"}]}

    doc = next(item for item in docs if labels[item["id"]] == selected)
    document = {"title": selected, "url": doc["source"], "available_date": doc["available_date"],
                "reported_amounts": doc["reported_amounts"], "passages": []}
    for index, passage in enumerate(doc["passages"], 1):
        document["passages"].append({
            "id": f"P{index}", "text": passage["quote"], "driver": passage["testable_driver"],
            "locator": passage["locator"], "context": passage["context"],
        })
    return document


def render_evidence(initial):
    document = pick_source()
    if document is None:
        return None, None
    st.link_button("Open original source", document["url"])
    st.caption(f'Published {document["available_date"]}')
    with st.expander("Read the excerpt and source context", expanded=False):
        for passage in document["passages"]:
            st.text(f'{passage["id"]}  {passage.get("locator", "Supplied excerpt")}')
            st.text(passage["text"])
            if passage.get("context"):
                st.caption(passage["context"])

    context = {
        "market_reference": initial["market_reference"],
        "base_dcf_value_usd": initial["valuation"]["value_per_diluted_share_usd"],
        "base_forecast": initial["valuation"]["forecast"],
        "market_implied_growth": initial["market_implied_growth"],
        "scope": "Assess the operating assumptions, given that the market-price and valuation inputs use separate dates.",
    }
    prompt = make_prompt(document, context)
    with st.expander("Exact AI prompt"):
        st.code(SYSTEM_PROMPT, language=None)
        st.code(prompt, language="json")
    configured = bool(os.getenv("PURDUE_GENAI_API_KEY") and os.getenv("PURDUE_GENAI_MODEL"))
    route = st.radio("Review method", ["Purdue GenAI Studio", "Paste an AI response"],
                     index=0 if configured else 1, horizontal=True)
    if route == "Purdue GenAI Studio":
        key = os.getenv("PURDUE_GENAI_API_KEY") or st.text_input("Purdue API key", type="password")
        model_id = os.getenv("PURDUE_GENAI_MODEL") or st.text_input("Purdue model ID")
        if st.button("Review disclosure", type="primary", disabled=not (key.strip() and model_id.strip())):
            st.session_state.pop("review", None)
            st.session_state.pop("approved", None)
            try:
                with st.spinner("Reading the disclosure"):
                    st.session_state["review"] = request_purdue_review(document, prompt, key=key, model=model_id)
            except ValueError as exc:
                st.error(str(exc))
    else:
        st.caption("Copy both sections under Exact AI prompt into Purdue GenAI Studio. Paste its JSON response below.")
        with st.form("manual-review"):
            model = st.text_input("AI tool and model/version")
            raw = st.text_area("Exact AI response", max_chars=16000)
            if st.form_submit_button("Check pasted response", type="primary"):
                st.session_state.pop("review", None)
                st.session_state.pop("approved", None)
                if not model.strip() or not raw.strip():
                    st.error("Enter the AI tool, model/version, and its exact response.")
                else:
                    st.session_state["review"] = record_review(raw, document, prompt, model.strip(), "Manual pasted response")

    review = st.session_state.get("review")
    if review is None or review["user_prompt"] != prompt:
        return None, None
    if "guard_error" in review:
        st.error(f'Response blocked: {review["guard_error"]}')
        return review, None
    result = review["checked_output"]
    st.subheader(VIEW_LABELS[result["view"]])
    st.text(result["explanation"])
    if result["findings"]:
        for finding in result["findings"]:
            st.text(f'{finding["passage_id"]}  ·  {DRIVERS[finding["driver"]]}  ·  {finding["direction"]}')
            st.text(finding["quote"])
            st.caption(finding["reason"])
    return review, result["findings"]


def approve_change(review, findings, initial):
    if not findings:
        return None
    st.subheader("Review an assumption")
    selected = st.selectbox(
        "Finding to review", range(len(findings)),
        format_func=lambda index: f'{findings[index]["passage_id"]} · {DRIVERS[findings[index]["driver"]]}',
    )
    finding = findings[selected]
    driver = finding["driver"]
    if "delta_pp" in finding:
        proposed_year = finding["fiscal_year"]
        proposed_old = initial["valuation"]["forecast"][YEARS.index(proposed_year)][driver]
        try:
            preview = valuate(driver, proposed_year, proposed_old + finding["delta_pp"] / 100)
            st.metric("DCF with proposed change", f'${preview["value_per_diluted_share_usd"]:,.2f}')
            st.write(f'FY{proposed_year} {DRIVERS[driver].lower()} moves from {proposed_old:.2%} to {proposed_old + finding["delta_pp"] / 100:.2%}.')
        except ValueError as exc:
            st.warning(str(exc))
    else:
        st.caption("The evidence supports a direction only. Enter an estimate to explore its effect.")
    year = st.selectbox("Forecast fiscal year", YEARS, index=YEARS.index(finding.get("fiscal_year", YEARS[0])))
    old = initial["valuation"]["forecast"][YEARS.index(year)][driver]
    st.caption(f"Current FY{year} {DRIVERS[driver].lower()} assumption: {old:.2%}")
    with st.form("approve-change"):
        delta = st.number_input("Change in percentage points", value=float(finding.get("delta_pp", 0)), step=0.25, format="%.2f")
        note = st.text_area("Reason for accepting or correcting the proposed direction")
        if st.form_submit_button("Approve and rerun DCF", type="primary"):
            if not note.strip() or delta == 0:
                st.error("Enter a nonzero change and your rationale.")
            else:
                try:
                    revised = valuate(driver, year, old + delta / 100)
                    stress = stress_portfolios(
                        read_input(EXPOSURE_FILE),
                        initial["market_reference"]["regular_session_close"],
                        revised["value_per_diluted_share_usd"],
                    )
                    disposition = "Accepted direction" if (delta > 0) == (finding["direction"] == "higher") else "Corrected direction"
                    st.session_state["approved"] = {
                        "prompt": review["user_prompt"],
                        "reviewed_finding": finding,
                        "driver": driver, "year": year, "old_value": old, "new_value": old + delta / 100,
                        "disposition": disposition, "rationale": note.strip(), "valuation": revised, "stress": stress,
                    }
                    set_review_open(False)
                    st.rerun(scope="app")
                except ValueError as exc:
                    st.session_state.pop("approved", None)
                    st.error(str(exc))
    approved = st.session_state.get("approved")
    return approved if approved and approved["prompt"] == review["user_prompt"] else None


def summary(initial, approved, market):
    valuation = approved["valuation"] if approved else initial["valuation"]
    stress = approved["stress"] if approved else initial["stress"]
    base = initial["valuation"]["value_per_diluted_share_usd"]
    price = initial["market_reference"]["regular_session_close"]
    value = valuation["value_per_diluted_share_usd"]
    first, second, third = st.columns(3)
    first.metric("MSFT close", f"${price:,.2f}", initial["market_reference"]["price_date"], delta_color="off")
    second.button(f"DCF value · ${value:,.2f}", width="stretch", help="Review news or earnings and rerun the DCF", on_click=set_review_open, args=(True,))
    if st.session_state.get("review_open"):
        review_dialog(initial)
    if approved:
        st.success(f'Approved FY{approved["year"]} {DRIVERS[approved["driver"]].lower()}: {approved["old_value"]:.2%} → {approved["new_value"]:.2%}. DCF: ${base:,.2f} → ${value:,.2f}.')
    third.metric("Repricing stress", f'{stress["microsoft_price_shock"]:+.2%}')
    st.caption(initial["market_reference"]["reference_type"] + " · DCF based on Project 1 inputs.")
    comparison = stress["nine_minus_six"]
    st.subheader("What changes at the 9% target?")
    st.write(f'Microsoft, Alphabet, NVIDIA and Apple gain **{comparison["four_company_weight"] * 100:.2f} percentage points** of portfolio weight. '
             f'If all four move by the Microsoft repricing percentage, the signed difference in portfolio impact is **{comparison["four_company_impact"] * 100:+.2f} percentage points**.')
    rows = []
    for row in stress["portfolios"]:
        rows.append({
            "Return floor": row["return_floor"],
            "Microsoft exposure": f'{row["weights_by_issuer"]["Microsoft"]:.2%}',
            "Four-company exposure": f'{row["four_company_weight"]:.2%}',
            "Microsoft-only impact (pp)": row["microsoft_only_impact"] * 100,
            "Four-company impact (pp)": row["four_company_impact"] * 100,
        })
    st.dataframe(rows, hide_index=True, column_config={
        "Microsoft-only impact (pp)": st.column_config.NumberColumn(format="%+.2f"),
        "Four-company impact (pp)": st.column_config.NumberColumn(format="%+.2f"),
    })
    series = pd.DataFrame(rows).set_index("Return floor")
    st.bar_chart(series[["Microsoft-only impact (pp)", "Four-company impact (pp)"]], horizontal=True, x_label="Impact on portfolio return (percentage points)")
    st.caption("Both Alphabet share classes are combined. The four-company test applies Microsoft's repricing percentage to all four.")
    with st.container(border=True):
        st.subheader("Mandate check")
        st.caption("Illustrative annual return equals the historical-estimate base return plus the one-time four-company shock. Volatility and the other mandate inputs are unchanged in this calculation.")
        st.dataframe([
            {"Return floor": row["return_floor"],
             "Base estimated return": f'{row["base_estimated_annual_return"]:.2%}',
             "Base allocation mandate": "Pass" if all(rule_checks(row["etf_weights"], market, Limits(minimum_return=float(row["return_floor"][:-1]) / 100)).values()) else "Fail",
             "Base annualized volatility": f'{row["base_estimated_annual_volatility"]:.2%}',
             "Return under four-company stress": f'{row["illustrative_annual_return_after_four_company_shock"]:.2%}',
             "Meets standing 6% floor": row["illustrative_return_passes_standing_floor"],
             "Meets selection floor": row["illustrative_return_passes_selection_floor"]}
            for row in stress["portfolios"]
        ], hide_index=True)
        st.caption(f'100% Microsoft concentration benchmark: {stress["microsoft_price_shock"]:+.2%} under either repricing test.')



def set_review_open(value=False):
    st.session_state.review_open = value


@st.dialog("Microsoft valuation review", width="large", on_dismiss=set_review_open)
def review_dialog(initial):
    review, findings = render_evidence(initial)
    approved = approve_change(review, findings, initial)
    if approved:
        st.success(f'Revised DCF: ${approved["valuation"]["value_per_diluted_share_usd"]:,.2f}')
        if st.button("Return to AI Risk"):
            set_review_open(False)
            st.rerun()


@st.cache_data(ttl=300, show_spinner=False)
def current_reference():
    saved = ("2026-12-09", 457.89)
    try:
        session = latest_close()
        if session[0] >= saved[0]:
            return *session, "Yahoo Finance completed session", "https://finance.yahoo.com/quote/MSFT/history/"
    except (requests.RequestException, ValueError, KeyError, TypeError, IndexError):
        pass
    return *saved, "Saved close · live refresh unavailable", "https://stockanalysis.com/stocks/msft/history/"


def show_allocation_stress(weights, amount, shock):
    st.subheader("AI repricing stress for this allocation")
    try:
        impact = stress_allocation(weights, read_input(EXPOSURE_FILE)["funds"], shock)
    except (ValueError, OSError, KeyError) as exc:
        st.warning(f"Allocation stress withheld: {exc}")
        return None
    first, second, third = st.columns(3)
    first.metric("Four-company exposure", f'{impact["four_company_weight"]:.2%}')
    second.metric("Microsoft-only impact", f'{100 * impact["microsoft_only_impact"]:+.2f} pp')
    third.metric("Four-company impact", f'{100 * impact["four_company_impact"]:+.2f} pp',
                 f'${amount * impact["four_company_impact"]:+,.2f}', delta_color="off")
    st.caption(f"Applies the {shock:+.2%} Microsoft repricing assumption. Open AI Risk to compare the saved 6% and 9% allocations.")
    return {"etf_weights": weights, "portfolio_amount_usd": amount, **impact}


def main():
    st.set_page_config(page_title="Portfolio Studio | Capstone", page_icon="📊", layout="wide",
                       initial_sidebar_state="expanded")
    apply_studio_style()
    st.title("Portfolio Studio")
    try:
        initial = baseline()
        approved = st.session_state.get("approved")
        if approved:
            initial["market_reference"] = json.loads(approved["prompt"])["valuation_context"]["market_reference"]
            price = initial["market_reference"]["regular_session_close"]
        else:
            day, price, source, url = current_reference()
            initial["market_reference"].update(price_date=day, regular_session_close=price, reference_type=source, source_url=url)
        base = initial["valuation"]["value_per_diluted_share_usd"]
        initial["stress"] = stress_portfolios(read_input(EXPOSURE_FILE), price, base)
        initial["market_implied_growth"] = market_implied_growth(price, base)
        market = load_market_data()
    except (ValueError, OSError, KeyError) as exc:
        st.error(f"Results withheld: {exc}")
        st.stop()
    st.caption(f"Market data through {market.metadata['price_end']} · 60 monthly returns · Saved allocation date {market.metadata['decision_as_of']}")
    tabs = dict(zip([*TAB_NAMES, STRESS_TAB], st.tabs(
        [*TAB_NAMES, STRESS_TAB], key="portfolio_tab", on_change="rerun"
    )))
    active = st.session_state.portfolio_tab
    default_weights = initial["stress"]["portfolios"][0]["etf_weights"]
    weights, amount = portfolio_sidebar(active, market, default_weights)
    review = st.session_state.get("review")
    shock = (approved["stress"] if approved else initial["stress"])["microsoft_price_shock"]
    if active in TAB_NAMES:
        with tabs[active]:
            show_portfolio(active, weights, amount, market)

    with tabs[STRESS_TAB]:
        summary(initial, approved, market)
        active_stress = show_allocation_stress(st.session_state.manual_weights, amount, shock)
        record = {"baseline": initial, "evidence_review": review, "approved_change": approved,
                  "your_portfolio_stress": active_stress}
        st.download_button("Download run evidence", json.dumps(record, indent=2, ensure_ascii=False),
                           file_name="capstone-approved-run.json" if approved else "capstone-run.json", mime="application/json")


main()
