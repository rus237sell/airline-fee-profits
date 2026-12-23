"""How much of U.S. airline operating profit is really fees?

Uses Bureau of Transportation Statistics (BTS) annual releases for all U.S.
scheduled passenger airlines. BTS reports exactly two passenger fees as
separate line items: baggage fees and reservation change fees. Seat
selection, food, and other ancillary revenue are bundled into other
categories and cannot be identified separately, so the fee totals here
are a floor for total ancillary revenue, not the whole thing.

Counterfactual: subtract the reported fees from operating profit, holding
expenses flat. That is an upper bound on the fees' profit contribution --
checked bags do cost something to handle and carry, and BTS does not
split that cost out. Read the ex-fee profit as "profit if the fee revenue
vanished and nothing else changed," not as a precise segment P&L.

Second cut: operating margins for the Big 4 carriers (Delta, United,
American, Southwest) pulled live from SEC EDGAR company facts (10-K
filings), to show how thin the underlying business runs.

Third cut: the fee mix itself. Baggage and change fees are tracked
separately (fee_mix.csv / fee_mix.png) because they moved in opposite
directions after 2019 -- change fees collapsed when most large carriers
dropped them on standard tickets in 2020 and never came back, while
baggage fees kept climbing. The headline fee total hides that split.

Fourth cut (v4): the handling-cost sensitivity. The flat-expense
counterfactual is stress-tested by assuming handling a checked bag costs
0 / 25 / 50 / 75% of the baggage fee collected (change fees carry no
comparable handling cost). If the fees vanished, that handling cost
would vanish too, so the net fee contribution is fees minus the avoided
cost, and adjusted ex-fee profit is operating profit minus that net
contribution (sensitivity.csv / sensitivity.png). This turns the single
upper-bound number into a range and shows at what assumed cost rate the
"net fees are a majority of operating profit" reading stops holding.

Fifth cut (v5): the cumulative / era lens. Single-year shares hide what
the pandemic did to the period total: yearly rows are cumulated
(cumulative.csv / cumulative.png) and grouped into eras (eras.csv --
2019, the 2020-2021 loss years, 2022, and the 2023-2025 recovery).
Over 2019-2025 the industry collected $51.1B of reported fees against
just $3.0B of cumulative operating profit and -$0.9B of cumulative net
income, so the ex-fee cumulative operating result is -$48.1B: the fee
lines are not just a share of one good year, they are most of the
bridge between a deeply loss-making seven years and a barely positive
one. The recovery era alone is cleaner: 2023-2025 fees were $25.0B,
65.6% of the $38.1B operating profit for those three years.

Sixth cut (v6): the per-airline lens. The reporting count moved from
21 carriers in 2019 to 25 in 2025, so industry totals mix a scale
change with a performance change. Dividing by airlines_reporting
(per_airline.csv / per_airline.png) separates them: revenue per
airline in 2025 ($10.10B) is 8.1% above 2019 ($9.34B), so scale has
recovered, but operating profit per airline ($0.456B) is 54.0% below
2019 ($0.990B) and ex-fee operating profit per airline has fallen
from $0.581B to $0.116B. Fees per airline actually fell 17.0%
($0.410B to $0.340B) -- the fee share of profit rose not because fees
per carrier grew, but because ex-fee profit per carrier collapsed.

Seventh cut (v7): the Big 4 vs rest-of-industry split. The Big 4 EDGAR
table was only ever printed as margin context; here it is joined to the
BTS industry totals (build_big4_vs_rest, big4_vs_rest.csv /
big4_vs_rest.png), so the rest of the industry is the implied residual
(industry minus Big 4). The residual is approximate -- the two sources
define revenue slightly differently -- but the gap is far larger than
any definition difference: the Big 4 took about 81% of revenue in each
of 2023-2025 yet 98.3% of operating profit in 2023, 103.9% in 2024 and
109.0% in 2025, so the other reporting carriers combined earned
$0.22B in 2023 and lost money in both 2024 (-$0.53B, -1.1% margin) and
2025 (-$1.03B, -2.2% margin). The industry profit the fees are compared
against is, in other words, entirely a Big 4 profit; BTS does not split
fees by carrier, so the rest's ex-fee result cannot be computed here.

Eighth cut (v8): the margin bridge. Operating margin is exactly the
ex-fee margin plus fees as a share of revenue, so the margin change
since 2019 splits into the two parts with nothing left over
(build_margin_bridge, margin_bridge.csv / margin_bridge.png).
From 2019 to 2025 the reported margin fell 6.1 points (10.6% to
4.5%): the ex-fee margin supplied 5.1 points of that fall (6.2% to
1.1%, 83.6% of the decline) and the fee margin supplied the other
1.0 point (4.4% to 3.4%), because fees grew more slowly than revenue.
The margin did not fall mainly because the fee line weakened; it fell
because the business underneath the fees weakened far more. In 2022
the bridge is the extreme case: the 3.7% reported margin was 0.0
points ex fees plus 3.7 points of fees.

Ninth cut (v9): the break-even cushion. Operating profit is exactly
ex-fee profit plus fees, so the ex-fee profit is the cushion: in a
profit year it is how far fees could fall, in dollars, before the
industry hits zero operating profit (build_cushion, cushion.csv /
cushion.png). In 2019 the cushion was $12.2B, 141.9% of that year's
fees -- the industry could have lost every fee dollar and still
earned $12.2B. By 2025 the cushion was $2.9B, just 34.1% of fees,
and in 2022 it was $0.1B (1.3% of fees): a 1.3% fee decline would
have erased the year's operating profit. The loss years read from
the other side, as the break-even fee level (-ex-fee profit): 2020
needed $50.2B of fees to break even, 13.57x the $3.7B collected,
and 2021 needed $23.3B, 3.88x the $6.0B collected.

Tenth cut (v10): the net-income bridge. Every earlier cut stops at
operating profit, but net income is what is left after the below-the-
line drag (interest, taxes and other non-operating items, net):
net income = operating profit - drag, so ex-fee net income is
exactly ex-fee operating profit minus the same drag
(build_net_bridge, net_bridge.csv / net_bridge.png). The drag was
$6.0B in 2019 (28.8% of operating profit) and $5.4B in 2025 (47.4%
of a much smaller operating profit). Applying it flips the recent
profit years below zero on a net basis: ex-fee net income is
-$6.2B in 2022, -$0.4B in 2023, -$1.6B in 2024 and -$2.5B in 2025,
and 2019 (+$6.2B) is the only profit year in the series that stays
positive ex fees after the drag. In the loss years the drag is
negative (-$11.5B in 2020, -$14.5B in 2021): below-the-line items
partly offset the operating loss, so the net loss was smaller than
the operating loss. The flat-expense caveat applies unchanged --
this holds the drag fixed when the fees are removed.

Eleventh cut (v11): the rolling three-year lens. Single years are
noisy -- 2020-2021 are pandemic outliers and 2022 is a near-zero
ex-fee year -- so the series is also summed over every overlapping
three-year window (build_rolling, rolling.csv / rolling.png).
The window view changes the timing of the recovery: the
2021-2023 window earned $3.8B of operating profit in total, yet
was still -$18.2B ex fees (fees were 578.9% of that window's
operating profit, because the 2021 loss sits inside it), and
2022-2024 is the first window that is positive ex fees (+$10.3B,
fees 70.2% of its $34.6B operating profit). The latest window,
2023-2025, matches the recovery era exactly ($38.1B operating
profit, $25.0B fees, $13.1B ex fees) -- so on a smoothed basis
the industry only became profitable without fees in windows
ending in 2024 or later.

Twelfth cut (v12): the year-over-year delta lens. Levels hide who
moved: operating profit is fees plus ex-fee profit, so each year's
change in operating profit is exactly the change in fees plus the
change in ex-fee profit (build_yoy, yoy.csv / yoy.png). The split
reverses the level story in the recovery: fees rose every year
from 2021 on, but never by more than $2.3B (and by at most $1.8B
from 2022 on), while ex-fee profit
swung by $23-27B in the pandemic/recovery years and by -$2.3B in
2025. So 2025's $2.1B operating-profit decline happened despite
fees rising $0.2B -- the business underneath fell $2.3B -- and
2022's $25.2B rebound was $23.4B ex-fee against only $1.8B of fees.
"""

