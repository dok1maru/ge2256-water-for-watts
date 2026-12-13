"""Water for Watts: the numbers behind our GE2256 group project report.

Run:  python model.py

The script prints the payoffs of the stage game (Table A1), the calibration and the
critical discount factors (Table A2), and the other numbers quoted in the text.
All money values are in US$ million per year.
"""

# ---------------------------------------------------------------------------
# 1. Data
# Payoffs from Abbink, Moller and O'Hara (2005), Appendix B, treatment without
# Uzbek reservoirs. Unit: talers (1 taler = US$100,000 per year).
# Each tuple is (Kyrgyzstan, Uzbekistan, Kazakhstan).
# ---------------------------------------------------------------------------
TALER = 0.1  # US$ million per taler
NON_COOPERATIVE = {"N": (370, 370, 370), "L": (333, 12, 83)}     # equilibrium of their game
EFFICIENT = {"N": (272, 463, 511), "L": (-144, 335, 426)}        # release with the highest total payoff
P_LOW = 0.25                                                     # probability of a low-water year (our assumption)
STATES = {"N": "Normal", "L": "Low-water"}

# ---------------------------------------------------------------------------
# 2. From the data to the four numbers of our game
# ---------------------------------------------------------------------------
c, b, sigma, e = {}, {}, {}, {}
for s in STATES:
    kyr0, uzb0, kaz0 = NON_COOPERATIVE[s]
    kyr1, uzb1, kaz1 = EFFICIENT[s]
    c[s] = (kyr0 - kyr1) * TALER                      # cost to upstream (U) of storing water
    b[s] = ((uzb1 + kaz1) - (uzb0 + kaz0)) * TALER    # benefit to downstream (D)
    sigma[s] = b[s] - c[s]                            # surplus created by storing
    e[s] = (b[s] + c[s]) / 2                          # compensation that splits the surplus equally


# ---------------------------------------------------------------------------
# 3. The repeated game
# ---------------------------------------------------------------------------
def yearly_value(p, normal_years_only=False):
    """Expected payoff per year of each player when they cooperate.

    This is v in the report (or v' when they cooperate in normal years only).
    """
    if normal_years_only:
        return 0.5 * (1 - p) * sigma["N"]
    return 0.5 * ((1 - p) * sigma["N"] + p * sigma["L"])


def threshold(temptation, v):
    """Critical discount factor under grim trigger.

    A player cooperates if  temptation <= delta / (1 - delta) * v,
    which is the same as    delta >= temptation / (temptation + v).
    """
    return temptation / (temptation + v)


def thresholds(p):
    """All critical discount factors for a given probability p of a low-water year."""
    v = yearly_value(p)
    v_normal = yearly_value(p, normal_years_only=True)
    out = {"v": v}
    for s in STATES:
        out["U_" + s] = threshold(c[s], v)   # upstream is tempted to release: it saves c
        out["D_" + s] = threshold(e[s], v)   # downstream is tempted not to pay: it saves e
    out["delta_star"] = max(out["U_N"], out["D_N"], out["U_L"], out["D_L"])            # Result 1
    out["delta_2star"] = max(threshold(c["N"], v_normal), threshold(e["N"], v_normal))  # Result 2
    return out


def instalments(p, m):
    """Result 3: payment in m instalments.

    Downstream can gain only one instalment (e/m). Upstream can still keep all the
    stored water, so its temptation stays c. Returns the two thresholds for a
    low-water year.
    """
    v = yearly_value(p)
    downstream = threshold(e["L"] / m, v)
    upstream_keeps_water = threshold(c["L"], v)
    return downstream, max(downstream, upstream_keeps_water)


def cooperation_pays(temptation, v, delta, years=5000):
    """Check of the formula by adding up the discounted future payoffs year by year."""
    future = sum(delta ** t * v for t in range(1, years))
    return temptation <= future


# ---------------------------------------------------------------------------
# 4. Print everything that appears in the report
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("Table A1. Stage game: payoffs (U, D) relative to (Release, Not pay)")
    for s, name in STATES.items():
        half = sigma[s] / 2
        print(f"  {name:9s}  (Store, Pay) = ({half:.2f}, {half:.2f})   (Store, Not pay) = ({-c[s]:.1f}, {b[s]:.1f})"
              f"   (Release, Pay) = ({e[s]:.2f}, {-e[s]:.2f})   (Release, Not pay) = (0, 0)")

    t = thresholds(P_LOW)
    print("\nTable A2. Calibration and critical discount factors (p = %.2f)" % P_LOW)
    print("                                   Normal   Low-water")
    print(f"  cost to U, c                     {c['N']:6.1f}   {c['L']:6.1f}")
    print(f"  benefit to D, b                  {b['N']:6.1f}   {b['L']:6.1f}")
    print(f"  surplus, sigma = b - c           {sigma['N']:6.1f}   {sigma['L']:6.1f}")
    print(f"  compensation, e = (b + c) / 2    {e['N']:6.2f}   {e['L']:6.2f}")
    print(f"  upstream threshold               {t['U_N']:6.2f}   {t['U_L']:6.2f}")
    print(f"  downstream threshold             {t['D_N']:6.2f}   {t['D_L']:6.2f}")
    print(f"  expected payoff per year, v = {t['v']:.2f}")
    print(f"  Result 1, full cooperation: delta* = {t['delta_star']:.2f}")
    print(f"  Result 2, cooperation in normal years only: delta** = {t['delta_2star']:.2f}")
    t0 = thresholds(0.0)   # if every year were normal, only the normal-year thresholds matter
    print(f"  benchmark with no low-water years (p = 0): {max(t0['U_N'], t0['D_N']):.2f}")
    down6, up6 = instalments(P_LOW, 6)
    print(f"  Result 3, six instalments: downstream threshold {down6:.2f}, upstream threshold if U keeps the water {up6:.2f}")

    # the formula gives the same answer as adding up the future payoffs directly
    for name, temptation in (("downstream, low-water year", e["L"]), ("upstream, low-water year", c["L"])):
        d = threshold(temptation, t["v"])
        assert cooperation_pays(temptation, t["v"], d + 0.001) and not cooperation_pays(temptation, t["v"], d - 0.001), name
    print("  check: the thresholds agree with a year-by-year sum of discounted payoffs")

    print("\nOther numbers in the text")
    expected_surplus = (1 - P_LOW) * sigma["N"] + P_LOW * sigma["L"]
    loss = P_LOW * sigma["L"]
    print(f"  expected loss if the exchange fails in low-water years: {loss:.1f} per year"
          f" ({100 * loss / expected_surplus:.0f}% of the expected surplus of {expected_surplus:.1f})")
    for s, name in STATES.items():
        print(f"  trust needed for downstream to pay first, e/b, {name.lower()} year: {e[s] / b[s]:.2f}")
    print(f"  cost to upstream in a low-water year relative to a normal year: {c['L'] / c['N']:.1f} times")
