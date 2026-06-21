"""
================================================================================
 PHARMA COMMERCIAL ANALYTICS — Core Analysis Engine
================================================================================
 Generalized case study: a launch-brand oral receptor-antagonist ("NeuroBalm")
 competing in a 4-drug class, trying to grow from ~7% to a 15% share target.

 Solves four questions:
   Q1  Market trends & opportunities in the drug class
   Q2  Geographic reach / distribution vs the subject brand
   Q3  Assessment of the current incentive-compensation (IC) goal plan
   Q4  Optimal allocation of 'n' new sales reps across states

 USAGE
 -----
   pip install pandas numpy
   python analysis_engine.py --data sample_schema.csv --new_reps 20

 Expected CSV columns (case-insensitive, fuzzy-matched):
   Prescriber ID | HCP State | HCP Title | HCP Specialty | TRx_Month |
   <Drug A> | <Drug B> | <Drug C (subject brand)> | <Drug D>
================================================================================
"""

import argparse, sys
import numpy as np
import pandas as pd

# --------------------------------------------------------------------------- #
# 0. CONFIG — the four drugs in the class + illustrative IC goal plan
# --------------------------------------------------------------------------- #
DRUGS = ["Tervane", "Quibane", "NeuroBalm", "Cefalix"]
SUBJECT_BRAND = "NeuroBalm"
# NeuroBalm's direct preventive competitors (Quibane is acute-only, excluded
# from the head-to-head preventive battleground but still counted in total
# class share, since the growth target is defined against the whole class)
PREVENTIVE_PEERS = ["Tervane", "Cefalix", "NeuroBalm"]

# Illustrative annual TRx goal per state (synthetic, for demonstration).
# In a real engagement this comes from the client's existing IC plan.
IC_GOAL = {
    'AK':500,'AL':3092,'AR':1138,'AZ':3494,'CA':11830,'CO':2337,'CT':5250,'DC':500,
    'DE':657,'FL':13106,'GA':9068,'HI':500,'IA':1648,'ID':726,'IL':9736,'IN':3806,
    'KS':1441,'KY':3104,'LA':3615,'MA':2794,'MD':3739,'ME':502,'MI':4390,'MN':2046,
    'MO':5903,'MS':1046,'MT':500,'NC':7459,'ND':500,'NE':1054,'NH':500,'NJ':10500,
    'NM':500,'NV':1296,'NY':7947,'OH':9565,'OK':1348,'OR':728,'PA':9618,'PR':500,
    'RI':938,'SC':2273,'SD':500,'TN':6585,'TX':25120,'UT':1719,'VA':5619,'VT':500,
    'WA':2235,'WI':2884,'WV':793,'WY':500
}

# Approximate 2020-census-style state population shares (rough secondary
# sanity-check lens only — NOT used as a primary opportunity measure)
POP_SHARE = {
    'CA':0.119,'TX':0.089,'FL':0.066,'NY':0.060,'PA':0.039,'IL':0.038,'OH':0.035,
    'GA':0.032,'NC':0.031,'MI':0.030,'NJ':0.028,'VA':0.026,'WA':0.023,'AZ':0.021,
    'MA':0.021,'TN':0.021,'IN':0.020,'MO':0.018,'MD':0.018,'WI':0.018,'CO':0.017,
    'MN':0.017,'SC':0.015,'AL':0.015,'LA':0.014,'KY':0.013,'OR':0.013,'OK':0.012,
    'CT':0.011,'UT':0.010,'IA':0.010,'NV':0.009,'AR':0.009,'MS':0.009,'KS':0.009,
    'NM':0.006,'NE':0.006,'ID':0.006,'WV':0.005,'HI':0.004,'NH':0.004,'ME':0.004,
    'RI':0.003,'MT':0.003,'DE':0.003,'SD':0.003,'ND':0.002,'AK':0.002,'DC':0.002,
    'VT':0.002,'WY':0.002,'PR':0.010
}

TARGET_SHARE = 0.15  # board's growth target