import csv
import json
import os
import urllib.request

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# BTS annual results, all U.S. scheduled passenger airlines ($B).
# Sources in SOURCES.md. Continuous 2019-2025 series; the 2020-2021 loss
# years are kept as stress cases, not part of the profit-year trend chart.
# ---------------------------------------------------------------------------
BTS = [
    # year, op_revenue, op_profit, net_income, baggage_fees, change_fees, n_airlines
    (2019, 196.2, 20.8, 14.8, 5.8, 2.8, 21),
    (2020, 77.3, -46.5, -35.0, 2.8, 0.9, 23),
    (2021, 130.0, -17.3, -2.8, 5.3, 0.7, 25),
    (2022, 211.2, 7.9, 1.6, 6.8, 1.0, 25),
    (2023, 236.3, 13.2, 7.8, 7.1, 1.1, 26),
    (2024, 247.2, 13.5, 6.7, 7.3, 1.0, 25),
    (2025, 252.6, 11.4, 6.0, 7.4, 1.1, 25),
]

BIG4 = {  # ticker -> (CIK, name)
    "DAL": (27904, "Delta"),
    "UAL": (100517, "United"),
    "AAL": (6201, "American"),
    "LUV": (92380, "Southwest"),
}

# Assumed baggage-handling cost, as a % of baggage fees collected.
HANDLING_COST_RATES = (0, 25, 50, 75)


def build_rows(bts=BTS):
    """Industry table: reported results plus the flat-expense ex-fee cut."""
    rows = []
    for year, rev, op, net, bag, change, n in bts:
        fees = round(bag + change, 1)
        rows.append({
            "year": year,
            "airlines_reporting": n,
            "operating_revenue_$B": rev,
            "operating_profit_$B": op,
            "net_income_$B": net,
            "baggage_fees_$B": bag,
            "change_fees_$B": change,
            "reported_fees_total_$B": fees,
            "fees_share_of_revenue_%": round(fees / rev * 100, 1),
            "fees_share_of_op_profit_%": (round(fees / op * 100, 1)
                                          if op > 0 else ""),
            "op_profit_ex_fees_$B": round(op - fees, 1),
            "op_margin_%": round(op / rev * 100, 1),
            "op_margin_ex_fees_%": round((op - fees) / rev * 100, 1),
            "note": ("counterfactual holds expenses flat: upper bound on fee "
                     "contribution" if op > 0 else
                     "loss year: fees did not offset the operating loss"),
        })
    return rows


def build_mix(rows):
    """Fee mix: baggage vs change fees, shares and 2019-indexed change."""
    base = next(r for r in rows if r["year"] == 2019)
    mix = []
    for r in rows:
        total = r["reported_fees_total_$B"]
        mix.append({
            "year": r["year"],
            "baggage_fees_$B": r["baggage_fees_$B"],
            "change_fees_$B": r["change_fees_$B"],
            "reported_fees_total_$B": total,
            "baggage_share_of_fees_%": round(
                r["baggage_fees_$B"] / total * 100, 1) if total else "",
            "change_share_of_fees_%": round(
                r["change_fees_$B"] / total * 100, 1) if total else "",
            "baggage_vs_2019_%": round(
                (r["baggage_fees_$B"] / base["baggage_fees_$B"] - 1) * 100, 1),
            "change_vs_2019_%": round(
                (r["change_fees_$B"] / base["change_fees_$B"] - 1) * 100, 1),
        })
    return mix


def build_sensitivity(rows, rates=HANDLING_COST_RATES):
    """Handling-cost sensitivity, long format (one row per year x rate).

    Avoided cost = rate% of baggage fees only. Net fee contribution =
    total fees - avoided cost. Adjusted ex-fee profit = operating
    profit - net contribution, so at 0% it equals the flat-expense
    ex-fee profit in results.csv and it rises as the assumed cost rises.
    """
    out = []
    for r in rows:
        fees = r["reported_fees_total_$B"]
        op = r["operating_profit_$B"]
        rev = r["operating_revenue_$B"]
        for rate in rates:
            avoided = round(r["baggage_fees_$B"] * rate / 100, 2)
            net = round(fees - avoided, 2)
            adj = round(op - net, 2)
            out.append({
                "year": r["year"],
                "handling_cost_%_of_baggage_fees": rate,
                "assumed_handling_cost_$B": avoided,
                "net_fee_contribution_$B": net,
                "net_fees_share_of_op_profit_%": (
                    round(net / op * 100, 1) if op > 0 else ""),
                "op_profit_ex_net_fees_$B": adj,
                "op_margin_ex_net_fees_%": round(adj / rev * 100, 1),
            })
    return out


ERAS = (
    ("2019", (2019,)),
    ("2020-2021", (2020, 2021)),
    ("2022", (2022,)),
    ("2023-2025", (2023, 2024, 2025)),
    ("2019-2025", (2019, 2020, 2021, 2022, 2023, 2024, 2025)),
)


def build_cumulative(rows):
    """Cumulative totals in year order (fees gap = op minus ex-fee op)."""
    out = []
    cum_fees = cum_op = cum_net = 0.0
    for r in rows:
        cum_fees = round(cum_fees + r["reported_fees_total_$B"], 1)
        cum_op = round(cum_op + r["operating_profit_$B"], 1)
        cum_net = round(cum_net + r["net_income_$B"], 1)
        cum_ex = round(cum_op - cum_fees, 1)
        out.append({
            "year": r["year"],
            "cumulative_fees_$B": cum_fees,
            "cumulative_op_profit_$B": cum_op,
            "cumulative_net_income_$B": cum_net,
            "cumulative_op_profit_ex_fees_$B": cum_ex,
        })
    return out


