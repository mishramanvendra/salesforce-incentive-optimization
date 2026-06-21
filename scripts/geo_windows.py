"""
================================================================================
 GEOGRAPHIC BREAKDOWN — consistent time-window comparison
================================================================================
 Produces per-state market/share/reach figures on TWO time windows so the
 share figures are decision-relevant rather than distorted by a long
 pre-launch history:

   Window A = SINCE LAUNCH   : every month with subject-brand TRx > 0
   Window B = TRAILING 3 MO  : the current run-rate snapshot

 Run: python geo_windows.py --data sample_schema.csv
================================================================================
"""
import argparse
import pandas as pd

DRUGS = ["Tervane", "Quibane", "NeuroBalm", "Cefalix"]
SUBJECT_BRAND = "NeuroBalm"
COMPETITOR_PREVENTIVE_DRUGS = ["Tervane", "Cefalix"]


def window_table(df, periods):
    sub = df[df["TRx_Month"].dt.to_period("M").isin(periods)]
    g = sub.groupby("HCP State")[DRUGS].sum()
    g["CLASS"] = g[DRUGS].sum(axis=1)
    g[f"{SUBJECT_BRAND}_share_%"] = (g[SUBJECT_BRAND]/g["CLASS"]*100).round(1)
    for d in DRUGS:
        g[f"{d}_writers"] = sub[sub[d] > 0].groupby("HCP State")["Prescriber ID"].nunique()
    g = g.fillna(0)
    comp_w = sum(g[f"{d}_writers"] for d in COMPETITOR_PREVENTIVE_DRUGS)
    g["reach_gap"] = (comp_w - g[f"{SUBJECT_BRAND}_writers"]).round(0)
    return g.sort_values("CLASS", ascending=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    args = ap.parse_args()

    df = pd.read_csv(args.data)
    for d in DRUGS:
        df[d] = pd.to_numeric(df[d], errors="coerce").fillna(0)
    # Robust date parsing: try ISO/standard format first (unambiguous),
    # fall back to day-first (common in exported pharma TRx datasets) only
    # if the standard parse fails to produce valid dates.
    parsed = pd.to_datetime(df["TRx_Month"], errors="coerce")
    if parsed.isna().mean() > 0.5:
        parsed = pd.to_datetime(df["TRx_Month"], errors="coerce", dayfirst=True)
    df["TRx_Month"] = parsed

    m = df.groupby(df["TRx_Month"].dt.to_period("M"))[SUBJECT_BRAND].sum()
    active = m[m > 0].index
    last3 = m.index[-3:]

    print(f"Since-launch window: [{active.min()} .. {active.max()}] ({len(active)} months)")
    print(f"Trailing-3 window:   [{last3.min()} .. {last3.max()}]\n")

    for label, periods in [("SINCE LAUNCH", active), ("TRAILING 3 MONTHS", last3)]:
        g = window_table(df, periods)
        natl = g[SUBJECT_BRAND].sum()/g["CLASS"].sum()*100
        print("="*72)
        print(f"{label}  |  national {SUBJECT_BRAND} share = {natl:.1f}%")
        print("="*72)
        cols = ["CLASS", SUBJECT_BRAND, f"{SUBJECT_BRAND}_share_%",
                f"{SUBJECT_BRAND}_writers", "reach_gap"]
        out = g[cols].head(12).copy()
        out["CLASS"] = (out["CLASS"]/1000).round(0).astype(int).astype(str) + "k"
        print(out.to_string())
        print()


if __name__ == "__main__":
    main()