# --------------------------------------------------------------------------- #
# 1. LOAD & STANDARDIZE
# --------------------------------------------------------------------------- #
def load(path):
    df = pd.read_csv(path) if path.lower().endswith(".csv") else pd.read_excel(path)
    df.columns = [str(c).strip() for c in df.columns]

    def find(cands):
        for c in df.columns:
            cl = c.lower().replace("_", " ").replace(".", " ")
            for k in cands:
                if k in cl:
                    return c
        return None

    cmap = {
        "state":      find(["hcp state", "prescriber state", "state"]),
        "specialty":  find(["specialty", "speciality"]),
        "title":      find(["title", "degree"]),
        "prescriber": find(["prescriber id", "prescriber", "npi"]),
        "month":      find(["month", "date", "trx mon"]),
    }
    for d in DRUGS:
        cmap[d] = find([d.lower()])

    missing = [k for k in ["state"]+DRUGS if cmap.get(k) is None]
    if missing:
        sys.exit(f"Could not auto-map columns: {missing}\nColumns present: {list(df.columns)}")

    for d in DRUGS:
        df[cmap[d]] = pd.to_numeric(df[cmap[d]], errors="coerce").fillna(0)
    if cmap["month"]:
        # Robust date parsing: try standard parse first (unambiguous for
        # ISO-style dates), fall back to day-first only if that mostly fails
        # (day-first is common in exported pharma TRx datasets, e.g. DD/MM/YYYY)
        parsed = pd.to_datetime(df[cmap["month"]], errors="coerce")
        if parsed.isna().mean() > 0.5:
            parsed = pd.to_datetime(df[cmap["month"]], errors="coerce", dayfirst=True)
        df[cmap["month"]] = parsed
    return df, cmap


# --------------------------------------------------------------------------- #
# Q1 — MARKET TRENDS & OPPORTUNITIES
# --------------------------------------------------------------------------- #
def q1_market(df, c):
    print("\n" + "="*78 + "\nQ1  MARKET TRENDS & OPPORTUNITIES\n" + "="*78)
    tot = {d: df[c[d]].sum() for d in DRUGS}
    grand = sum(tot.values())

    print("\n[A] CLASS SIZE & MARKET SHARE (full-history total TRx)")
    for d in DRUGS:
        print(f"    {d:11s}  TRx={tot[d]:>12,.0f}   share={tot[d]/grand*100:5.1f}%")
    print(f"    {'CLASS':11s}  TRx={grand:>12,.0f}")
    print(f"    >>> {SUBJECT_BRAND} full-history share = {tot[SUBJECT_BRAND]/grand*100:.1f}%  "
          f"(target = {TARGET_SHARE*100:.0f}%)")

    # decision-relevant recent-window share (avoids pre-launch distortion)
    if c["month"] and df[c["month"]].notna().any():
        m = df.groupby(df[c["month"]].dt.to_period("M"))[[c[d] for d in DRUGS]].sum()
        m.columns = DRUGS
        recent = m.tail(3).sum()
        cls, prev = recent.sum(), recent[PREVENTIVE_PEERS].sum()
        print(f"    >>> RECENT (trailing 3-mo) share — the decision-relevant figure: "
              f"{recent[SUBJECT_BRAND]/cls*100:.1f}% of class, "
              f"{recent[SUBJECT_BRAND]/prev*100:.1f}% of preventive segment.")
        print(f"    >>> Annualized run-rate: class ~{cls*4:,.0f}/yr, "
              f"{SUBJECT_BRAND} ~{recent[SUBJECT_BRAND]*4:,.0f}/yr; "
              f"{TARGET_SHARE*100:.0f}% target ~{TARGET_SHARE*cls*4:,.0f}/yr "
              f"(~{TARGET_SHARE*cls/recent[SUBJECT_BRAND]:.1f}x current).")

    print("\n[B] PRESCRIBER BREADTH vs DEPTH (a 'writer' = >0 TRx of that drug)")
    for d in DRUGS:
        w = (df[c[d]] > 0)
        writers = df.loc[w, c["prescriber"]].nunique() if c["prescriber"] else w.sum()
        depth = tot[d]/writers if writers else 0
        print(f"    {d:11s}  unique writers={writers:>7,}   TRx/writer={depth:6.1f}")

    if c["specialty"]:
        print("\n[C] SPECIALTY MIX (% of each drug's TRx)")
        sp = df.groupby(c["specialty"])[[c[d] for d in DRUGS]].sum()
        sp.columns = DRUGS
        print((sp/sp.sum()*100).round(1).to_string())

    print("\n[D] GROWTH SINCE LAUNCH (measured from first active month for each drug)")
    if c["month"] and df[c["month"]].notna().any():
        m_full = df.groupby(df[c["month"]].dt.to_period("M"))[[c[d] for d in DRUGS]].sum()
        m_full.columns = DRUGS
        for d in DRUGS:
            nz = m_full[m_full[d] > 0][d]
            if len(nz) > 1:
                g = (nz.iloc[-1]/nz.iloc[0]-1)*100
                print(f"    {d:11s} {g:+8.0f}%   ({len(nz)} active months: "
                      f"{nz.iloc[0]:,.0f} -> {nz.iloc[-1]:,.0f})")

    print("\n[E] CONVERSION POOL — prescribers writing a preventive competitor but NOT the subject brand")
    comp_mask = False
    for d in PREVENTIVE_PEERS:
        if d != SUBJECT_BRAND:
            comp_mask = comp_mask | (df[c[d]] > 0)
    pool = df[comp_mask & (df[c[SUBJECT_BRAND]] == 0)]
    pw = pool[c["prescriber"]].nunique() if c["prescriber"] else len(pool)
    pt = sum(pool[c[d]].sum() for d in PREVENTIVE_PEERS if d != SUBJECT_BRAND)
    print(f"    Competitor-only (preventive) writers not reached: {pw:,}")
    print(f"    TRx they currently send to competitors (addressable pool): {pt:,.0f}")
    return tot, grand