def build_eras(rows, eras=ERAS):
    """Era totals: same flat-expense cut, grouped instead of yearly."""
    by_year = {r["year"]: r for r in rows}
    out = []
    for label, years in eras:
        sel = [by_year[y] for y in years if y in by_year]
        if not sel:
            continue
        op = round(sum(r["operating_profit_$B"] for r in sel), 1)
        fees = round(sum(r["reported_fees_total_$B"] for r in sel), 1)
        net = round(sum(r["net_income_$B"] for r in sel), 1)
        out.append({
            "era": label,
            "years": len(sel),
            "operating_profit_$B": op,
            "reported_fees_total_$B": fees,
            "net_income_$B": net,
            "fees_share_of_op_profit_%": (
                round(fees / op * 100, 1) if op > 0 else ""),
            "op_profit_ex_fees_$B": round(op - fees, 1),
            "fees_minus_net_income_$B": round(fees - net, 1),
        })
    return out


def build_per_airline(rows):
    """Per-reporting-airline cut: every total divided by that year's
    airlines_reporting, plus the change vs 2019 for the two lines that
    carry the story (operating profit and fees per airline).

    This is an average across reporting carriers, not a typical
    carrier: the Big 4 are far larger than the smallest reporters, so
    read it as an industry total on a per-reporter scale, useful for
    separating a change in how many carriers report from a change in
    how each dollar of industry result is spread across them.
    """
    base = next(r for r in rows if r["year"] == 2019)
    base_op = base["operating_profit_$B"] / base["airlines_reporting"]
    base_fees = (base["reported_fees_total_$B"]
                 / base["airlines_reporting"])
    out = []
    for r in rows:
        n = r["airlines_reporting"]
        op_pa = r["operating_profit_$B"] / n
        fees_pa = r["reported_fees_total_$B"] / n
        out.append({
            "year": r["year"],
            "airlines_reporting": n,
            "revenue_per_airline_$B": round(
                r["operating_revenue_$B"] / n, 3),
            "op_profit_per_airline_$B": round(op_pa, 3),
            "op_profit_ex_fees_per_airline_$B": round(
                r["op_profit_ex_fees_$B"] / n, 3),
            "fees_per_airline_$B": round(fees_pa, 3),
            "net_income_per_airline_$B": round(
                r["net_income_$B"] / n, 3),
            "op_profit_per_airline_vs_2019_%": round(
                (op_pa / base_op - 1) * 100, 1) if base_op else "",
            "fees_per_airline_vs_2019_%": round(
                (fees_pa / base_fees - 1) * 100, 1) if base_fees else "",
        })
    return out


def build_big4_vs_rest(rows, big4):
    """Big 4 vs rest-of-industry split: aggregate the EDGAR Big 4 rows
    (ticker, year, revenue_$B, op_income_$B) by year and subtract them
    from the BTS industry totals, leaving the rest as an implied
    residual. Only years present in both sources are emitted.

    The residual mixes two sources whose revenue definitions differ
    slightly (BTS operating revenue vs EDGAR contract revenue), so
    read the rest's dollars as approximate; its margin and the Big 4
    profit share carry the point. The Big 4 share of operating profit
    can exceed 100% -- that is the finding, not an error: it means
    the rest of the industry combined lost money that year.
    """
    by_year = {r["year"]: r for r in rows}
    agg = {}
    for _ticker, yr, rev, op in big4:
        if yr not in by_year:
            continue
        a = agg.setdefault(yr, {"rev": 0.0, "op": 0.0, "carriers": 0})
        a["rev"] = round(a["rev"] + rev, 2)
        a["op"] = round(a["op"] + op, 2)
        a["carriers"] += 1
    out = []
    for yr in sorted(agg):
        ind = by_year[yr]
        big = agg[yr]
        rest_rev = round(ind["operating_revenue_$B"] - big["rev"], 2)
        rest_op = round(ind["operating_profit_$B"] - big["op"], 2)
        ind_op = ind["operating_profit_$B"]
        out.append({
            "year": yr,
            "big4_carriers": big["carriers"],
            "big4_revenue_$B": big["rev"],
            "big4_op_profit_$B": big["op"],
            "big4_op_margin_%": round(big["op"] / big["rev"] * 100, 1)
            if big["rev"] else "",
            "big4_share_of_industry_revenue_%": round(
                big["rev"] / ind["operating_revenue_$B"] * 100, 1)
            if ind["operating_revenue_$B"] else "",
            "big4_share_of_industry_op_profit_%": round(
                big["op"] / ind_op * 100, 1) if ind_op else "",
            "rest_carriers_reporting": (ind["airlines_reporting"]
                                        - big["carriers"]),
            "rest_revenue_$B": rest_rev,
            "rest_op_profit_$B": rest_op,
            "rest_op_margin_%": round(rest_op / rest_rev * 100, 1)
            if rest_rev else "",
            "industry_revenue_$B": ind["operating_revenue_$B"],
            "industry_op_profit_$B": ind_op,
            "industry_op_margin_%": ind["op_margin_%"],
        })
    return out


def build_margin_bridge(rows):
    """Margin bridge: operating margin split into its two exact parts.

    Operating margin = ex-fee margin + fees as a share of revenue, by
    construction (the same revenue denominator), so each year's change
    vs 2019 in the reported margin is the sum of the change in the
    ex-fee margin and the change in the fee margin, up to the 0.1-pt
    rounding of the source margins. This answers a different question
    from the fee share of profit: not how large fees are next to
    profit, but how much of the margin *decline* came from the fee
    line itself vs from the business underneath it.
    """
    base = next(r for r in rows if r["year"] == 2019)
    out = []
    for r in rows:
        out.append({
            "year": r["year"],
            "op_margin_%": r["op_margin_%"],
            "op_margin_ex_fees_%": r["op_margin_ex_fees_%"],
            "fee_margin_%": r["fees_share_of_revenue_%"],
            "op_margin_change_vs_2019_pts": round(
                r["op_margin_%"] - base["op_margin_%"], 1),
            "ex_fee_margin_change_vs_2019_pts": round(
                r["op_margin_ex_fees_%"] - base["op_margin_ex_fees_%"], 1),
            "fee_margin_change_vs_2019_pts": round(
                r["fees_share_of_revenue_%"]
                - base["fees_share_of_revenue_%"], 1),
        })
    return out


