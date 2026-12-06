import json, os, unittest
from qpu_pnl.model import hours, pnl, breakeven_price, breakeven_utilisation, sensitivity
EX = os.path.join(os.path.dirname(__file__), "..", "examples", "model.json")


class T(unittest.TestCase):
    def setUp(self):
        self.m = json.load(open(EX))

    def test_hours(self):
        h = hours(self.m)
        self.assertAlmostEqual(h["available"], 8760 - 3 * 365 - 8760 * 0.08)
        self.assertAlmostEqual(h["sold"], h["available"] * 0.55)

    def test_breakeven_price_zero_profit(self):
        m = dict(self.m, tiers=[{"name": "flat", "share": 1, "price_per_hour": breakeven_price(self.m)}])
        self.assertAlmostEqual(pnl(m)["operating_profit"], 0, delta=1e-3)

    def test_breakeven_utilisation(self):
        u = breakeven_utilisation(self.m)
        m = dict(self.m, utilisation=u)
        self.assertAlmostEqual(pnl(m)["operating_profit"], 0, delta=1e-3)

    def test_calibration_costs_money(self):
        a = pnl(self.m)["operating_profit"]
        b = pnl(dict(self.m, calibration_hours_per_day=6))["operating_profit"]
        self.assertLess(b, a)

    def test_tier_shares(self):
        with self.assertRaises(ValueError):
            pnl(dict(self.m, tiers=[{"name": "x", "share": 0.5, "price_per_hour": 1}]))

    def test_sensitivity_signs(self):
        s = sensitivity(self.m)
        self.assertLess(s["prices"][0], 0); self.assertGreater(s["prices"][1], 0)
        self.assertGreater(s["opex"][0], 0)


if __name__ == "__main__":
    unittest.main()
