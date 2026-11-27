"""
SternHyperOptLoss

STERN = (CAGR / Downside_Vol) * (1 / Survival_Penalty) * Confidence

Survival_Penalty = P(MDD) * P(UI) with piecewise kinked penalty:
- D <= 5%: P(D) = 1 + 5D (linear)
- D > 5%: P(D) = 1.25 + e^{50(D - 0.05)} - 1 (exponential)

Confidence = 1 - e^{-N/τ} where τ = 20
"""

from __future__ import annotations

import numpy as np
from datetime import datetime
from typing import Any

from pandas import DataFrame

from freqtrade.optimize.hyperopt import IHyperOptLoss


def _drawdown_penalty(d: float, limit: float = 0.05, lam_lin: float = 5.0, lam_exp: float = 50.0) -> float:
    """Linear up to 5% drawdown, exponential beyond it."""
    if d <= limit:
        return 1.0 + lam_lin * d
    else:
        return 1.0 + lam_lin * limit + (np.exp(lam_exp * (d - limit)) - 1.0)


def _calculate_ulcer_index(trades: DataFrame, starting_balance: float) -> float:
    """Calculate Ulcer Index = sqrt(mean(drawdown^2))."""
    if len(trades) == 0:
        return 0.0

    returns = trades["profit_abs"] / starting_balance
    equity = (1 + returns).cumprod()
    running_max = equity.expanding().max()
    dd_series = (equity / running_max) - 1
    ui = np.sqrt(np.mean(dd_series ** 2))
    return float(ui)


def _calculate_downside_volatility(trades: DataFrame, starting_balance: float, ppy: float = 365.0) -> float:
    """Annualized downside volatility (negative returns only)."""
    if len(trades) == 0:
        return 0.0
    returns = trades["profit_abs"] / starting_balance
    downside = np.minimum(returns, 0.0)
    sigma_d = np.sqrt(np.mean(downside ** 2)) * np.sqrt(ppy)
    return float(sigma_d)


def _calculate_cagr(trades: DataFrame, starting_balance: float, backtest_days: int) -> float:
    """Calculate CAGR from trade results."""
    if len(trades) == 0 or backtest_days <= 0 or starting_balance <= 0:
        return 0.0
    total_profit = trades["profit_abs"].sum()
    final_balance = starting_balance + total_profit
    if final_balance <= 0:
        return 0.0
    try:
        cagr = (final_balance / starting_balance) ** (365.0 / backtest_days) - 1
        return float(cagr)
    except (OverflowError, ZeroDivisionError):
        return 0.0


class SternHyperOptLoss(IHyperOptLoss):
    """
    STERN HyperOptLoss implementation.

    Optimizes for:
    - Profit & Efficiency (CAGR / Downside Volatility)
    - Drawdown Survival (exponential penalty beyond 5% DD)
    - Duration Penalty (Ulcer Index)
    - Statistical Proof (sample size confidence)

    Lower loss = better (hyperopt minimizes the loss function).
    """

    @staticmethod
    def hyperopt_loss_function(
        results: DataFrame,
        trade_count: int,
        min_date: datetime,
        max_date: datetime,
        config: dict[str, Any],
        processed: dict[str, DataFrame],
        backtest_stats: dict[str, Any],
        starting_balance: float,
        **kwargs,
    ) -> float:
        if trade_count < 2:
            return 100.0

        backtest_days = backtest_stats.get("backtest_days", (max_date - min_date).days or 1)

        cagr = _calculate_cagr(results, starting_balance, backtest_days)
        if cagr <= 0:
            return 100.0

        sigma_d = _calculate_downside_volatility(results, starting_balance)
        if sigma_d <= 0:
            return 100.0

        profit_efficiency = cagr / sigma_d

        mdd = backtest_stats.get("max_drawdown_account", 0.0)
        ui = _calculate_ulcer_index(results, starting_balance)

        p_mdd = _drawdown_penalty(mdd)
        p_ui = _drawdown_penalty(ui)
        survival_penalty = p_mdd * p_ui

        confidence = 1.0 - np.exp(-trade_count / 20.0)

        stern_score = profit_efficiency * (1.0 / survival_penalty) * confidence
        return -round(float(stern_score), 2)