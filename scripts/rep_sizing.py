"""
================================================================================
 PHARMA COMMERCIAL ANALYTICS — Data-Anchored Rep Sizing & n-Sensitivity
================================================================================
 Answers: "how many new reps are actually justified, and how does the
 allocation change as n varies?" — anchored to the brand's OWN field
 productivity rather than an assumed industry benchmark.

 Method:
   1. Derive per-rep productivity from the EXISTING field force
      (current run-rate ÷ existing headcount = incumbent average)
   2. Discount for a NEW rep's lower productivity (unproven territory)
   3. Size n three ways and triangulate:
        - top-down:  what % of the gap should reps carry?
        - bottom-up: how many reps to cover the conversion-pool workload?
        - ROI-based: where does the marginal rep's output cross break-even?
   4. Run the same greedy allocation across several values of n to show
      the diminishing-returns curve

 Run after analysis_engine.py, or standalone with the same CSV.
================================================================================
"""
import glob, sys
import numpy as np, pandas as pd

DRUGS = ["Tervane", "Quibane", "NeuroBalm", "Cefalix"]
SUBJECT_BRAND = "NeuroBalm"
PREVENTIVE_PEERS = ["Tervane", "Cefalix", "NeuroBalm"]
TARGET_SHARE = 0.15

# ---- assumptions, stated explicitly so they can be challenged/adjusted ----
EXISTING_REPS = 40
MARGINAL_DISCOUNT = 0.50    # new rep productivity as a fraction of incumbent avg
REP_LOADED_COST = 250_000   # annual fully-loaded cost per rep (illustrative)
NET_REVENUE_PER_TRX = 350   # illustrative net $ per prescription
REP_CAPACITY = 200          # target HCPs one rep can cover at adequate frequency
SATURATION = 0.65           # diminishing-returns factor per additional rep/state
N_SWEEP = [10, 20, 30, 40, 60]


def load_min():
    f = glob.glob("*.csv") or glob.glob("*.xlsx")
    if not f:
        sys.exit("No data file found in current directory.")
    df = pd.read_csv(f[0]) if f[0].endswith(".csv") else pd.read_excel(f[0])
    df.columns = [str(x).strip() for x in df.columns]
    c = {"prescriber": "Prescriber ID", "state": "HCP State", "month": "TRx_Month"}
    for d in DRUGS:
        c[d] = d
        df[d] = pd.to_numeric(df[d], errors="coerce").fillna(0)
    parsed = pd.to_datetime(df[c["month"]], errors="coerce")
    if parsed.isna().mean() > 0.5:
        parsed = pd.to_datetime(df[c["month"]], errors="coerce", dayfirst=True)
    df[c["month"]] = parsed
    return df, c


def run_rates(df, c, months=3):
    m = df.groupby(df[c["month"]].dt.to_period("M"))[[c[d] for d in DRUGS]].sum()
    m.columns = DRUGS
    r = m.tail(months).sum() * (12/months)
    return r[SUBJECT_BRAND], r.sum()


def geo_table(df, c):
    g = df.groupby(c["state"])[[c[d] for d in DRUGS]].sum()
    g.columns = DRUGS
    g["CLASS"] = g[DRUGS].sum(axis=1)
    for d in DRUGS:
        g[f"{d}_writers"] = df[df[c[d]] > 0].groupby(c["state"])[c["prescriber"]].nunique()
    g = g.fillna(0)
    comp_w = sum(g[f"{d}_writers"] for d in PREVENTIVE_PEERS if d != SUBJECT_BRAND)
    g["reach_gap"] = comp_w - g[f"{SUBJECT_BRAND}_writers"]
    return g


def opportunity(g):
    comp_drugs = [d for d in PREVENTIVE_PEERS if d != SUBJECT_BRAND]
    conv = sum(g[d] for d in comp_drugs)
    share = g[SUBJECT_BRAND]/g["CLASS"].replace(0, np.nan)
    head = (g["CLASS"] * (TARGET_SHARE - share)).clip(lower=0)
    reach = g["reach_gap"]
    z = lambda s: (s - s.min())/(s.max() - s.min() + 1e-9)
    return (0.45*z(conv.fillna(0)) + 0.35*z(head.fillna(0)) + 0.20*z(reach.fillna(0))).fillna(0)