def build_cushion(rows):
    """Break-even cushion: ex-fee operating profit read as headroom.

    Operating profit = ex-fee profit + fees, so the ex-fee profit is
    the cushion. When it is positive, cushion_as_%_of_fees is how far
    fees could fall before operating profit reaches zero (above 100%
    means even losing all fees leaves a profit). When it is negative,
    breakeven_fees_$B (-cushion) is the fee level that would have
    broken even, and breakeven_fees_x_actual scales it against the
    fees actually collected.
    """
    out = []
    for r in rows:
        cushion = r["op_profit_ex_fees_$B"]
        fees = r["reported_fees_total_$B"]
        breakeven = round(-cushion, 1)
        if r["operating_profit_$B"] < 0:
            status = "loss even with fees"
        elif cushion > 0:
            status = "profitable ex fees"
        else:
            status = "breakeven ex fees"
        out.append({
            "year": r["year"],
            "operating_profit_$B": r["operating_profit_$B"],
            "reported_fees_total_$B": fees,
            "cushion_ex_fee_op_profit_$B": cushion,
            "cushion_as_%_of_fees": (round(cushion / fees * 100, 1)
                                     if cushion >= 0 and fees else ""),
            "breakeven_fees_$B": breakeven,
            "breakeven_fees_x_actual": (round(breakeven / fees, 2)
                                        if breakeven > 0 and fees else ""),
            "status": status,
        })
    return out


def build_net_bridge(rows):
    """Net-income bridge: operating profit minus the below-the-line
    drag (interest, taxes and other non-operating items, net) is net
    income, by definition in the BTS totals. Holding that drag fixed,
    ex-fee net income = net income - fees = ex-fee operating profit
    - drag, so a year can be profitable ex fees on an operating basis
    (the v9 cushion) and still negative ex fees on a net basis. The
    drag share is only shown for operating-profit years; in the loss
    years the drag is negative, meaning below-the-line items partly
    offset the operating loss.
    """
    out = []
    for r in rows:
        op = r["operating_profit_$B"]
        net = r["net_income_$B"]
        fees = r["reported_fees_total_$B"]
        rev = r["operating_revenue_$B"]
        drag = round(op - net, 1)
        net_ex = round(net - fees, 1)
        out.append({
            "year": r["year"],
            "operating_profit_$B": op,
            "net_income_$B": net,
            "below_line_drag_$B": drag,
            "below_line_drag_as_%_of_op_profit": (
                round(drag / op * 100, 1) if op > 0 else ""),
            "net_margin_%": round(net / rev * 100, 1),
            "net_income_ex_fees_$B": net_ex,
            "net_margin_ex_fees_%": round(net_ex / rev * 100, 1),
            "fees_minus_net_income_$B": round(fees - net, 1),
        })
    return out


def build_rolling(rows, window=3):
    """Rolling-window lens: sum each overlapping `window`-year span.

    Single-year fee shares swing with one-off years (the pandemic
    losses, the near-zero ex-fee 2022), so each window totals revenue,
    operating profit, net income and fees across its years and reads
    the same identities on the smoothed totals. The fee share of
    operating profit is only shown when the window's operating
    profit is positive; a window can be positive in total and still
    deeply negative ex fees when a loss year sits inside it.
    """
    out = []
    for i in range(window - 1, len(rows)):
        span = rows[i - window + 1:i + 1]
        rev = round(sum(r["operating_revenue_$B"] for r in span), 1)
        op = round(sum(r["operating_profit_$B"] for r in span), 1)
        net = round(sum(r["net_income_$B"] for r in span), 1)
        fees = round(sum(r["reported_fees_total_$B"] for r in span), 1)
        ex = round(op - fees, 1)
        out.append({
            "window": f"{span[0]['year']}-{span[-1]['year']}",
            "end_year": span[-1]["year"],
            "years": window,
            "operating_revenue_$B": rev,
            "operating_profit_$B": op,
            "net_income_$B": net,
            "reported_fees_total_$B": fees,
            "fees_share_of_revenue_%": round(fees / rev * 100, 1),
            "fees_share_of_op_profit_%": (
                round(fees / op * 100, 1) if op > 0 else ""),
            "op_profit_ex_fees_$B": ex,
            "op_margin_%": round(op / rev * 100, 1),
            "op_margin_ex_fees_%": round(ex / rev * 100, 1),
        })
    return out


def build_yoy(rows):
    """Year-over-year delta lens: each year's change in operating
    profit split into its two exact parts.

    Operating profit = fees + ex-fee profit in every year, so
    delta_op = delta_fees + delta_ex_fee_profit with nothing left
    over (up to 0.1 rounding). This answers a different question
    from the level cuts: not how large fees are, but whether a
    year's profit *move* came from the fee line or from the
    business underneath it. The driver label names the larger
    absolute part, or "offset" when the two parts move in opposite
    directions (the smaller part then partly cancels the larger).
    Percent changes are only shown against a positive base year:
    a % change off a loss year is not meaningful.
    """
    out = []
    for prev, r in zip(rows, rows[1:]):
        d_rev = round(r["operating_revenue_$B"] - prev["operating_revenue_$B"], 1)
        d_op = round(r["operating_profit_$B"] - prev["operating_profit_$B"], 1)
        d_fees = round(r["reported_fees_total_$B"] - prev["reported_fees_total_$B"], 1)
        d_ex = round(r["op_profit_ex_fees_$B"] - prev["op_profit_ex_fees_$B"], 1)
        if d_fees == 0 and d_ex == 0:
            driver = "no change"
        elif d_fees * d_ex < 0:
            driver = "offset: ex-fee drove" if abs(d_ex) > abs(d_fees) else "offset: fees drove"
        else:
            driver = "ex-fee drove" if abs(d_ex) >= abs(d_fees) else "fees drove"
        out.append({
            "year": r["year"],
            "prev_year": prev["year"],
            "revenue_change_$B": d_rev,
            "revenue_change_%": round(d_rev / prev["operating_revenue_$B"] * 100, 1),
            "op_profit_change_$B": d_op,
            "fees_change_$B": d_fees,
            "fees_change_%": (round(d_fees / prev["reported_fees_total_$B"] * 100, 1)
                              if prev["reported_fees_total_$B"] > 0 else ""),
            "op_profit_ex_fees_change_$B": d_ex,
            "driver": driver,
        })
    return out


def majority_threshold_rate(row):
    """Handling-cost rate (%) at which net fees = 50% of operating profit.

    Solves (fees - rate * baggage) / op_profit = 0.5 for the rate.
    Returns None for loss years. A negative value means net fees were
    already below half of operating profit at a 0% handling cost.
    """
    op = row["operating_profit_$B"]
    if op <= 0 or not row["baggage_fees_$B"]:
        return None
    rate = (row["reported_fees_total_$B"] - 0.5 * op) / row["baggage_fees_$B"]
    return round(rate * 100, 1)


