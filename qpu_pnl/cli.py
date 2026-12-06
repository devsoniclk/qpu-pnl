"""qpu-pnl: unit economics of selling quantum computer time."""
import argparse, json, sys
from .model import pnl, breakeven_price, breakeven_utilisation, sensitivity


def main(argv=None):
    ap = argparse.ArgumentParser(prog="qpu-pnl", description=__doc__)
    ap.add_argument("model", help="model JSON")
    ap.add_argument("--utilisation", type=float)
    ap.add_argument("--calibration", type=float, help="calibration hours per day")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        m = json.load(open(a.model))
        if a.utilisation is not None: m["utilisation"] = a.utilisation
        if a.calibration is not None: m["calibration_hours_per_day"] = a.calibration
        p = pnl(m); be = breakeven_price(m); bu = breakeven_utilisation(m); s = sensitivity(m)
    except (OSError, ValueError, KeyError) as e:
        print(f"error: {e}", file=sys.stderr); return 2
    if a.json:
        print(json.dumps({"pnl": p, "breakeven_price": be, "breakeven_utilisation": bu, "sensitivity": s}, indent=2)); return 0
    c = m.get("currency", "")
    h = p["hours"]
    print(f"hours: {h['calendar']:.0f} calendar, -{h['calibration']:.0f} calibration, -{h['downtime']:.0f} downtime "
          f"= {h['available']:.0f} available, {h['sold']:.0f} sold")
    for t in p["tiers"]:
        print(f"  {t['tier']:<14}{t['hours']:>8.0f} h at {t['price']:>9,.0f} = {t['revenue']:>14,.0f}")
    print(f"revenue {p['revenue']:,.0f} {c}; cost {p['cost']['total']:,.0f} (depreciation {p['cost']['depreciation']:,.0f}, opex {p['cost']['opex']:,.0f})")
    print(f"operating profit {p['operating_profit']:,.0f} ({p['margin']:.0%} margin)" +
          (f", payback {p['payback_years']:.1f} years" if p["payback_years"] else ", no payback at this cash flow"))
    print(f"cost per sold hour {p['cost_per_sold_hour']:,.0f} vs average price {p['avg_price']:,.0f}")
    print(f"breakeven average price {be:,.0f}/h; breakeven utilisation " + (f"{bu:.0%}" if bu is not None else "not reachable at current prices"))
    print("biggest profit drivers (change in profit at -20% / +20%):")
    for k, (lo, hi) in s.items():
        print(f"  {k:<12}{lo:>14,.0f}{hi:>14,.0f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