def sizing(cur, class_rr, conv_pool):
    target = class_rr * TARGET_SHARE
    gap = target - cur
    avg = cur / EXISTING_REPS
    marg = avg * MARGINAL_DISCOUNT

    print("="*72 + "\nDATA-ANCHORED REP SIZING\n" + "="*72)
    print(f"\nCurrent run-rate: {cur:,.0f}  ->  {TARGET_SHARE*100:.0f}% target: {target:,.0f}"
          f"  =>  GAP {gap:,.0f} TRx/yr ({target/cur:.2f}x)")
    print(f"\nIncumbent productivity = {cur:,.0f} / {EXISTING_REPS} reps = {avg:,.0f} TRx/rep/yr")
    print(f"New-rep marginal productivity @ {MARGINAL_DISCOUNT:.0%} discount "
          f"= {marg:,.0f} TRx/rep/yr")

    print(f"\nReps needed to close the WHOLE gap alone: {gap/marg:,.0f}")
    print("(this large number is itself a finding: headcount alone cannot reach the target)")

    print("\nReps as a SHARE of the gap (remainder from conversion/breadth/access levers):")
    for fr in (0.25, 0.33, 0.50):
        print(f"   {fr:.0%} of gap -> {gap*fr/marg:,.0f} reps")

    full_cov = conv_pool / REP_CAPACITY
    half_cov = conv_pool * 0.5 / REP_CAPACITY
    print(f"\nWorkload check: {conv_pool:,.0f} un-reached conversion-pool prescribers / "
          f"{REP_CAPACITY} per rep = {full_cov:,.0f} reps for full coverage "
          f"({half_cov:,.0f} for the top half by volume)")

    breakeven = REP_LOADED_COST / NET_REVENUE_PER_TRX
    print(f"\nMarginal-ROI breakeven @ ${NET_REVENUE_PER_TRX}/TRx net, "
          f"${REP_LOADED_COST:,} loaded cost = {breakeven:,.0f} TRx/rep/yr")
    print(f"   (marginal productivity {marg:,.0f} vs breakeven {breakeven:,.0f} — "
          f"reps stay ROI-positive until territory saturation closes that gap)")
    return gap, marg


def n_sensitivity(g, marg):
    opp = opportunity(g)
    ceiling = marg / MARGINAL_DISCOUNT  # calibrate so best territory ~ incumbent avg
    first = opp / opp.max() * ceiling

    print("\n" + "="*72 + "\nn-SENSITIVITY: incremental TRx & diminishing returns\n" + "="*72)
    results = {}
    for n in N_SWEEP:
        alloc = pd.Series(0, index=opp.index)
        trx = 0.0
        for _ in range(n):
            marginal = first * (SATURATION ** alloc)
            s = marginal.idxmax()
            trx += marginal[s]
            alloc[s] += 1
        results[n] = trx
        top = alloc[alloc > 0].sort_values(ascending=False)
        print(f"\n n = {n:>2}:  incremental TRx ~ {trx:,.0f}  (avg {trx/n:,.0f}/rep)")
        print("   " + "  ".join(f"{st}:{int(v)}" for st, v in top.head(8).items()))

    if 20 in results and 40 in results:
        print(f"\nDoubling n from 20 to 40 lifts incremental TRx by only "
              f"{results[40]/results[20]:.2f}x (not 2x) — diminishing returns in action.")
    return results


if __name__ == "__main__":
    df, c = load_min()
    cur, class_rr = run_rates(df, c, 3)
    g = geo_table(df, c)
    comp_mask = False
    for d in PREVENTIVE_PEERS:
        if d != SUBJECT_BRAND:
            comp_mask = comp_mask | (df[d] > 0)
    conv_pool = df[comp_mask & (df[SUBJECT_BRAND] == 0)][c["prescriber"]].nunique()
    gap, marg = sizing(cur, class_rr, conv_pool)
    n_sensitivity(g, marg)
