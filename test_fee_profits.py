"""Unit checks for the airline fee profit calculations.

Run: python3 -m unittest test_fee_profits -v
No network: these test the build_* functions only, not the live EDGAR
pull (the Big 4 split is tested against a fixed EDGAR fixture).
"""
import unittest

from fee_profits import (
    BTS,
    ERAS,
    HANDLING_COST_RATES,
    build_big4_vs_rest,
    build_cumulative,
    build_cushion,
    build_eras,
    build_margin_bridge,
    build_mix,
    build_net_bridge,
    build_per_airline,
    build_rolling,
    build_yoy,
    build_rows,
    build_sensitivity,
    majority_threshold_rate,
)

# EDGAR Big 4 rows as pulled live (ticker, year, revenue $B, op income $B);
# duplicated here so the split tests need no network.
BIG4_FIXTURE = [
    ("DAL", 2023, 58.05, 5.52), ("UAL", 2023, 53.72, 4.21),
    ("AAL", 2023, 52.79, 3.03), ("LUV", 2023, 26.09, 0.22),
    ("DAL", 2024, 61.64, 6.00), ("UAL", 2024, 57.06, 5.10),
    ("AAL", 2024, 54.21, 2.61), ("LUV", 2024, 27.48, 0.32),
    ("DAL", 2025, 63.36, 5.82), ("UAL", 2025, 59.07, 4.71),
    ("AAL", 2025, 54.63, 1.47), ("LUV", 2025, 28.06, 0.43),
]


class TestBuildRows(unittest.TestCase):
    def setUp(self):
        self.rows = build_rows()

    def test_series_is_continuous_2019_2025(self):
        self.assertEqual([r["year"] for r in self.rows],
                         list(range(2019, 2026)))

    def test_fees_are_baggage_plus_change(self):
        for raw, row in zip(BTS, self.rows):
            self.assertAlmostEqual(
                row["reported_fees_total_$B"], raw[4] + raw[5], places=1)

    def test_ex_fee_is_op_minus_fees(self):
        for row in self.rows:
            self.assertAlmostEqual(
                row["op_profit_ex_fees_$B"],
                row["operating_profit_$B"] - row["reported_fees_total_$B"],
                places=1)

    def test_2022_extreme_case(self):
        r = next(r for r in self.rows if r["year"] == 2022)
        self.assertEqual(r["fees_share_of_op_profit_%"], 98.7)
        self.assertEqual(r["op_profit_ex_fees_$B"], 0.1)

    def test_loss_years_have_no_profit_share(self):
        for yr in (2020, 2021):
            r = next(r for r in self.rows if r["year"] == yr)
            self.assertEqual(r["fees_share_of_op_profit_%"], "")


class TestFeeMix(unittest.TestCase):
    def setUp(self):
        self.mix = build_mix(build_rows())

    def test_shares_sum_to_100(self):
        for m in self.mix:
            self.assertAlmostEqual(
                m["baggage_share_of_fees_%"] + m["change_share_of_fees_%"],
                100.0, places=1)

    def test_2025_mix_flip(self):
        m = next(m for m in self.mix if m["year"] == 2025)
        self.assertEqual(m["baggage_vs_2019_%"], 27.6)
        self.assertEqual(m["change_vs_2019_%"], -60.7)
        self.assertEqual(m["baggage_share_of_fees_%"], 87.1)