# --------------------------------------------------------------------------- #
# Q2 — GEOGRAPHIC REACH / DISTRIBUTION
# --------------------------------------------------------------------------- #
def q2_geography(df, c):
    print("\n" + "="*78 + "\nQ2  GEOGRAPHIC REACH vs SUBJECT BRAND\n" + "="*78)
    g = df.groupby(c["state"])[[c[d] for d in DRUGS]].sum()
    g.columns = DRUGS
    g["CLASS"] = g[DRUGS].sum(axis=1)
    g[f"{SUBJECT_BRAND}_share_%"] = (g[SUBJECT_BRAND]/g["CLASS"]*100).round(1)

    if c["prescriber"]:
        for d in DRUGS:
            g[f"{d}_writers"] = df[df[c[d]] > 0].groupby(c["state"])[c["prescriber"]].nunique()
        g = g.fillna(0)
        comp_writers = sum(g[f"{d}_writers"] for d in PREVENTIVE_PEERS if d != SUBJECT_BRAND)
        g["reach_gap"] = (comp_writers - g[f"{SUBJECT_BRAND}_writers"]).round(0)

    g = g.sort_values("CLASS", ascending=False)
    cols = ["CLASS", SUBJECT_BRAND, f"{SUBJECT_BRAND}_share_%"] + \
           [k for k in [f"{SUBJECT_BRAND}_writers", "reach_gap"] if k in g.columns]
    print("\n[A] BIGGEST MARKETS & SUBJECT-BRAND PENETRATION (top 15 states by class TRx)")
    print(g[cols].head(15).to_string())

    natl = df[c[SUBJECT_BRAND]].sum()/sum(df[c[d]].sum() for d in DRUGS)*100
    ws = g[(g["CLASS"] >= g["CLASS"].median()) & (g[f"{SUBJECT_BRAND}_share_%"] < natl)]
    print(f"\n[B] WHITE-SPACE: large markets below national average share ({natl:.1f}%)")
    print(ws[cols].head(12).to_string())
    return g


