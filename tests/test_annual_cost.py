from qpu_pnl.model import annual_cost


def test_depreciation_is_the_capex_spread_over_each_assets_life():
    machine = {"capex": [{"cost": 12000, "years": 3}, {"cost": 4000, "years": 4}],
               "opex": {"power": 1000, "staff": 500}}
    cost = annual_cost(machine)
    assert cost["depreciation"] == 12000 / 3 + 4000 / 4
    assert cost["opex"] == 1500
    assert cost["total"] == 12000 / 3 + 4000 / 4 + 1500


def test_a_machine_with_no_capex_or_opex_costs_nothing():
    cost = annual_cost({})
    assert cost == {"depreciation": 0, "opex": 0, "total": 0}