class TestSensitivity(unittest.TestCase):
    def setUp(self):
        self.rows = build_rows()
        self.sens = build_sensitivity(self.rows)
        self.by = {}
        for s in self.sens:
            self.by.setdefault(s["year"], {})[
                s["handling_cost_%_of_baggage_fees"]] = s

    def test_shape(self):
        self.assertEqual(len(self.sens),
                         len(self.rows) * len(HANDLING_COST_RATES))

    def test_zero_rate_matches_flat_expense_cut(self):
        for row in self.rows:
            s = self.by[row["year"]][0]
            self.assertAlmostEqual(s["net_fee_contribution_$B"],
                                   row["reported_fees_total_$B"], places=2)
            self.assertAlmostEqual(s["op_profit_ex_net_fees_$B"],
                                   row["op_profit_ex_fees_$B"], places=1)

    def test_higher_cost_means_lower_net_and_higher_adjusted_profit(self):
        for yr, by_rate in self.by.items():
            nets = [by_rate[r]["net_fee_contribution_$B"]
                    for r in HANDLING_COST_RATES]
            adj = [by_rate[r]["op_profit_ex_net_fees_$B"]
                   for r in HANDLING_COST_RATES]
            self.assertEqual(nets, sorted(nets, reverse=True))
            self.assertEqual(adj, sorted(adj))

    def test_2025_at_50_percent_hand_math(self):
        # fees 8.5 - 50% x baggage 7.4 = 4.8 net; 11.4 - 4.8 = 6.6 adjusted
        s = self.by[2025][50]
        self.assertAlmostEqual(s["assumed_handling_cost_$B"], 3.7, places=2)
        self.assertAlmostEqual(s["net_fee_contribution_$B"], 4.8, places=2)
        self.assertAlmostEqual(s["op_profit_ex_net_fees_$B"], 6.6, places=2)
        self.assertAlmostEqual(s["net_fees_share_of_op_profit_%"], 42.1,
                               places=1)

    def test_2022_at_50_percent_hand_math(self):
        # fees 7.8 - 50% x baggage 6.8 = 4.4 net; 7.9 - 4.4 = 3.5 adjusted
        s = self.by[2022][50]
        self.assertAlmostEqual(s["net_fee_contribution_$B"], 4.4, places=2)
        self.assertAlmostEqual(s["op_profit_ex_net_fees_$B"], 3.5, places=2)

    def test_loss_years_have_no_net_share(self):
        for yr in (2020, 2021):
            for s in self.by[yr].values():
                self.assertEqual(s["net_fees_share_of_op_profit_%"], "")

    def test_majority_thresholds(self):
        by_year = {r["year"]: r for r in self.rows}
        # (8.5 - 5.7) / 7.4 = 37.8%; (8.2 - 6.6) / 7.1 = 22.5%
        self.assertAlmostEqual(majority_threshold_rate(by_year[2025]),
                               37.8, places=1)
        self.assertAlmostEqual(majority_threshold_rate(by_year[2023]),
                               22.5, places=1)
        self.assertIsNone(majority_threshold_rate(by_year[2020]))

    def test_threshold_actually_crosses_half(self):
        # At each profit year's threshold rate, net share should be ~50%.
        for row in self.rows:
            rate = majority_threshold_rate(row)
            if rate is None or not (0 <= rate <= 100):
                continue
            s = build_sensitivity([row], rates=(rate,))[0]
            self.assertAlmostEqual(s["net_fees_share_of_op_profit_%"],
                                   50.0, delta=1.0)


class TestCumulativeAndEras(unittest.TestCase):
    def setUp(self):
        self.rows = build_rows()
        self.cum = build_cumulative(self.rows)
        self.eras = {e["era"]: e for e in build_eras(self.rows)}

    def test_cumulative_shape_and_gap_identity(self):
        self.assertEqual(len(self.cum), len(self.rows))
        for c, row in zip(self.cum, self.rows):
            self.assertEqual(c["year"], row["year"])
        last = self.cum[-1]
        # gap between cumulative op and cumulative ex-fee op IS cum fees
        self.assertAlmostEqual(
            last["cumulative_op_profit_$B"]
            - last["cumulative_op_profit_ex_fees_$B"],
            last["cumulative_fees_$B"], places=1)

    def test_full_period_hand_math(self):
        last = self.cum[-1]
        self.assertEqual(last["cumulative_fees_$B"], 51.1)
        self.assertEqual(last["cumulative_op_profit_$B"], 3.0)
        self.assertEqual(last["cumulative_net_income_$B"], -0.9)
        self.assertEqual(last["cumulative_op_profit_ex_fees_$B"], -48.1)

    def test_cumulative_fees_monotonic_and_trough(self):
        fees = [c["cumulative_fees_$B"] for c in self.cum]
        self.assertEqual(fees, sorted(fees))
        trough = min(self.cum, key=lambda c: c["cumulative_op_profit_$B"])
        self.assertEqual(trough["year"], 2021)
        self.assertEqual(trough["cumulative_op_profit_$B"], -43.0)

    def test_era_totals_match_yearly_rows(self):
        self.assertEqual([e for e in self.eras], [e[0] for e in ERAS])
        for label, years in ERAS:
            sel = [r for r in self.rows if r["year"] in years]
            e = self.eras[label]
            self.assertAlmostEqual(
                e["operating_profit_$B"],
                round(sum(r["operating_profit_$B"] for r in sel), 1),
                places=1)
            self.assertAlmostEqual(
                e["reported_fees_total_$B"],
                round(sum(r["reported_fees_total_$B"] for r in sel), 1),
                places=1)
            self.assertAlmostEqual(
                e["op_profit_ex_fees_$B"],
                round(e["operating_profit_$B"]
                      - e["reported_fees_total_$B"], 1), places=1)

    def test_recovery_era_hand_math(self):
        rec = self.eras["2023-2025"]
        self.assertEqual(rec["operating_profit_$B"], 38.1)
        self.assertEqual(rec["reported_fees_total_$B"], 25.0)
        self.assertEqual(rec["fees_share_of_op_profit_%"], 65.6)
        self.assertEqual(rec["op_profit_ex_fees_$B"], 13.1)
        self.assertEqual(rec["net_income_$B"], 20.5)

    def test_loss_era_has_no_profit_share(self):
        self.assertEqual(self.eras["2020-2021"]["operating_profit_$B"], -63.8)
        self.assertEqual(self.eras["2020-2021"]["fees_share_of_op_profit_%"], "")

    def test_single_year_eras_match_rows(self):
        for yr in (2019, 2022):
            e = self.eras[str(yr)]
            r = next(r for r in self.rows if r["year"] == yr)
            self.assertEqual(e["operating_profit_$B"],
                             r["operating_profit_$B"])
            self.assertEqual(e["reported_fees_total_$B"],
                             r["reported_fees_total_$B"])


