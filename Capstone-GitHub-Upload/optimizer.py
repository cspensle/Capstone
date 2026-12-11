"""Convex minimum-variance search with a supporting-plane optimality check."""

from dataclasses import asdict, dataclass
from hashlib import sha256
import json

import numpy as np
from scipy.optimize import linprog, minimize

from market_data import TICKERS, portfolio_metrics


@dataclass(frozen=True)
class Limits:
    minimum_return: float = 0.06
    maximum_volatility: float = 0.20
    maximum_bnd: float = 0.20
    minimum_vb: float = 0.10
    minimum_vo: float = 0.10
    maximum_voo: float = 1.0


MANDATE = Limits()
WEIGHT_TOL = 1e-9
GAP_TOL = 1e-8  # Absolute annual variance units; not a return/risk-limit relaxation.


@dataclass
class OptimizationResult:
    status: str
    message: str
    weights: dict | None = None
    expected_return: float | None = None
    volatility: float | None = None
    variance_lower_bound: float | None = None
    optimality_gap: float | None = None
    fingerprint: str = ""


def input_fingerprint(market, limits=MANDATE):
    payload = {"tickers": TICKERS, "mean": market.annual_returns.loc[list(TICKERS)].tolist(),
               "covariance": market.annual_covariance.loc[list(TICKERS), list(TICKERS)].to_numpy().tolist(),
               "prices_sha256": market.metadata.get("prices_sha256"), "limits": asdict(limits)}
    return sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def rule_checks(weights, market, limits=MANDATE):
    vector = np.array([weights.get(t, np.nan) for t in TICKERS])
    checks = {
        "Eligible holdings": set(weights) == set(TICKERS),
        "Long-only": bool(np.isfinite(vector).all() and (vector >= 0).all()),
        "Fully invested": bool(abs(vector.sum() - 1) <= WEIGHT_TOL),
        f"BND ≤ {limits.maximum_bnd:.0%}": bool(weights.get("BND", np.inf) <= limits.maximum_bnd),
        f"VB ≥ {limits.minimum_vb:.0%}": bool(weights.get("VB", -np.inf) >= limits.minimum_vb),
        f"VO ≥ {limits.minimum_vo:.0%}": bool(weights.get("VO", -np.inf) >= limits.minimum_vo),
        f"VOO ≤ {limits.maximum_voo:.0%}": bool(weights.get("VOO", np.inf) <= limits.maximum_voo),
    }
    # Numeric limit text for test/custom limits, while the app uses confirmed defaults.
    checks[f"Return ≥ {limits.minimum_return:.0%}"] = False
    checks[f"Volatility ≤ {limits.maximum_volatility:.0%}"] = False
    if all(list(checks.values())[:3]):
        expected, volatility = portfolio_metrics(weights, market)
        checks[f"Return ≥ {limits.minimum_return:.0%}"] = expected >= limits.minimum_return
        checks[f"Volatility ≤ {limits.maximum_volatility:.0%}"] = volatility <= limits.maximum_volatility
    return checks