# --------------------------------------------------------------------------- #
# Q3 — IC GOAL ASSESSMENT
# --------------------------------------------------------------------------- #
def q3_ic(df, c, geo=None):
    print("\n" + "="*78 + "\nQ3  ASSESSMENT OF THE CURRENT IC GOAL PLAN\n" + "="*78)
    goal = pd.Series(IC_GOAL, name="goal")
    total = goal.sum()
    print(f"\n[A] National annual TRx goal = {total:,} across {len(goal)} states/territories")

    floor = goal[goal <= 502]
    print(f"\n[B] FLOOR EFFECT — {len(floor)} states at the flat ~500 minimum: "
          f"{sorted(floor.index)} ({floor.sum()/total*100:.1f}% of national goal)")

    print("\n[C] CONCENTRATION (top 5 states by goal)")
    for s, v in goal.sort_values(ascending=False).head(5).items():
        print(f"    {s}: {v:,} ({v/total*100:.1f}% of national goal)")

    print("\n[D] DOES THE GOAL TRACK OPPORTUNITY?")
    comp = pd.DataFrame({"goal": goal})
    comp["goal_%"] = comp["goal"]/total*100
    comp["pop_%"] = pd.Series(POP_SHARE)*100
    if geo is not None:
        comp["class_TRx"] = geo["CLASS"]
        comp["mkt_%"] = comp["class_TRx"]/comp["class_TRx"].sum()*100
        comp["goal_vs_mkt"] = (comp["goal_%"]/comp["mkt_%"]).round(2)
        comp["cur_brand"] = geo[SUBJECT_BRAND]
        comp["implied_growth_x"] = (comp["goal"]/comp["cur_brand"].replace(0, np.nan)).round(2)
    print(comp.sort_values("goal", ascending=False).head(12).round(2).to_string())

    if geo is not None:
        print("\n[E] RECOMMENDED RE-BASE — distribute national goal by opportunity index")
        opp = build_opportunity(geo)
        # re-base to the SHARE TARGET implied national total, not the stale current total
        class_run_rate = geo["CLASS"].sum()
        rebase_total = TARGET_SHARE * class_run_rate
        rebased = (opp/opp.sum()*rebase_total).round(0)
        out = pd.DataFrame({"current_goal": goal, "rebased_goal": rebased})
        out["change"] = (out["rebased_goal"] - out["current_goal"]).round(0)
        print(f"    Rebased national total = {rebase_total:,.0f} "
              f"({TARGET_SHARE*100:.0f}% of class run-rate {class_run_rate:,.0f})")
        print(out.sort_values("change").to_string())
        return out
    return comp


# --------------------------------------------------------------------------- #
# OPPORTUNITY INDEX
# --------------------------------------------------------------------------- #
def build_opportunity(geo):
    g = geo.copy()
    comp_drugs = [d for d in PREVENTIVE_PEERS if d != SUBJECT_BRAND]
    conv = sum(g[d] for d in comp_drugs)
    share = g[SUBJECT_BRAND]/g["CLASS"].replace(0, np.nan)
    head = (g["CLASS"] * (TARGET_SHARE - share)).clip(lower=0)
    reach = g["reach_gap"] if "reach_gap" in g.columns else pd.Series(0, index=g.index)
    z = lambda s: (s - s.min())/(s.max() - s.min() + 1e-9)
    return (0.45*z(conv.fillna(0)) + 0.35*z(head.fillna(0)) + 0.20*z(reach.fillna(0))).fillna(0)


# --------------------------------------------------------------------------- #
# Q4 — ALLOCATE 'n' NEW REPS
# --------------------------------------------------------------------------- #
def q4_allocate(df, c, geo, n):
    print("\n" + "="*78 + f"\nQ4  OPTIMAL ALLOCATION OF n={n} NEW REPS\n" + "="*78)
    opp = build_opportunity(geo)

    alloc = pd.Series(0, index=opp.index)
    SAT = 0.65
    for _ in range(n):
        marginal = opp * (SAT ** alloc)
        alloc[marginal.idxmax()] += 1

    out = pd.DataFrame({
        "opportunity_index": opp.round(3),
        "class_TRx": geo["CLASS"],
        f"{SUBJECT_BRAND}_share_%": geo[f"{SUBJECT_BRAND}_share_%"],
        "reps_allocated": alloc,
    }).sort_values("reps_allocated", ascending=False)
    print("\n[A] ALLOCATION (states receiving >=1 new rep)")
    print(out[out["reps_allocated"] > 0].to_string())
    print(f"\n    Check: total allocated = {alloc.sum()} (should equal n={n})")
    print("    Method: greedy marginal-return — each rep goes to the state with the")
    print("    highest remaining opportunity score, with a 0.65 saturation discount")
    print("    applied per existing rep in that state (diminishing returns).")
    return out


# --------------------------------------------------------------------------- #
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, help="Prescriber-level TRx dataset (.csv or .xlsx)")
    ap.add_argument("--new_reps", type=int, default=20, help="n new reps to allocate")
    a = ap.parse_args()

    df, c = load(a.data)
    print(f"Loaded {len(df):,} rows. Column map: "
          + ", ".join(f"{k}->{v}" for k, v in c.items() if v))

    q1_market(df, c)
    geo = q2_geography(df, c)
    q3_ic(df, c, geo)
    q4_allocate(df, c, geo, a.new_reps)
    print("\nDone.")


if __name__ == "__main__":
    main()