class TestPerAirline(unittest.TestCase):
    def setUp(self):
        self.rows = build_rows()
        self.pa = build_per_airline(self.rows)
        self.by_year = {p["year"]: p for p in self.pa}

    def test_shape_matches_rows(self):
        self.assertEqual(len(self.pa), len(self.rows))
        for p, row in zip(self.pa, self.rows):
            self.assertEqual(p["year"], row["year"])
            self.assertEqual(p["airlines_reporting"],
                             row["airlines_reporting"])

    def test_per_airline_times_count_recovers_totals(self):
        for p, row in zip(self.pa, self.rows):
            n = row["airlines_reporting"]
            self.assertAlmostEqual(
                p["op_profit_per_airline_$B"] * n,
                row["operating_profit_$B"], delta=0.02)
            self.assertAlmostEqual(
                p["fees_per_airline_$B"] * n,
                row["reported_fees_total_$B"], delta=0.02)
            self.assertAlmostEqual(
                p["revenue_per_airline_$B"] * n,
                row["operating_revenue_$B"], delta=0.02)

    def test_ex_fee_identity_per_airline(self):
        for p in self.pa:
            self.assertAlmostEqual(
                p["op_profit_per_airline_$B"]
                - p["fees_per_airline_$B"],
                p["op_profit_ex_fees_per_airline_$B"], delta=0.002)

    def test_2019_hand_math(self):
        p = self.by_year[2019]
        # 196.2/21, 20.8/21, 12.2/21, 8.6/21
        self.assertAlmostEqual(p["revenue_per_airline_$B"], 9.343,
                               places=3)
        self.assertAlmostEqual(p["op_profit_per_airline_$B"], 0.990,
                               places=3)
        self.assertAlmostEqual(
            p["op_profit_ex_fees_per_airline_$B"], 0.581, places=3)
        self.assertAlmostEqual(p["fees_per_airline_$B"], 0.410, places=3)
        self.assertEqual(p["op_profit_per_airline_vs_2019_%"], 0.0)
        self.assertEqual(p["fees_per_airline_vs_2019_%"], 0.0)

    def test_2025_hand_math_and_vs_2019(self):
        p = self.by_year[2025]
        # 252.6/25, 11.4/25, 2.9/25, 8.5/25
        self.assertAlmostEqual(p["revenue_per_airline_$B"], 10.104,
                               places=3)
        self.assertAlmostEqual(p["op_profit_per_airline_$B"], 0.456,
                               places=3)
        self.assertAlmostEqual(
            p["op_profit_ex_fees_per_airline_$B"], 0.116, places=3)
        self.assertAlmostEqual(p["fees_per_airline_$B"], 0.340, places=3)
        self.assertEqual(p["op_profit_per_airline_vs_2019_%"], -54.0)
        self.assertEqual(p["fees_per_airline_vs_2019_%"], -17.0)

    def test_2022_ex_fee_per_airline_is_near_zero(self):
        # 0.1 ex-fee profit spread over 25 carriers
        self.assertAlmostEqual(
            self.by_year[2022]["op_profit_ex_fees_per_airline_$B"],
            0.004, places=3)

    def test_fees_per_airline_fell_while_op_share_rose(self):
        # The v6 point: fees per carrier are lower in 2025 than 2019
        # even though fees are a larger share of operating profit.
        r19 = next(r for r in self.rows if r["year"] == 2019)
        r25 = next(r for r in self.rows if r["year"] == 2025)
        self.assertLess(self.by_year[2025]["fees_per_airline_$B"],
                        self.by_year[2019]["fees_per_airline_$B"])
        self.assertGreater(r25["fees_share_of_op_profit_%"],
                           r19["fees_share_of_op_profit_%"])