def edgar_big4(years=(2023, 2024, 2025)):
    """Live SEC EDGAR company facts: revenue + operating income by year.

    Returns rows of (ticker, year, revenue_$B, op_income_$B) or [] if
    EDGAR is unreachable -- the BTS analysis stands on its own.
    """
    rows = []
    for ticker, (cik, _name) in BIG4.items():
        url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"
        req = urllib.request.Request(
            url, headers={"User-Agent": "airline-fee-profits research"})
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                facts = json.loads(resp.read())["facts"]["us-gaap"]
        except Exception:
            return []
        picked = {}
        for tag, key in (("RevenueFromContractWithCustomerExcludingAssessedTax", "rev"),
                         ("OperatingIncomeLoss", "op")):
            if tag not in facts:
                continue
            units = facts[tag]["units"]
            series = units.get("USD", [])
            for r in series:
                if (r.get("form") == "10-K" and r.get("fp") == "FY"
                        and str(r.get("frame", "")).startswith("CY")
                        and r["end"][5:7] == "12"):
                    yr = int(r["end"][:4])
                    if yr in years:
                        picked.setdefault(yr, {})[key] = r["val"] / 1e9
        for yr in years:
            if yr in picked and "rev" in picked[yr] and "op" in picked[yr]:
                rows.append((ticker, yr, round(picked[yr]["rev"], 2),
                             round(picked[yr]["op"], 2)))
    return rows


