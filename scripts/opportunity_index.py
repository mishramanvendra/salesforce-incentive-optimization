"""
================================================================================
 OPPORTUNITY INDEX — standalone demonstration
================================================================================
 A minimal, heavily-commented standalone implementation of the opportunity-
 scoring methodology, intended as a readable reference independent of the
 full analysis pipeline. See docs/METHODOLOGY.md for the full derivation.

 Run: python opportunity_index.py --data sample_schema.csv
================================================================================
"""
import argparse
import numpy as np
import pandas as pd

DRUGS = ["Tervane", "Quibane", "NeuroBalm", "Cefalix"]
SUBJECT_BRAND = "NeuroBalm"
COMPETITOR_PREVENTIVE_DRUGS = ["Tervane", "Cefalix"]   # excludes acute-only Quibane
TARGET_SHARE = 0.15

WEIGHTS = {"convert": 0.45, "headroom": 0.35, "reach": 0.20}


def min_max_scale(series: pd.Series) -> pd.Series:
    """Rescale a series to 0-1: lowest value -> 0, highest -> 1."""
    lo, hi = series.min(), series.max()
    return (series - lo) / (hi - lo + 1e-9)


def compute_opportunity_index(state_table: pd.DataFrame) -> pd.DataFrame:
    """
    Given a per-state table with columns:
        CLASS, NeuroBalm, Tervane, Cefalix, reach_gap
    Return the same table with three new columns:
        convert_raw, headroom_raw, reach_raw   (the three raw components)
        convert_scaled, headroom_scaled, reach_scaled  (0-1 normalized)
        opportunity_score  (the final weighted blend)
    """
    t = state_table.copy()

    # --- Component 1: Convert ---
    # Sum of competitor PREVENTIVE drug volume (acute-only competitor excluded
    # since those prescriptions are not realistic conversion targets)
    t["convert_raw"] = sum(t[d] for d in COMPETITOR_PREVENTIVE_DRUGS)

    # --- Component 2: Headroom ---
    # Market size x the gap between current share and target share, floored at 0
    current_share = t[SUBJECT_BRAND] / t["CLASS"]
    t["headroom_raw"] = (t["CLASS"] * (TARGET_SHARE - current_share)).clip(lower=0)

    # --- Component 3: Reach gap ---
    # Already computed upstream (competitor writers minus subject-brand writers)
    t["reach_raw"] = t["reach_gap"]

    # --- Normalize each to 0-1 ---
    t["convert_scaled"] = min_max_scale(t["convert_raw"])
    t["headroom_scaled"] = min_max_scale(t["headroom_raw"])
    t["reach_scaled"] = min_max_scale(t["reach_raw"])

    # --- Weighted combination ---
    t["opportunity_score"] = (
        WEIGHTS["convert"] * t["convert_scaled"] +
        WEIGHTS["headroom"] * t["headroom_scaled"] +
        WEIGHTS["reach"] * t["reach_scaled"]
    )

    return t.sort_values("opportunity_score", ascending=False)


def build_state_table(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate a prescriber-level dataframe into the per-state table the
    opportunity index needs."""
    g = df.groupby("HCP State")[DRUGS].sum()
    g["CLASS"] = g[DRUGS].sum(axis=1)
    for d in DRUGS:
        g[f"{d}_writers"] = df[df[d] > 0].groupby("HCP State")["Prescriber ID"].nunique()
    g = g.fillna(0)
    comp_writers = sum(g[f"{d}_writers"] for d in COMPETITOR_PREVENTIVE_DRUGS)
    g["reach_gap"] = comp_writers - g[f"{SUBJECT_BRAND}_writers"]
    return g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    args = ap.parse_args()

    df = pd.read_csv(args.data)
    for d in DRUGS:
        df[d] = pd.to_numeric(df[d], errors="coerce").fillna(0)

    state_table = build_state_table(df)
    result = compute_opportunity_index(state_table)

    print("\nOPPORTUNITY INDEX — top 15 states\n" + "="*72)
    cols = ["CLASS", SUBJECT_BRAND, "convert_raw", "headroom_raw", "reach_raw",
            "convert_scaled", "headroom_scaled", "reach_scaled", "opportunity_score"]
    print(result[cols].head(15).round(3).to_string())

    print("\nWeights used:", WEIGHTS)
    print("Formula: opportunity = 0.45*convert + 0.35*headroom + 0.20*reach "
          "(each component min-max scaled 0-1 first)")


if __name__ == "__main__":
    main()