class TestBig4VsRest(unittest.TestCase):
    def setUp(self):
        self.rows = build_rows()
        self.split = build_big4_vs_rest(self.rows, BIG4_FIXTURE)
        self.by_year = {s["year"]: s for s in self.split}

    def test_only_years_in_both_sources(self):
        self.assertEqual([s["year"] for s in self.split], [2023, 2024, 2025])
        for s in self.split:
            self.assertEqual(s["big4_carriers"], 4)

    def test_big4_plus_rest_recovers_industry(self):
        for s in self.split:
            self.assertAlmostEqual(
                s["big4_revenue_$B"] + s["rest_revenue_$B"],
                s["industry_revenue_$B"], places=2)
            self.assertAlmostEqual(
                s["big4_op_profit_$B"] + s["rest_op_profit_$B"],
                s["industry_op_profit_$B"], places=2)
            row = next(r for r in self.rows if r["year"] == s["year"])
            self.assertEqual(s["rest_carriers_reporting"],
                             row["airlines_reporting"] - 4)

    def test_2025_hand_math(self):
        s = self.by_year[2025]
        # Big 4: 63.36+59.07+54.63+28.06 = 205.12; 5.82+4.71+1.47+0.43 = 12.43
        self.assertAlmostEqual(s["big4_revenue_$B"], 205.12, places=2)
        self.assertAlmostEqual(s["big4_op_profit_$B"], 12.43, places=2)
        self.assertEqual(s["big4_op_margin_%"], 6.1)
        self.assertEqual(s["big4_share_of_industry_revenue_%"], 81.2)
        self.assertEqual(s["big4_share_of_industry_op_profit_%"], 109.0)
        # Rest: 252.6-205.12 = 47.48; 11.4-12.43 = -1.03
        self.assertAlmostEqual(s["rest_revenue_$B"], 47.48, places=2)
        self.assertAlmostEqual(s["rest_op_profit_$B"], -1.03, places=2)
        self.assertEqual(s["rest_op_margin_%"], -2.2)
        self.assertEqual(s["rest_carriers_reporting"], 21)

    def test_2023_rest_barely_positive_2024_negative(self):
        s23 = self.by_year[2023]
        self.assertAlmostEqual(s23["big4_op_profit_$B"], 12.98, places=2)
        self.assertAlmostEqual(s23["rest_op_profit_$B"], 0.22, places=2)
        self.assertEqual(s23["big4_share_of_industry_op_profit_%"], 98.3)
        self.assertEqual(s23["rest_op_margin_%"], 0.5)
        s24 = self.by_year[2024]
        self.assertAlmostEqual(s24["rest_op_profit_$B"], -0.53, places=2)
        self.assertEqual(s24["big4_share_of_industry_op_profit_%"], 103.9)

    def test_profit_share_can_exceed_100(self):
        # Not an error: a share above 100% means the rest lost money.
        for yr in (2024, 2025):
            self.assertGreater(
                self.by_year[yr]["big4_share_of_industry_op_profit_%"], 100)
            self.assertLess(self.by_year[yr]["rest_op_profit_$B"], 0)

    def test_revenue_share_stable_near_81(self):
        shares = [s["big4_share_of_industry_revenue_%"] for s in self.split]
        self.assertTrue(all(80.0 < x < 82.0 for x in shares))

    def test_years_outside_industry_or_big4_are_skipped(self):
        extra = BIG4_FIXTURE + [("DAL", 2019, 47.0, 5.0),
                                 ("XXX", 2030, 1.0, 1.0)]
        split = build_big4_vs_rest(self.rows, extra)
        # 2019 has no full Big 4 set in the fixture but DAL alone would
        # aggregate; only assert the out-of-range year is dropped and
        # the three EDGAR years stay intact.
        self.assertNotIn(2030, [s["year"] for s in split])
        self.assertEqual(
            {s["year"]: s["big4_op_profit_$B"] for s in split
             if s["year"] in self.by_year},
            {y: s["big4_op_profit_$B"] for y, s in self.by_year.items()})