def main():
    rows = build_rows()

    with open(os.path.join(HERE, "results.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    # ---- fee mix: baggage vs change fees (they diverged after 2019) ----
    mix = build_mix(rows)
    with open(os.path.join(HERE, "fee_mix.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(mix[0].keys()))
        w.writeheader()
        w.writerows(mix)

    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    yrs_mix = [str(m["year"]) for m in mix]
    ax.bar(yrs_mix, [m["baggage_fees_$B"] for m in mix],
           color="#1f4e79", label="Baggage fees")
    ax.bar(yrs_mix, [m["change_fees_$B"] for m in mix],
           bottom=[m["baggage_fees_$B"] for m in mix],
           color="#c9a227", label="Reservation change fees")
    for i, m in enumerate(mix):
        ax.text(i, m["reported_fees_total_$B"] + 0.25,
                f"{m['baggage_share_of_fees_%']:.0f}% bags",
                ha="center", fontsize=8)
    ax.set_ylabel("$B")
    ax.set_title("U.S. airlines: reported fee mix (BTS)\n"
                 "baggage share of baggage + change fees, labelled")
    ax.legend(fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "fee_mix.png"), dpi=120)
    plt.close(fig)

    # ---- handling-cost sensitivity (v4) ----
    sens = build_sensitivity(rows)
    with open(os.path.join(HERE, "sensitivity.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(sens[0].keys()))
        w.writeheader()
        w.writerows(sens)

    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    for r in rows:
        if r["operating_profit_$B"] <= 0:
            continue
        ys = [s["net_fees_share_of_op_profit_%"] for s in sens
              if s["year"] == r["year"]]
        ax.plot(HANDLING_COST_RATES, ys, marker="o",
                label=f"{r['year']} (fees ${r['reported_fees_total_$B']:.1f}B)")
    ax.axhline(50, color="#b00020", linestyle="--", linewidth=1,
               label="Net fees = 50% of operating profit")
    ax.set_xlabel("Assumed baggage-handling cost (% of baggage fees)")
    ax.set_ylabel("Net fees as % of operating profit")
    ax.set_xticks(list(HANDLING_COST_RATES))
    ax.set_title("U.S. airlines: how much of the fee headline survives\n"
                 "a baggage-handling cost? (profit years only)")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "sensitivity.png"), dpi=120)
    plt.close(fig)

    # ---- cumulative / era lens (v5) ----
    cum = build_cumulative(rows)
    with open(os.path.join(HERE, "cumulative.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(cum[0].keys()))
        w.writeheader()
        w.writerows(cum)

    eras = build_eras(rows)
    with open(os.path.join(HERE, "eras.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(eras[0].keys()))
        w.writeheader()
        w.writerows(eras)

    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    yrs_c = [str(c["year"]) for c in cum]
    ax.plot(yrs_c, [c["cumulative_op_profit_$B"] for c in cum],
            marker="o", color="#1f4e79",
            label="Cumulative operating profit (reported)")
    ax.plot(yrs_c, [c["cumulative_op_profit_ex_fees_$B"] for c in cum],
            marker="o", color="#b00020",
            label="Cumulative operating profit ex fees (expenses flat)")
    ax.axhline(0, color="#555555", linewidth=0.8)
    ax.set_ylabel("$B, cumulative from 2019")
    ax.set_title("U.S. airlines: cumulative operating profit with and\n"
                 "without reported baggage + change fees (BTS)")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "cumulative.png"), dpi=120)
    plt.close(fig)

    # ---- per-airline lens (v6) ----
    per_airline = build_per_airline(rows)
    with open(os.path.join(HERE, "per_airline.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(per_airline[0].keys()))
        w.writeheader()
        w.writerows(per_airline)

    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    yrs_pa = [str(p["year"]) for p in per_airline]
    x_pa = range(len(yrs_pa))
    ax.bar([i - 0.2 for i in x_pa],
           [p["op_profit_per_airline_$B"] for p in per_airline],
           width=0.4, color="#1f4e79",
           label="Operating profit per airline (reported)")
    ax.bar([i + 0.2 for i in x_pa],
           [p["op_profit_ex_fees_per_airline_$B"] for p in per_airline],
           width=0.4, color="#b00020",
           label="Ex-fee operating profit per airline (expenses flat)")
    ax.axhline(0, color="#555555", linewidth=0.8)
    ax.set_xticks(list(x_pa))
    ax.set_xticklabels(yrs_pa)
    ax.set_ylabel("$B per reporting airline")
    ax.set_title("U.S. airlines: operating profit per reporting airline\n"
                 "with and without reported baggage + change fees (BTS)")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "per_airline.png"), dpi=120)
    plt.close(fig)

    # ---- margin bridge (v8) ----
    bridge = build_margin_bridge(rows)
    with open(os.path.join(HERE, "margin_bridge.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(bridge[0].keys()))
        w.writeheader()
        w.writerows(bridge)

    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    yrs_b = [str(b["year"]) for b in bridge]
    ax.plot(yrs_b, [b["op_margin_%"] for b in bridge],
            marker="o", color="#1f4e79", label="Operating margin (reported)")
    ax.plot(yrs_b, [b["op_margin_ex_fees_%"] for b in bridge],
            marker="o", color="#b00020",
            label="Ex-fee operating margin (expenses flat)")
    ax.plot(yrs_b, [b["fee_margin_%"] for b in bridge],
            marker="o", color="#c9a227",
            label="Fee margin (fees as % of revenue)")
    ax.axhline(0, color="#555555", linewidth=0.8)
    ax.set_ylabel("% of operating revenue")
    ax.set_title("U.S. airlines: margin bridge -- reported margin is\n"
                 "ex-fee margin plus the fee margin (BTS)")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "margin_bridge.png"), dpi=120)
    plt.close(fig)

    # ---- break-even cushion (v9) ----
    cushion = build_cushion(rows)
    with open(os.path.join(HERE, "cushion.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(cushion[0].keys()))
        w.writeheader()
        w.writerows(cushion)

    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    yrs_cu = [str(c["year"]) for c in cushion]
    colors = ["#1f4e79" if c["cushion_ex_fee_op_profit_$B"] >= 0
              else "#b00020" for c in cushion]
    ax.bar(yrs_cu, [c["cushion_ex_fee_op_profit_$B"] for c in cushion],
           color=colors)
    ax.axhline(0, color="#555555", linewidth=0.8)
    ax.set_ylabel("$B, operating profit ex fees")
    ax.set_title("U.S. airlines: break-even cushion -- operating profit\n"
                 "ex fees is how far fees could fall before breakeven (BTS)")
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "cushion.png"), dpi=120)
    plt.close(fig)

    # ---- net-income bridge (v10) ----
    net_bridge = build_net_bridge(rows)
    with open(os.path.join(HERE, "net_bridge.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(net_bridge[0].keys()))
        w.writeheader()
        w.writerows(net_bridge)

    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    yrs_n = [str(n["year"]) for n in net_bridge]
    x_n = range(len(yrs_n))
    ax.bar([i - 0.2 for i in x_n],
           [n["net_income_$B"] for n in net_bridge],
           width=0.4, color="#1f4e79", label="Net income (reported)")
    ax.bar([i + 0.2 for i in x_n],
           [n["net_income_ex_fees_$B"] for n in net_bridge],
           width=0.4, color="#b00020",
           label="Ex-fee net income (drag held fixed)")
    ax.axhline(0, color="#555555", linewidth=0.8)
    ax.set_xticks(list(x_n))
    ax.set_xticklabels(yrs_n)
    ax.set_ylabel("$B")
    ax.set_title("U.S. airlines: net income with and without reported\n"
                 "baggage + change fees (below-the-line drag held fixed, BTS)")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "net_bridge.png"), dpi=120)
    plt.close(fig)

    # ---- rolling three-year lens (v11) ----
    rolling = build_rolling(rows)
    with open(os.path.join(HERE, "rolling.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rolling[0].keys()))
        w.writeheader()
        w.writerows(rolling)

    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    yrs_r = [r["window"] for r in rolling]
    ax.plot(yrs_r, [r["operating_profit_$B"] for r in rolling],
            marker="o", color="#1f4e79",
            label="Operating profit, 3-year window (reported)")
    ax.plot(yrs_r, [r["op_profit_ex_fees_$B"] for r in rolling],
            marker="o", color="#b00020",
            label="Ex-fee operating profit, 3-year window (expenses flat)")
    ax.axhline(0, color="#555555", linewidth=0.8)
    ax.set_ylabel("$B per 3-year window")
    ax.set_title("U.S. airlines: rolling 3-year operating profit with and\n"
                 "without reported baggage + change fees (BTS)")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "rolling.png"), dpi=120)
    plt.close(fig)

    # ---- year-over-year delta lens (v12) ----
    yoy = build_yoy(rows)
    with open(os.path.join(HERE, "yoy.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(yoy[0].keys()))
        w.writeheader()
        w.writerows(yoy)

    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    yrs_y = [str(y["year"]) for y in yoy]
    ax.bar(yrs_y, [y["fees_change_$B"] for y in yoy],
           color="#c55a11", label="Change in reported fees ($B)")
    ax.bar(yrs_y, [y["op_profit_ex_fees_change_$B"] for y in yoy],
           bottom=[y["fees_change_$B"] for y in yoy],
           color="#1f4e79", label="Change in ex-fee operating profit ($B)")
    ax.plot(yrs_y, [y["op_profit_change_$B"] for y in yoy],
            color="#b00020", marker="D", linewidth=0,
            label="Change in operating profit ($B, total)")
    ax.axhline(0, color="#555555", linewidth=0.8)
    ax.set_ylabel("$B change vs prior year")
    ax.set_title("U.S. airlines: year-over-year change in operating profit,\n"
                 "split into fees vs ex-fee profit (BTS)")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "yoy.png"), dpi=120)
    plt.close(fig)

    # ---- chart: operating profit vs ex-fee operating profit (profit years) --
    trend = [r for r in rows if r["operating_profit_$B"] > 0]
    yrs = [str(r["year"]) for r in trend]
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    x = range(len(yrs))
    ax.bar([i - 0.2 for i in x], [r["operating_profit_$B"] for r in trend],
           width=0.4, color="#1f4e79", label="Operating profit (reported)")
    ax.bar([i + 0.2 for i in x], [r["op_profit_ex_fees_$B"] for r in trend],
           width=0.4, color="#b00020",
           label="Ex-fee operating profit (expenses held flat)")
    for i, r in enumerate(trend):
        ax.text(i, max(r["operating_profit_$B"],
                       r["op_profit_ex_fees_$B"]) + 0.6,
                f"fees ${r['reported_fees_total_$B']:.1f}B",
                ha="center", fontsize=9)
    ax.set_xticks(list(x))
    ax.set_xticklabels(yrs)
    ax.set_ylabel("$B")
    ax.set_title("U.S. airlines: operating profit with and without\n"
                 "reported baggage + change fees (BTS)")
    ax.legend(fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "results.png"), dpi=120)
    plt.close(fig)

    # ---- printed findings ----
    print("U.S. scheduled passenger airlines (BTS annual releases)")
    print(f"{'year':<6}{'op profit':>10}{'fees':>8}{'fees/op profit':>16}"
          f"{'ex-fee profit':>15}{'ex-fee margin':>15}")
    for r in rows:
        share = (f"{r['fees_share_of_op_profit_%']}%"
                 if r["fees_share_of_op_profit_%"] != "" else "n/a (loss)")
        print(f"{r['year']:<6}{r['operating_profit_$B']:>10.1f}"
              f"{r['reported_fees_total_$B']:>8.1f}{share:>16}"
              f"{r['op_profit_ex_fees_$B']:>15.1f}"
              f"{r['op_margin_ex_fees_%']:>14.1f}%")
    print()
    recent = [r for r in rows if r["year"] >= 2023]
    for r in recent:
        print(f"{r['year']}: reported fees (${r['reported_fees_total_$B']:.1f}B) "
              f"exceed the industry's after-tax net income "
              f"(${r['net_income_$B']:.1f}B).")
    r2022 = next(r for r in rows if r["year"] == 2022)
    print(f"2022: reported fees (${r2022['reported_fees_total_$B']:.1f}B) were "
          f"{r2022['fees_share_of_op_profit_%']:.1f}% of the $7.9B operating "
          f"profit -- ex-fee operating profit was just "
          f"${r2022['op_profit_ex_fees_$B']:.1f}B in the first profit year "
          f"after the pandemic losses.")
    m19 = next(m for m in mix if m["year"] == 2019)
    m25 = next(m for m in mix if m["year"] == 2025)
    print()
    print("Fee mix (baggage vs change):")
    print(f"  2019: bags ${m19['baggage_fees_$B']:.1f}B "
          f"({m19['baggage_share_of_fees_%']:.1f}% of fees), change "
          f"${m19['change_fees_$B']:.1f}B ({m19['change_share_of_fees_%']:.1f}%)")
    print(f"  2025: bags ${m25['baggage_fees_$B']:.1f}B "
          f"({m25['baggage_share_of_fees_%']:.1f}% of fees), change "
          f"${m25['change_fees_$B']:.1f}B ({m25['change_share_of_fees_%']:.1f}%)")
    print(f"  2019->2025: baggage {m25['baggage_vs_2019_%']:+.1f}%, change "
          f"{m25['change_vs_2019_%']:+.1f}%; total fees "
          f"${m19['reported_fees_total_$B']:.1f}B -> "
          f"${m25['reported_fees_total_$B']:.1f}B -- the fee story is now "
          f"almost entirely baggage.")
    print()
    print("Handling-cost sensitivity (cost = % of baggage fees):")
    for yr in (2022, 2023, 2024, 2025):
        sel = {s["handling_cost_%_of_baggage_fees"]: s for s in sens
               if s["year"] == yr}
        row = next(r for r in rows if r["year"] == yr)
        print(f"  {yr}: at 50% cost, net fees "
              f"${sel[50]['net_fee_contribution_$B']:.2f}B "
              f"({sel[50]['net_fees_share_of_op_profit_%']:.1f}% of op "
              f"profit), adjusted ex-fee profit "
              f"${sel[50]['op_profit_ex_net_fees_$B']:.2f}B "
              f"({sel[50]['op_margin_ex_net_fees_%']:.1f}% margin); "
              f"net fees fall to half of op profit at a "
              f"{majority_threshold_rate(row):.1f}% handling cost.")
    print()
    print("Cumulative / era lens:")
    full = next(e for e in eras if e["era"] == "2019-2025")
    rec = next(e for e in eras if e["era"] == "2023-2025")
    print(f"  2019-2025: cumulative fees "
          f"${full['reported_fees_total_$B']:.1f}B vs cumulative operating "
          f"profit ${full['operating_profit_$B']:.1f}B and cumulative net "
          f"income ${full['net_income_$B']:.1f}B -- cumulative operating "
          f"profit ex fees is ${full['op_profit_ex_fees_$B']:.1f}B.")
    print(f"  2023-2025 recovery: fees ${rec['reported_fees_total_$B']:.1f}B "
          f"were {rec['fees_share_of_op_profit_%']:.1f}% of the "
          f"${rec['operating_profit_$B']:.1f}B operating profit; ex-fee "
          f"operating profit was ${rec['op_profit_ex_fees_$B']:.1f}B.")
    print()
    print("Rolling three-year lens:")
    for r in rolling:
        share = (f"{r['fees_share_of_op_profit_%']:.1f}%"
                 if r["fees_share_of_op_profit_%"] != "" else "n/a (loss)")
        print(f"  {r['window']}: operating profit "
              f"${r['operating_profit_$B']:.1f}B, fees "
              f"${r['reported_fees_total_$B']:.1f}B ({share} of op "
              f"profit), ex-fee ${r['op_profit_ex_fees_$B']:.1f}B.")
    first_pos = next(r for r in rolling if r["op_profit_ex_fees_$B"] > 0)
    print(f"  First window positive ex fees: {first_pos['window']} "
          f"(+${first_pos['op_profit_ex_fees_$B']:.1f}B).")
    print()
    print("Year-over-year delta lens:")
    for y in yoy:
        print(f"  {y['year']}: operating profit {y['op_profit_change_$B']:+.1f}B "
              f"= fees {y['fees_change_$B']:+.1f}B + ex-fee "
              f"{y['op_profit_ex_fees_change_$B']:+.1f}B ({y['driver']}).")
    y25 = next(y for y in yoy if y["year"] == 2025)
    print(f"  2025 fell despite fees rising: fees {y25['fees_change_$B']:+.1f}B "
          f"could not cover the ex-fee {y25['op_profit_ex_fees_change_$B']:+.1f}B.")
    print()
    print("Per-airline lens:")
    pa19 = next(p for p in per_airline if p["year"] == 2019)
    pa25 = next(p for p in per_airline if p["year"] == 2025)
    print(f"  Revenue per airline: ${pa19['revenue_per_airline_$B']:.2f}B "
          f"(2019, {pa19['airlines_reporting']} carriers) -> "
          f"${pa25['revenue_per_airline_$B']:.2f}B (2025, "
          f"{pa25['airlines_reporting']} carriers) -- scale recovered.")
    print(f"  Operating profit per airline: "
          f"${pa19['op_profit_per_airline_$B']:.3f}B -> "
          f"${pa25['op_profit_per_airline_$B']:.3f}B "
          f"({pa25['op_profit_per_airline_vs_2019_%']:+.1f}% vs 2019); "
          f"ex-fee ${pa19['op_profit_ex_fees_per_airline_$B']:.3f}B -> "
          f"${pa25['op_profit_ex_fees_per_airline_$B']:.3f}B.")
    print(f"  Fees per airline change vs 2019: "
          f"{pa25['fees_per_airline_vs_2019_%']:+.1f}% "
          f"(${pa19['fees_per_airline_$B']:.3f}B -> "
          f"${pa25['fees_per_airline_$B']:.3f}B) -- the fee share of "
          f"profit rose because ex-fee profit per carrier collapsed, "
          f"not because fees per carrier grew.")
    print()
    print("Margin bridge (vs 2019, percentage points):")
    b19 = next(b for b in bridge if b["year"] == 2019)
    b25 = next(b for b in bridge if b["year"] == 2025)
    b22 = next(b for b in bridge if b["year"] == 2022)
    decline = -b25["op_margin_change_vs_2019_pts"]
    ex_share = (-b25["ex_fee_margin_change_vs_2019_pts"] / decline * 100
                if decline else 0.0)
    print(f"  Reported margin {b19['op_margin_%']:.1f}% (2019) -> "
          f"{b25['op_margin_%']:.1f}% (2025), "
          f"{b25['op_margin_change_vs_2019_pts']:+.1f} pts: ex-fee margin "
          f"{b25['ex_fee_margin_change_vs_2019_pts']:+.1f} pts "
          f"({b19['op_margin_ex_fees_%']:.1f}% -> "
          f"{b25['op_margin_ex_fees_%']:.1f}%, {ex_share:.1f}% of the "
          f"decline) plus fee margin "
          f"{b25['fee_margin_change_vs_2019_pts']:+.1f} pts "
          f"({b19['fee_margin_%']:.1f}% -> {b25['fee_margin_%']:.1f}%).")
    print(f"  2022: the {b22['op_margin_%']:.1f}% reported margin was "
          f"{b22['op_margin_ex_fees_%']:.1f} pts ex fees plus "
          f"{b22['fee_margin_%']:.1f} pts of fees.")
    print()
    print("Break-even cushion (ex-fee operating profit as headroom):")
    cu19 = next(c for c in cushion if c["year"] == 2019)
    cu22 = next(c for c in cushion if c["year"] == 2022)
    cu25 = next(c for c in cushion if c["year"] == 2025)
    print(f"  2019: cushion ${cu19['cushion_ex_fee_op_profit_$B']:.1f}B "
          f"({cu19['cushion_as_%_of_fees']:.1f}% of fees) -- the industry "
          f"could have lost every fee dollar and still earned that much.")
    print(f"  2022: cushion ${cu22['cushion_ex_fee_op_profit_$B']:.1f}B "
          f"({cu22['cushion_as_%_of_fees']:.1f}% of fees) -- a fee decline "
          f"of that size would have erased the year's operating profit.")
    print(f"  2025: cushion ${cu25['cushion_ex_fee_op_profit_$B']:.1f}B "
          f"({cu25['cushion_as_%_of_fees']:.1f}% of fees).")
    for yr in (2020, 2021):
        cu = next(c for c in cushion if c["year"] == yr)
        print(f"  {yr}: loss even with fees -- break-even needed "
              f"${cu['breakeven_fees_$B']:.1f}B of fees, "
              f"{cu['breakeven_fees_x_actual']:.2f}x the "
              f"${cu['reported_fees_total_$B']:.1f}B collected.")
    print()
    print("Net-income bridge (below-the-line drag held fixed):")
    nb19 = next(n for n in net_bridge if n["year"] == 2019)
    nb25 = next(n for n in net_bridge if n["year"] == 2025)
    print(f"  Drag: ${nb19['below_line_drag_$B']:.1f}B in 2019 "
          f"({nb19['below_line_drag_as_%_of_op_profit']:.1f}% of operating "
          f"profit) -> ${nb25['below_line_drag_$B']:.1f}B in 2025 "
          f"({nb25['below_line_drag_as_%_of_op_profit']:.1f}%).")
    print(f"  Ex-fee net income: 2019 "
          f"${nb19['net_income_ex_fees_$B']:.1f}B "
          f"({nb19['net_margin_ex_fees_%']:.1f}% margin) is the only "
          f"profit year that stays positive; 2022-2025 are all negative "
          f"ex fees on a net basis, 2025 at "
          f"${nb25['net_income_ex_fees_$B']:.1f}B "
          f"({nb25['net_margin_ex_fees_%']:.1f}% vs "
          f"{nb25['net_margin_%']:.1f}% reported).")
    for yr in (2020, 2021):
        nb = next(n for n in net_bridge if n["year"] == yr)
        print(f"  {yr}: drag ${nb['below_line_drag_$B']:.1f}B -- "
              f"below-the-line items partly offset the operating loss, "
              f"so the net loss was smaller than the operating loss.")
    print()
    print("Caveats: fee counterfactual holds expenses flat (upper bound);")
    print("the sensitivity relaxes that for baggage handling only --")
    print("seat/food/other ancillary revenue is NOT in the BTS fee lines,")
    print("so total ancillary dependence is larger than shown.")

    # ---- Big 4 context from SEC EDGAR ----
    big4 = edgar_big4()
    if big4:
        with open(os.path.join(HERE, "big4_margins.csv"), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["ticker", "year", "revenue_$B", "operating_income_$B",
                        "operating_margin_%"])
            for t, yr, rev, op in big4:
                w.writerow([t, yr, rev, op, round(op / rev * 100, 1)])
        # ---- Big 4 vs rest-of-industry split (v7) ----
        split = build_big4_vs_rest(rows, big4)
        if split:
            with open(os.path.join(HERE, "big4_vs_rest.csv"), "w",
                      newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(split[0].keys()))
                w.writeheader()
                w.writerows(split)

            fig, ax = plt.subplots(figsize=(8.5, 4.2))
            yrs_s = [str(s["year"]) for s in split]
            x_s = range(len(yrs_s))
            ax.bar([i - 0.2 for i in x_s],
                   [s["big4_op_profit_$B"] for s in split],
                   width=0.4, color="#1f4e79",
                   label="Big 4 operating profit (EDGAR)")
            ax.bar([i + 0.2 for i in x_s],
                   [s["rest_op_profit_$B"] for s in split],
                   width=0.4, color="#b00020",
                   label="Rest of industry, implied (BTS - Big 4)")
            ax.axhline(0, color="#555555", linewidth=0.8)
            ax.set_xticks(list(x_s))
            ax.set_xticklabels(yrs_s)
            ax.set_ylabel("$B")
            ax.set_title("U.S. airlines: operating profit, Big 4 vs rest\n"
                         "of industry (BTS industry total minus EDGAR Big 4)")
            ax.legend(fontsize=8)
            fig.tight_layout()
            fig.savefig(os.path.join(HERE, "big4_vs_rest.png"), dpi=120)
            plt.close(fig)

        print()
        print("Big 4 operating margins (SEC EDGAR 10-K facts):")
        for yr in (2023, 2024, 2025):
            sel = [b for b in big4 if b[1] == yr]
            if sel:
                tot_rev = sum(b[2] for b in sel)
                tot_op = sum(b[3] for b in sel)
                per = ", ".join(f"{b[0]} {b[3]/b[2]*100:.1f}%" for b in sel)
                print(f"  {yr}: combined {tot_op/tot_rev*100:.1f}% "
                      f"(${tot_op:.2f}B on ${tot_rev:.1f}B) -- {per}")
        if split:
            print()
            print("Big 4 vs rest of industry (rest is implied residual):")
            for s in split:
                print(f"  {s['year']}: Big 4 took "
                      f"{s['big4_share_of_industry_revenue_%']:.1f}% of "
                      f"revenue but "
                      f"{s['big4_share_of_industry_op_profit_%']:.1f}% of "
                      f"operating profit; the other "
                      f"{s['rest_carriers_reporting']} carriers combined "
                      f"for ${s['rest_op_profit_$B']:.2f}B on "
                      f"${s['rest_revenue_$B']:.2f}B "
                      f"({s['rest_op_margin_%']:.1f}% margin).")
    else:
        print()
        print("Big 4 EDGAR pull unavailable this run; BTS results stand alone.")
    print()
    print("Sources: SOURCES.md (results.csv, results.png, fee_mix.csv, "
          "fee_mix.png, sensitivity.csv, sensitivity.png, cumulative.csv, "
          "cumulative.png, eras.csv, per_airline.csv, per_airline.png, "
          "margin_bridge.csv, margin_bridge.png, cushion.csv, cushion.png, "
          "net_bridge.csv, net_bridge.png, rolling.csv, rolling.png, "
          "yoy.csv, yoy.png, "
          "big4_vs_rest.csv, big4_vs_rest.png written when EDGAR is up).")


if __name__ == "__main__":
    main()