def optimize_portfolio(market, limits=MANDATE):
    """Minimize variance under linear rules, then compare the global minimum to risk cap.

    PSD covariance makes variance convex. A linear program minimizes the objective's
    gradient over the same feasible set, producing a global supporting-plane lower
    bound. Only a sufficiently small primal/lower-bound gap is accepted.
    """
    try:
        mu = market.annual_returns.loc[list(TICKERS)].to_numpy(dtype=float)
        covariance = market.annual_covariance.loc[list(TICKERS), list(TICKERS)].to_numpy(dtype=float)
        if not np.isfinite(mu).all() or not np.isfinite(covariance).all():
            raise ValueError("Return/covariance inputs must be finite.")
        if not np.allclose(covariance, covariance.T, atol=1e-12, rtol=0):
            raise ValueError("Covariance must be symmetric.")
        if np.linalg.eigvalsh(covariance).min() < -1e-12:
            raise ValueError("Covariance must be positive semidefinite.")
        if (not all(np.isfinite(v) for v in asdict(limits).values())
                or not all(0 <= v <= 1 for v in (limits.maximum_bnd, limits.minimum_vb, limits.minimum_vo, limits.maximum_voo))
                or limits.maximum_volatility < 0):
            raise ValueError("Invalid mandate limits.")
        fingerprint = input_fingerprint(market, limits)
    except (ValueError, KeyError, TypeError, np.linalg.LinAlgError) as exc:
        return OptimizationResult("invalid_data", str(exc))

    def result(status, message, **kwargs):
        return OptimizationResult(status, message, fingerprint=fingerprint, **kwargs)

    n = len(TICKERS)
    bnd = TICKERS.index("BND")
    lower = np.array([limits.minimum_vb if t == "VB" else limits.minimum_vo if t == "VO" else 0.0 for t in TICKERS])
    upper = np.array([limits.maximum_bnd if t == "BND" else limits.maximum_voo if t == "VOO" else 1.0 for t in TICKERS])
    if lower.sum() > 1:
        return result("infeasible", "No qualifying allocation: required minimum exposures exceed 100%.")
    bounds = list(zip(lower, upper))
    options = {"primal_feasibility_tolerance": 1e-9, "dual_feasibility_tolerance": 1e-9}
    linear = {"A_eq": [np.ones(n)], "b_eq": [1.0], "bounds": bounds, "method": "highs", "options": options}
    max_return = linprog(-mu, **linear)
    if not max_return.success:
        return result("numerical_failure", "The return-feasibility calculation did not converge. Infeasibility is not established.")
    highest_return = float(mu @ max_return.x)
    if highest_return < limits.minimum_return - 1e-10:
        return result("infeasible", f"No qualifying allocation: the highest achievable estimated return is {highest_return:.4%}, below the {limits.minimum_return:.2%} minimum under the weight, BND, and exposure limits.")
    linear.update(A_ub=[-mu], b_ub=[-limits.minimum_return])
    scale = max(float(np.linalg.eigvalsh(covariance).max()), 1e-8)
    constraints = [
        {"type": "eq", "fun": lambda w: w.sum() - 1, "jac": lambda w: np.ones(n)},
        {"type": "ineq", "fun": lambda w: mu @ w - limits.minimum_return, "jac": lambda w: mu},
    ]
    candidates = []
    starts = [max_return.x, np.repeat(1 / n, n), np.array([0.8, 0.2, 0, 0, 0, 0])]
    for start in starts:
        solved = minimize(lambda w: float(w @ covariance @ w) / scale, start,
                          jac=lambda w: 2 * covariance @ w / scale,
                          bounds=bounds, constraints=constraints, method="SLSQP",
                          options={"ftol": 1e-12, "maxiter": 1000})
        if not solved.success or not np.isfinite(solved.x).all():
            continue
        # Repair only floating-point residuals, never a substantive rule violation.
        w = np.clip(solved.x, lower, upper)
        w[(lower == 0) & (w < 1e-12)] = 0.0
        equity = max((i for i in range(n) if i != bnd), key=lambda i: w[i] - lower[i])
        w[equity] += 1 - w.sum()
        current_return = float(mu @ w)
        if current_return < limits.minimum_return and highest_return > limits.minimum_return:
            blend = (limits.minimum_return - current_return + 1e-12) / (highest_return - current_return)
            w = (1 - blend) * w + blend * max_return.x
        if np.max(np.abs(w - solved.x)) > 1e-8:
            continue
        weights = dict(zip(TICKERS, map(float, w)))
        if (w < lower).any() or (w > upper).any() or abs(w.sum() - 1) > WEIGHT_TOL or float(mu @ w) < limits.minimum_return:
            continue
        variance = float(w @ covariance @ w)
        gradient = 2 * covariance @ w
        support = linprog(gradient, **linear)
        if not support.success:
            continue
        lower_bound = variance + float(support.fun - gradient @ w)
        gap = variance - lower_bound
        if gap < -GAP_TOL or gap > GAP_TOL:
            continue
        candidates.append((variance, weights, max(0.0, lower_bound), max(0.0, gap)))
    if not candidates:
        return result("numerical_failure", "No solution passed the numerical feasibility and optimality checks. This is not proof of infeasibility; no allocation is offered.")
    variance, weights, lower_bound, gap = min(candidates, key=lambda item: item[0])
    expected, volatility = portfolio_metrics(weights, market)
    if volatility > limits.maximum_volatility:
        if lower_bound > limits.maximum_volatility ** 2 + GAP_TOL:
            return result("infeasible", f"No qualifying allocation: the verified lower bound on achievable volatility is {np.sqrt(lower_bound):.4%}, above the {limits.maximum_volatility:.2%} ceiling.", variance_lower_bound=lower_bound, optimality_gap=gap)
        return result("numerical_failure", "The minimum-risk candidate is too close to the risk ceiling to establish feasibility at numerical precision. No allocation is offered.")
    if not all(rule_checks(weights, market, limits).values()):
        return result("numerical_failure", "The independent mandate check rejected the candidate. No allocation is offered.")
    return result("optimal", "Minimum estimated volatility found within numerical tolerance; all mandate rules pass.",
                  weights=weights, expected_return=expected, volatility=volatility,
                  variance_lower_bound=lower_bound, optimality_gap=gap)