class TestMarginBridge(unittest.TestCase):
    def setUp(self):
        self.rows = build_rows()
        self.bridge = build_margin_bridge(self.rows)
        self.by_year = {b["year"]: b for b in self.bridge}

    def test_shape_matches_rows(self):
        self.assertEqual(len(self.bridge), len(self.rows))
        for b, row in zip(self.bridge, self.rows):
            self.assertEqual(b["year"], row["year"])
            self.assertEqual(b["op_margin_%"], row["op_margin_%"])
            self.assertEqual(b["op_margin_ex_fees_%"],
                             row["op_margin_ex_fees_%"])
            self.assertEqual(b["fee_margin_%"],
                             row["fees_share_of_revenue_%"])

    def test_margin_identity_within_rounding(self):
        # op margin = ex-fee margin + fee margin, up to the 0.1-pt
        # rounding of the source margins (2020 is off by exactly 0.1).
        for b in self.bridge:
            self.assertAlmostEqual(
                b["op_margin_ex_fees_%"] + b["fee_margin_%"],
                b["op_margin_%"], delta=0.15)

    def test_2019_changes_are_zero(self):
        b = self.by_year[2019]
        self.assertEqual(b["op_margin_change_vs_2019_pts"], 0.0)
        self.assertEqual(b["ex_fee_margin_change_vs_2019_pts"], 0.0)
        self.assertEqual(b["fee_margin_change_vs_2019_pts"], 0.0)

    def test_2025_hand_math(self):
        b = self.by_year[2025]
        self.assertEqual(b["op_margin_%"], 4.5)
        self.assertEqual(b["op_margin_ex_fees_%"], 1.1)
        self.assertEqual(b["fee_margin_%"], 3.4)
        self.assertEqual(b["op_margin_change_vs_2019_pts"], -6.1)
        self.assertEqual(b["ex_fee_margin_change_vs_2019_pts"], -5.1)
        self.assertEqual(b["fee_margin_change_vs_2019_pts"], -1.0)

    def test_component_changes_sum_to_total_change(self):
        # Exact for the 2019->2025 endpoint; within rounding elsewhere.
        for b in self.bridge:
            self.assertAlmostEqual(
                b["ex_fee_margin_change_vs_2019_pts"]
                + b["fee_margin_change_vs_2019_pts"],
                b["op_margin_change_vs_2019_pts"], delta=0.15)
        b = self.by_year[2025]
        self.assertEqual(
            b["ex_fee_margin_change_vs_2019_pts"]
            + b["fee_margin_change_vs_2019_pts"],
            b["op_margin_change_vs_2019_pts"])

    def test_ex_fee_supplies_most_of_the_decline(self):
        b = self.by_year[2025]
        share = (-b["ex_fee_margin_change_vs_2019_pts"]
                 / -b["op_margin_change_vs_2019_pts"] * 100)
        self.assertAlmostEqual(share, 83.6, places=1)
        self.assertGreater(
            -b["ex_fee_margin_change_vs_2019_pts"],
            -b["fee_margin_change_vs_2019_pts"])

    def test_2022_margin_was_entirely_fees(self):
        b = self.by_year[2022]
        self.assertEqual(b["op_margin_%"], 3.7)
        self.assertEqual(b["op_margin_ex_fees_%"], 0.0)
        self.assertEqual(b["fee_margin_%"], 3.7)


