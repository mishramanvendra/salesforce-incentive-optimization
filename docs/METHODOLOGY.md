# Methodology: The Opportunity Index

This document derives, from first principles, the scoring method used to (a) redistribute
incentive-compensation goals and (b) allocate new sales representatives across states.

## The problem

Given prescriber-level data across a 4-drug competitive class, and a national target ("grow
the subject brand from ~7% to 15% share within a year"), how do you decide:

1. How much of the incentive-comp goal should each state carry?
2. Which states should new sales representatives be deployed to?

Both questions need the same underlying answer: **a single, defensible "how much winnable
business is here?" score per state.**

## Why the score cannot be derived from the existing goal plan

A natural shortcut would be to use the current per-state goals as a proxy for opportunity.
This is **methodologically invalid** for one reason: the current goal plan is the very thing
being audited in this analysis. If "opportunity" is built from the goal, and the goal is then
compared against that same opportunity measure, the comparison is circular — every state will
appear "correctly goaled" by construction, because the measure and the thing being measured
are mathematically identical.

Opportunity must be derived from **independent, observable market facts** — things that are
true regardless of what any existing goal document says.

## The three components

| Component | Formula | Rationale |
|---|---|---|
| **Convert** | Σ(competitor preventive-drug TRx in state) | Physicians who already prescribe a preventive competitor are the lowest-friction conversion targets — they're already comfortable with this drug class, they simply haven't chosen the subject brand |
| **Headroom** | Class TRx × (target share − current share), floored at 0 | The structural size of the gap between where the brand is and where it needs to be, scaled by market size |
| **Reach** | competitor writers − subject-brand writers | The breadth opportunity: physicians prescribing competitors who have never been reached by the subject brand |

Each component is observable directly from prescribing data; none depends on any pre-existing
goal or target allocation.

## Step 1: Normalize to a common scale

The three raw components are in incompatible units — TRx counts are in the tens or hundreds of
thousands, writer counts are in the hundreds. Before they can be combined, each is rescaled to
a common 0–1 range using min-max normalization:

```
z(x_state) = (x_state − min(x across all states)) / (max(x across all states) − min(x across all states))
```

After this step, the state with the highest raw value on a given component scores 1.0, the
lowest scores 0.0, and all others fall proportionally in between.

## Step 2: Combine with weights

```
Opportunity(state) = 0.45 × z(Convert) + 0.35 × z(Headroom) + 0.20 × z(Reach)
```

The weights are a deliberate, stated judgment — not derived from a statistical model — and are
intentionally tilted toward **Convert**, on the reasoning that converting an already-comfortable
prescriber from a competitor is the fastest-to-realize source of incremental volume, ahead of
structural headroom (which takes longer to capture) and reach (which requires the slowest,
most resource-intensive activity: recruiting net-new prescribers).

**This is the most challengeable assumption in the model**, and is treated as such throughout
this project (see `ASSUMPTIONS_AND_LIMITATIONS.md`). The state-level *ranking* of opportunity
is empirically stable across a wide range of alternative weightings — but the weights
themselves should ideally be estimated from a promotion-response model (TRx as a function of
field activity) rather than assumed, if call-activity data were available.

## Step 3a: Driving the IC goal redesign

Each state's share of the **national opportunity total** becomes its share of the **re-based
national goal**:

```
Goal(state) = [Opportunity(state) / Σ Opportunity(all states)] × National Target
```

Where National Target = target share × current class run-rate (i.e., the absolute prescription
volume the brand needs to capture 15% of the market), not the stale total of the current,
under-set goal plan.

This guarantees, by construction, that the sum of all state-level goals equals the national
target exactly — bottom-up and top-down reconcile.

## Step 3b: Driving rep allocation

Reps are allocated one at a time via a **greedy marginal-return algorithm**:

```
for each of n new reps:
    assign the rep to argmax(Opportunity(state) × Saturation^(reps already in state))
```

Where `Saturation = 0.65` is a diminishing-returns discount: the *k*-th rep placed in a given
state captures only `0.65^(k-1)` of that state's full opportunity value, reflecting that the
warmest, most accessible targets are captured first and subsequent reps in the same territory
face increasing marginal difficulty.

This produces a different (and more defensible) allocation than either:
- **Proportional allocation** (rep count ∝ opportunity share) — which can over-concentrate
  headcount in the single largest state without capturing diminishing returns
- **Equal allocation** — which ignores opportunity differences entirely

## Alternative methods considered (and why they were not used)

| Alternative | Why considered | Why not chosen as primary method |
|---|---|---|
| **Simple rank-sum** (rank each component, add ranks) | Simpler, no scaling math | Discards magnitude — a state that leads by a wide margin on one dimension is treated identically to a state that barely leads. Tested directly: the rank method and the min-max method disagree on 2 of 5 states tested, specifically where one state has a large lead on one component but a small disadvantage on another |
| **Single-metric (headroom only)** | Cleanest, ties directly to the target | Cannot distinguish *why* a state is under-penetrated — a state with low share due to a large untapped conversion pool needs a different sales approach than one with low share due to a coverage gap. Headroom alone collapses both into the same number and recommends the same action |
| **Promotion-response regression** | The empirically correct gold-standard approach | Requires field call-activity data (calls, samples) alongside prescribing outcomes to estimate a response curve. This dataset contains prescribing data only — no field-activity data — so the regression's required inputs don't exist here. Flagged as the natural next step if richer data becomes available |

## Validation: does the method survive a sanity check?

A useful audit question: *"would the conclusions change materially with a different but
reasonable choice of weights?"* Spot-checking the top-ranked states under alternative
weightings (e.g., equal 33/33/33, or conversion-heavy 60/25/15) shows the top 4–5 states are
stable across all reasonable weightings — the magnitude of each state's score shifts, but the
overall prioritization (which states receive the most goal increase and the most reps) does
not change materially. This robustness is itself evidence that the method's *conclusions* are
not an artifact of the specific weight choice, even though the weight choice itself remains a
stated, challengeable assumption.
