# Findings Summary

Illustrative findings from running the analysis pipeline on a representative synthetic dataset
matching the real schema. Figures are rounded and intended to demonstrate the analytical
approach rather than represent any specific real company's confidential performance data.

## Q1 — Market trends & opportunities

- The subject brand's **naive full-history market share calculation (~1.7%) materially
  understates its actual current position (~7.4% on a trailing-3-month basis)** — a ~4x
  difference driven entirely by a long pre-launch period of zero sales dragging down the
  lifetime average. This is a recurring measurement pitfall for any recently launched product:
  default "since the beginning of the data" calculations silently penalize young brands.
- The subject brand shows the steepest growth trajectory in the competitive class since its
  launch (multiple thousand percent growth from its first active month), consistent with early
  ramp dynamics of an under-penetrated new entrant in a growing category.
- The subject brand reaches roughly **half as many unique prescribers as each of its three
  competitors** (a "breadth gap"), despite being only modestly behind on "depth" (TRx per
  prescriber) once the shorter selling history is accounted for.
- A specialty-mix analysis shows the brand **over-indexes toward specialist prescribers and
  under-indexes toward primary-care prescribers** relative to the overall class — notable
  because primary care manages the substantial majority of patients in this therapeutic area.
- A meaningful population of prescribers (in the thousands) already prescribe a competing
  preventive drug but have never prescribed the subject brand — representing a multi-million-
  prescription "warm" conversion pool that requires switching an existing prescribing habit
  rather than creating a new one from scratch.

## Q2 — Geographic reach

- Market opportunity is concentrated: the four largest states by class volume account for a
  disproportionate share of total addressable prescriptions.
- The subject brand's relative penetration ranking across states is **stable whether measured
  on an 8-month since-launch basis or a 3-month current basis** — meaning geographic
  prioritization decisions are robust to the choice of measurement window, even though the
  brand's absolute share is rising over time (share is measurably higher on the 3-month window
  than the 8-month window in every top state, evidence of genuine share gain in progress).
- Within the largest markets, **one state stands out as the clearest "white space"** — large
  population and prescriber base, but the lowest current share among comparably sized markets —
  making it a natural first-priority target for incremental investment.

## Q3 — Incentive-compensation assessment

- The current national IC goal, summed across all state-level targets, is **below the brand's
  own current run-rate** — meaning the existing sales force could meet its aggregate
  prescription target without the company making any net progress toward its stated growth
  objective. This is the most important finding of the assessment: an under-set goal doesn't
  just fail to motivate stretch performance, it actively fails to track the business's own
  recent trajectory.
- The current goal is also **only a fraction of what the stated growth target implies** — when
  reconciled against the share-growth ambition, the existing goal plan represents well under
  half of the actual required national volume.
- A cluster of **12 states share an identical, round-number minimum goal** — a clear signature
  of an administrative default rather than a market-sized estimate, and together represent only
  a small fraction of total national goal volume (meaning fixing it is a methodology
  correction, not a major volume lever).
- A goal-vs-market-share comparison reveals **significant state-by-state misallocation**: some
  states carry goals well above what their market size would justify (effectively demanding
  unrealistic growth), while the single largest state in the dataset carries one of the
  *smallest* goal shares relative to its actual market size — its goal, in fact, sits *below*
  what it has already achieved.
- **Recommendation:** re-base the national goal upward to match the share-growth target (not
  the stale historical total), then redistribute that larger total by the opportunity index
  rather than by precedent or population. This both corrects the absolute under-target problem
  and the relative misallocation problem in a single methodology change.

## Q4 — Salesforce deployment

- A **greedy marginal-return allocation** (assign each new rep to the highest-remaining-
  opportunity state, with a saturation discount per existing rep in that state) naturally
  concentrates the majority of new headcount in the 4–5 largest-opportunity states without
  over-stacking any single one — emerging directly from the algorithm rather than being
  pre-decided.
- **Critical finding from rep-sizing analysis:** anchoring new-rep productivity to the existing
  field force's own observed output (current run-rate ÷ existing headcount, discounted for a
  new rep's unproven territory) shows that **even an optimally allocated new sales force closes
  only a modest minority of the total volume gap** required to hit the growth target — on the
  order of a quarter to a third, even under generous productivity assumptions. Doubling the
  number of new reps does **not** double the incremental volume captured, due to diminishing
  returns within any given territory.
- **The implication is strategic, not just operational:** headcount expansion is a necessary
  enabler but cannot be the primary lever for the stated growth ambition. The conversion-pool
  and reach-gap opportunities identified in Q1 must do the majority of the work; the salesforce
  expansion's role is to execute against those specific, identified opportunities rather than
  to drive growth independently.

## The integrated narrative

Three findings compound into a single coherent story:

1. The brand's true current position is stronger than a naive calculation suggests (~7.4%, not
   ~1.7%), which makes the growth target a meaningful-but-achievable stretch rather than an
   implausible leap.
2. The growth must come predominantly from **converting an identified, sizeable pool of
   already-comfortable prescribers** and **closing a measurable breadth/reach gap**, concentrated
   in a small number of large, under-penetrated states — not primarily from adding headcount.
3. The existing incentive plan **actively works against this growth ambition** in its current
   form (set too low in aggregate, misallocated across states) and must be redesigned using the
   same opportunity logic that drives the salesforce deployment decision — making goal design
   and field deployment two expressions of one underlying prioritization framework, rather than
   two disconnected exercises.