class TestCushion(unittest.TestCase):
    def setUp(self):
        self.rows = build_rows()
        self.cushion = build_cushion(self.rows)
        self.by_year = {c["year"]: c for c in self.cushion}

    def test_shape_and_identity(self):
        self.assertEqual(len(self.cushion), len(self.rows))
        for c, row in zip(self.cushion, self.rows):
            self.assertEqual(c["year"], row["year"])
            # cushion + fees = reported operating profit, exactly
            self.assertAlmostEqual(
                c["cushion_ex_fee_op_profit_$B"]
                + c["reported_fees_total_$B"],
                c["operating_profit_$B"], places=1)
            # break-even fees = fees - operating profit
            self.assertAlmostEqual(
                c["breakeven_fees_$B"],
                round(c["reported_fees_total_$B"]
                      - c["operating_profit_$B"], 1), places=1)

    def test_2019_cushion_exceeds_all_fees(self):
        c = self.by_year[2019]
        # cushion 20.8 - 8.6 = 12.2; 12.2 / 8.6 = 141.9%
        self.assertEqual(c["cushion_ex_fee_op_profit_$B"], 12.2)
        self.assertEqual(c["cushion_as_%_of_fees"], 141.9)
        self.assertEqual(c["breakeven_fees_$B"], -12.2)
        self.assertEqual(c["breakeven_fees_x_actual"], "")
        self.assertEqual(c["status"], "profitable ex fees")

    def test_2025_hand_math(self):
        c = self.by_year[2025]
        # cushion 11.4 - 8.5 = 2.9; 2.9 / 8.5 = 34.1%
        self.assertEqual(c["cushion_ex_fee_op_profit_$B"], 2.9)
        self.assertEqual(c["cushion_as_%_of_fees"], 34.1)
        self.assertEqual(c["breakeven_fees_$B"], -2.9)
        self.assertEqual(c["status"], "profitable ex fees")

    def test_2022_cushion_is_near_zero(self):
        c = self.by_year[2022]
        self.assertEqual(c["cushion_ex_fee_op_profit_$B"], 0.1)
        self.assertEqual(c["cushion_as_%_of_fees"], 1.3)

    def test_loss_years_breakeven_multiples(self):
        c20 = self.by_year[2020]
        # break-even fees 50.2 = 13.57x the 3.7 collected
        self.assertEqual(c20["breakeven_fees_$B"], 50.2)
        self.assertEqual(c20["breakeven_fees_x_actual"], 13.57)
        self.assertEqual(c20["cushion_as_%_of_fees"], "")
        self.assertEqual(c20["status"], "loss even with fees")
        c21 = self.by_year[2021]
        self.assertEqual(c21["breakeven_fees_$B"], 23.3)
        self.assertEqual(c21["breakeven_fees_x_actual"], 3.88)
        self.assertEqual(c21["status"], "loss even with fees")

    def test_statuses_cover_all_years(self):
        statuses = {c["year"]: c["status"] for c in self.cushion}
        self.assertEqual(statuses[2020], "loss even with fees")
        self.assertEqual(statuses[2021], "loss even with fees")
        for yr in (2019, 2022, 2023, 2024, 2025):
            self.assertEqual(statuses[yr], "profitable ex fees")

    def test_cushion_share_fell_and_2022_is_the_thinnest(self):
        self.assertLess(self.by_year[2025]["cushion_as_%_of_fees"],
                        self.by_year[2019]["cushion_as_%_of_fees"])
        profit_years = [c for c in self.cushion
                        if c["cushion_as_%_of_fees"] != ""]
        thinnest = min(profit_years, key=lambda c: c["cushion_as_%_of_fees"])
        self.assertEqual(thinnest["year"], 2022)


