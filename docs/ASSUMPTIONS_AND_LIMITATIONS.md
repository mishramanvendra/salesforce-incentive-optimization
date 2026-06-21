# Assumptions & Limitations

Every analysis rests on assumptions. This document states them explicitly, rather than
burying them in code comments, because an assumption that isn't stated is an assumption that
can't be challenged or corrected.

## Data & measurement assumptions

**1. Time window for "current" metrics.** The brand's current share and run-rate are computed
on a **trailing 3-month** basis, not the full historical dataset. The full-history average is
distorted by a long pre-launch period during which the subject brand had zero sales — using it
would understate current performance by roughly 4x in this dataset. The trailing-3-month window
is the most defensible balance between recency (capturing the brand's actual current position)
and stability (smoothing single-month noise). A secondary 8-month "since-launch" window is also
computed and shown alongside, both to demonstrate the brand's growth trajectory and as a
robustness check — the geographic ranking of opportunity is stable across both windows, even
though the absolute share figures differ.

**2. Date parsing.** Dates are parsed day-first (DD/MM/YYYY). This was cross-validated against
the brand's known launch date — the dataset's first non-zero month for the subject brand aligns
exactly with the stated approval/launch date under this parsing convention.

**3. Market share denominator.** "15% share" is measured against the full 4-drug class,
including the acute-only competitor, because that is how the growth target was defined. This is
a deliberately conservative choice — excluding the acute-only drug would make the subject
brand's share figure look meaningfully better, but would silently redefine the target. The
preventive-only segment share (excluding the acute-only competitor) is reported separately as a
secondary, complementary lens, never as a substitute for the primary metric.

**4. Conversion pool excludes the acute-only competitor.** Although the acute-only competitor
is included in the market-share denominator (per Assumption 3), its prescription volume is
*excluded* from the "conversion pool" / "warm prescribers" calculation. The reasoning: an
acute-treatment prescription is not a clinically interchangeable substitute for a preventive
drug — a physician prescribing an acute drug for breakthrough attacks is not a realistic
near-term conversion target for a preventive drug, even if they prescribe both for the same
patient. Counting that volume as "addressable" would overstate the realistic opportunity.
*Both choices (3 and 4) are intentionally the more conservative option in each case — neither
flatters the subject brand's position.*

**5. The dataset is treated as the full prescribing universe**, not a panel sample requiring
projection factors. If the underlying data source were a sampled panel (e.g., a syndicated
prescription database with partial pharmacy coverage), absolute volumes would need adjustment,
though the relative conclusions (share ranking, geographic prioritization, goal misalignment)
would likely be robust to that adjustment.

## Methodology assumptions

**6. Opportunity-index weights (45/35/20)** are a stated, judgment-based starting point — not
derived from a fitted model. They are robust in the sense that the top-ranked states are stable
under reasonable alternative weightings (tested and documented in `METHODOLOGY.md`), but the
exact weights should be treated as a tunable parameter, ideally to be replaced by weights
estimated from a promotion-response model if field-activity data become available.

**7. The new-rep marginal productivity discount (50% of incumbent average)** and the
**per-rep saturation factor (0.65)** are illustrative placeholders, not empirically fitted
parameters. They were chosen because they produce commercially intuitive results (the largest
markets absorb 3–4 reps before saturating — consistent with general field-force literature on
territory diminishing returns) rather than being derived from this brand's own historical
rep-productivity data, which was not available in this dataset. The qualitative conclusion these
parameters support — that headcount alone closes only a modest fraction of the total growth
gap — is robust across a wide range of plausible parameter values; the precise fraction is not.

**8. Reps are assumed to causally drive incremental prescriptions.** This is the single
largest unstated assumption in any salesforce-deployment recommendation, and is worth being
explicit about: the available data shows *correlation* between market characteristics and
prescribing volume, not a measured causal effect of field activity. In practice, payer/formulary
access is frequently the dominant driver of prescribing behavior in specialty pharma, and no
volume of field deployment overcomes restrictive formulary placement. A rigorous causal
estimate would require either a test-and-control territory pilot or a promotion-response
regression using historical call-activity data — neither of which exists in this dataset.

**9. The growth target's one-year timeline is treated as fixed**, and the analysis does not
model competitive response (i.e., it assumes competitor brands' growth rates are unaffected by
the subject brand's strategy). In a genuinely growing market category, this is a more
defensible simplification than in a flat or declining one, since incremental share can be won
from new-patient volume entering the category rather than exclusively from existing competitor
patients — but it remains a simplification.

## What would most improve this analysis

In rough priority order, the data this analysis would most benefit from but does not have:

1. **Payer/formulary coverage data** by plan and state — likely the single largest unmodeled
   driver of prescribing behavior
2. **Field call-activity data** (rep visits, samples distributed) paired with prescribing
   outcomes, to estimate a genuine promotion-response curve rather than assume one
3. **New-to-brand (NBRx) prescription data**, as a leading indicator of share momentum that
   would surface 2–3 months ahead of changes in total TRx
4. **Patient-level persistency and adherence data**, relevant given the differences in dosing
   convenience across competing drugs in this class
5. **A validated, non-panel-sample data source**, if the underlying dataset is in fact a
   projected panel rather than a census of all prescriptions

None of these gaps invalidate the analysis as presented — they define its boundary, and stating
that boundary explicitly is part of making the analysis genuinely useful to a decision-maker
rather than overstating its certainty.
