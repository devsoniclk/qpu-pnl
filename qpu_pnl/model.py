"""One-year P&L for a quantum system sold by the hour.

Hours flow: 8760 calendar hours, minus calibration (hours per day), minus planned
maintenance and unplanned downtime, gives available hours. Utilisation of
available hours gives sold hours. Sold hours split across pricing tiers
(on-demand, reserved, research, internal), each with its own price.
Annual cost: straight-line depreciation of each capital item plus operating
costs. Everything is an input; the example file is a placeholder.
"""
from copy import deepcopy

HOURS = 8760


def hours(m):
    cal = m.get("calibration_hours_per_day", 0) * 365
    down = HOURS * (m.get("maintenance_pct", 0) + m.get("unplanned_pct", 0))
    avail = max(0.0, HOURS - cal - down)
    sold = avail * m.get("utilisation", 0)
    return {"calendar": HOURS, "calibration": cal, "downtime": down, "available": avail, "sold": sold}


def annual_cost(m):
    dep = sum(c["cost"] / c["years"] for c in m.get("capex", []))
    opex = sum(m.get("opex", {}).values())
    return {"depreciation": dep, "opex": opex, "total": dep + opex}


def _tiers(m):
    t = m.get("tiers", [])
    share = sum(x["share"] for x in t)
    if t and abs(share - 1) > 1e-6:
        raise ValueError(f"tier shares must sum to 1 (got {share})")
    return t


def pnl(m):
    h, c = hours(m), annual_cost(m)
    rev, rows = 0.0, []
    for t in _tiers(m):
        sh = h["sold"] * t["share"]
        r = sh * t["price_per_hour"]
        rows.append({"tier": t["name"], "hours": sh, "price": t["price_per_hour"], "revenue": r})
        rev += r
    avg = rev / h["sold"] if h["sold"] else 0.0
    capex = sum(x["cost"] for x in m.get("capex", []))
    cash = rev - c["opex"]
    return {"hours": h, "cost": c, "tiers": rows, "revenue": rev, "avg_price": avg,
            "cost_per_sold_hour": c["total"] / h["sold"] if h["sold"] else float("inf"),
            "cost_per_available_hour": c["total"] / h["available"] if h["available"] else float("inf"),
            "operating_profit": rev - c["total"], "margin": (rev - c["total"]) / rev if rev else float("-inf"),
            "payback_years": capex / cash if cash > 0 else None}


def breakeven_price(m):
    """Average price per sold hour that covers depreciation and opex."""
    p = pnl(m)
    return p["cost_per_sold_hour"]


def breakeven_utilisation(m):
    """Utilisation of available hours needed to break even at today's tier mix and prices."""
    h, c = hours(m), annual_cost(m)
    m1 = deepcopy(m); m1["utilisation"] = 1.0
    avg = pnl(m1)["avg_price"]
    if not h["available"] or not avg:
        return None
    u = c["total"] / (h["available"] * avg)
    return u if u <= 1 else None


def sensitivity(m, deltas=(-0.2, 0.2)):
    """Operating profit change when each driver moves by +-20%."""
    base = pnl(m)["operating_profit"]
    drivers = {
        "utilisation": ("utilisation",), "calibration": ("calibration_hours_per_day",),
        "prices": ("tiers",), "opex": ("opex",), "capex": ("capex",),
    }
    out = {}
    for name, (key,) in drivers.items():
        res = []
        for d in deltas:
            m1 = deepcopy(m)
            if key == "tiers":
                for t in m1["tiers"]:
                    t["price_per_hour"] *= 1 + d
            elif key == "opex":
                m1["opex"] = {k: v * (1 + d) for k, v in m1.get("opex", {}).items()}
            elif key == "capex":
                for x in m1.get("capex", []):
                    x["cost"] *= 1 + d
            else:
                m1[key] = m1.get(key, 0) * (1 + d)
                if key == "utilisation":
                    m1[key] = min(1.0, m1[key])
            res.append(pnl(m1)["operating_profit"] - base)
        out[name] = res
    return dict(sorted(out.items(), key=lambda kv: -max(abs(x) for x in kv[1])))