class TestNetBridge(unittest.TestCase):
    def setUp(self):
        self.rows = build_rows()
        self.bridge = build_net_bridge(self.rows)
        self.by_year = {n["year"]: n for n in self.bridge}

    def test_shape_and_drag_identity(self):
        self.assertEqual(len(self.bridge), len(self.rows))
        for n, row in zip(self.bridge, self.rows):
            self.assertEqual(n["year"], row["year"])
            # drag + net income = operating profit, exactly
            self.assertAlmostEqual(
                n["below_line_drag_$B"] + n["net_income_$B"],
                n["operating_profit_$B"], places=1)
            # ex-fee net = ex-fee operating profit - drag
            self.assertAlmostEqual(
                n["net_income_ex_fees_$B"],
                round(row["op_profit_ex_fees_$B"]
                      - n["below_line_drag_$B"], 1), places=1)

    def test_2019_hand_math(self):
        n = self.by_year[2019]
        # drag 20.8 - 14.8 = 6.0 (28.8% of op); net ex fees 14.8 - 8.6 = 6.2
        self.assertEqual(n["below_line_drag_$B"], 6.0)
        self.assertEqual(n["below_line_drag_as_%_of_op_profit"], 28.8)
        self.assertEqual(n["net_income_ex_fees_$B"], 6.2)
        self.assertEqual(n["net_margin_%"], 7.5)
        self.assertEqual(n["net_margin_ex_fees_%"], 3.2)
        self.assertEqual(n["fees_minus_net_income_$B"], -6.2)

    def test_2025_hand_math(self):
        n = self.by_year[2025]
        # drag 11.4 - 6.0 = 5.4 (47.4% of op); net ex fees 6.0 - 8.5 = -2.5
        self.assertEqual(n["below_line_drag_$B"], 5.4)
        self.assertEqual(n["below_line_drag_as_%_of_op_profit"], 47.4)
        self.assertEqual(n["net_income_ex_fees_$B"], -2.5)
        self.assertEqual(n["net_margin_%"], 2.4)
        self.assertEqual(n["net_margin_ex_fees_%"], -1.0)
        self.assertEqual(n["fees_minus_net_income_$B"], 2.5)

    def test_ex_fee_net_negative_in_every_recent_profit_year(self):
        for yr in (2022, 2023, 2024, 2025):
            self.assertLess(self.by_year[yr]["net_income_ex_fees_$B"], 0)

    def test_2019_is_only_profit_year_positive_ex_fees_net(self):
        positive = [n["year"] for n in self.bridge
                    if n["operating_profit_$B"] > 0
                    and n["net_income_ex_fees_$B"] > 0]
        self.assertEqual(positive, [2019])

    def test_loss_years_drag_is_negative_and_has_no_share(self):
        for yr, drag in ((2020, -11.5), (2021, -14.5)):
            n = self.by_year[yr]
            self.assertEqual(n["below_line_drag_$B"], drag)
            self.assertEqual(n["below_line_drag_as_%_of_op_profit"], "")
            # net loss smaller in magnitude than the operating loss
            self.assertGreater(n["net_income_$B"],
                               n["operating_profit_$B"])

    def test_drag_share_rose_while_drag_dollars_fell(self):
        self.assertLess(self.by_year[2025]["below_line_drag_$B"],
                        self.by_year[2019]["below_line_drag_$B"])
        self.assertGreater(
            self.by_year[2025]["below_line_drag_as_%_of_op_profit"],
            self.by_year[2019]["below_line_drag_as_%_of_op_profit"])


class TestRolling(unittest.TestCase):
    def setUp(self):
        self.rows = build_rows()
        self.rolling = build_rolling(self.rows)
        self.by_window = {r["window"]: r for r in self.rolling}

    def test_shape_and_window_labels(self):
        # 7 yearly rows, window 3 -> 5 overlapping windows
        self.assertEqual(len(self.rolling), len(self.rows) - 2)
        self.assertEqual([r["window"] for r in self.rolling],
                         ["2019-2021", "2020-2022", "2021-2023",
                          "2022-2024", "2023-2025"])
        for r in self.rolling:
            self.assertEqual(r["years"], 3)
            self.assertEqual(r["end_year"], int(r["window"][-4:]))

    def test_window_totals_match_yearly_rows(self):
        for r in self.rolling:
            start = int(r["window"][:4])
            span = [row for row in self.rows
                    if start <= row["year"] <= r["end_year"]]
            self.assertEqual(len(span), 3)
            for key in ("operating_revenue_$B", "operating_profit_$B",
                        "net_income_$B", "reported_fees_total_$B"):
                self.assertAlmostEqual(
                    r[key], round(sum(x[key] for x in span), 1), places=1)
            self.assertAlmostEqual(
                r["op_profit_ex_fees_$B"],
                round(r["operating_profit_$B"]
                      - r["reported_fees_total_$B"], 1), places=1)

    def test_2021_2023_positive_but_negative_ex_fees(self):
        r = self.by_window["2021-2023"]
        # op -17.3 + 7.9 + 13.2 = 3.8; fees 6.0 + 7.8 + 8.2 = 22.0
        self.assertEqual(r["operating_profit_$B"], 3.8)
        self.assertEqual(r["reported_fees_total_$B"], 22.0)
        self.assertEqual(r["op_profit_ex_fees_$B"], -18.2)
        self.assertEqual(r["fees_share_of_op_profit_%"], 578.9)

    def test_first_window_positive_ex_fees_is_2022_2024(self):
        positive = [r["window"] for r in self.rolling
                    if r["op_profit_ex_fees_$B"] > 0]
        self.assertEqual(positive, ["2022-2024", "2023-2025"])
        r = self.by_window["2022-2024"]
        # op 7.9 + 13.2 + 13.5 = 34.6; fees 7.8 + 8.2 + 8.3 = 24.3
        self.assertEqual(r["operating_profit_$B"], 34.6)
        self.assertEqual(r["op_profit_ex_fees_$B"], 10.3)
        self.assertEqual(r["fees_share_of_op_profit_%"], 70.2)

    def test_latest_window_matches_recovery_era(self):
        r = self.by_window["2023-2025"]
        self.assertEqual(r["operating_profit_$B"], 38.1)
        self.assertEqual(r["reported_fees_total_$B"], 25.0)
        self.assertEqual(r["op_profit_ex_fees_$B"], 13.1)
        self.assertEqual(r["fees_share_of_op_profit_%"], 65.6)
        self.assertEqual(r["op_margin_%"], 5.2)
        self.assertEqual(r["op_margin_ex_fees_%"], 1.8)

    def test_loss_windows_have_no_profit_share(self):
        for label in ("2019-2021", "2020-2022"):
            r = self.by_window[label]
            self.assertLess(r["operating_profit_$B"], 0)
            self.assertEqual(r["fees_share_of_op_profit_%"], "")

    def test_window_parameter_is_respected(self):
        two = build_rolling(self.rows, window=2)
        self.assertEqual(len(two), len(self.rows) - 1)
        self.assertEqual(two[0]["window"], "2019-2020")
        # op 20.8 + -46.5 = -25.7; fees 8.6 + 3.7 = 12.3
        self.assertEqual(two[0]["operating_profit_$B"], -25.7)
        self.assertEqual(two[0]["op_profit_ex_fees_$B"], -38.0)

