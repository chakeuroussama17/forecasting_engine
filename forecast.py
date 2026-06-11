"""
Core forecasting logic — pure functions, no Streamlit dependency.
"""


def project_metric(start: float, growth_pct: float, years: int) -> list[float]:
    """
    Compound growth projection.
    Returns a list of length (years + 1), index 0 = starting value.
    """
    result = [start]
    for _ in range(years):
        result.append(round(result[-1] * (1 + growth_pct / 100), 2))
    return result


def compute_rev_per_employee(revenue: float, headcount: float) -> float:
    """Revenue per employee — key capital efficiency signal."""
    if headcount == 0:
        return 0.0
    return round(revenue / headcount, 2)


def compute_cagr(start: float, end: float, years: int) -> float:
    """Compound Annual Growth Rate between start and end over N years."""
    if start <= 0 or years <= 0:
        return 0.0
    return round(((end / start) ** (1 / years) - 1) * 100, 2)


def scenario_summary(name: str, rev_proj: list, hc_proj: list, inv_proj: list, horizon: int) -> dict:
    """Return a dict of key final-year metrics for a scenario."""
    return {
        "name":           name,
        "final_revenue":  rev_proj[-1],
        "final_headcount":hc_proj[-1],
        "final_inventory":inv_proj[-1],
        "rev_per_emp":    compute_rev_per_employee(rev_proj[-1], hc_proj[-1]),
        "rev_cagr":       compute_cagr(rev_proj[0], rev_proj[-1], horizon),
        "hc_cagr":        compute_cagr(hc_proj[0],  hc_proj[-1],  horizon),
    }