class TestYoy(unittest.TestCase):
    def setUp(self):
        self.rows = build_rows()
        self.yoy = build_yoy(self.rows)
        self.by_year = {r["year"]: r for r in self.yoy}

    def test_shape(self):
        self.assertEqual(len(self.yoy), len(self.rows) - 1)
        self.assertEqual([r["year"] for r in self.yoy],
                         [2020, 2021, 2022, 2023, 2024, 2025])
        for r in self.yoy:
            self.assertEqual(r["prev_year"], r["year"] - 1)

    def test_identity_holds_every_year(self):
        for r in self.yoy:
            self.assertAlmostEqual(
                r["fees_change_$B"] + r["op_profit_ex_fees_change_$B"],
                r["op_profit_change_$B"], places=1)

    def test_2020_collapse_was_mostly_ex_fee(self):
        r = self.by_year[2020]
        # op 20.8 -> -46.5 (-67.3); fees 8.6 -> 3.7 (-4.9); ex 12.2 -> -50.2 (-62.4)
        self.assertEqual(r["op_profit_change_$B"], -67.3)
        self.assertEqual(r["fees_change_$B"], -4.9)
        self.assertEqual(r["op_profit_ex_fees_change_$B"], -62.4)
        self.assertEqual(r["revenue_change_$B"], -118.9)
        self.assertEqual(r["driver"], "ex-fee drove")

    def test_2022_rebound_was_mostly_ex_fee(self):
        r = self.by_year[2022]
        # op -17.3 -> 7.9 (+25.2); fees +1.8; ex -23.3 -> 0.1 (+23.4)
        self.assertEqual(r["op_profit_change_$B"], 25.2)
        self.assertEqual(r["fees_change_$B"], 1.8)
        self.assertEqual(r["op_profit_ex_fees_change_$B"], 23.4)
        self.assertEqual(r["driver"], "ex-fee drove")

    def test_2025_fell_despite_fees_rising(self):
        r = self.by_year[2025]
        # op 13.5 -> 11.4 (-2.1); fees 8.3 -> 8.5 (+0.2); ex 5.2 -> 2.9 (-2.3)
        self.assertEqual(r["op_profit_change_$B"], -2.1)
        self.assertEqual(r["fees_change_$B"], 0.2)
        self.assertEqual(r["op_profit_ex_fees_change_$B"], -2.3)
        self.assertTrue(r["driver"].startswith("offset"))

    def test_fees_rose_every_year_from_2021_but_never_much(self):
        for yr in (2021, 2022, 2023, 2024, 2025):
            self.assertGreater(self.by_year[yr]["fees_change_$B"], 0)
            self.assertLessEqual(self.by_year[yr]["fees_change_$B"], 2.3)
        for yr in (2022, 2023, 2024, 2025):
            self.assertLessEqual(self.by_year[yr]["fees_change_$B"], 1.8)

    def test_ex_fee_abs_move_exceeds_fees_abs_move_every_year(self):
        for r in self.yoy:
            self.assertGreater(abs(r["op_profit_ex_fees_change_$B"]),
                               abs(r["fees_change_$B"]))



if __name__ == "__main__":
    unittest.main()
