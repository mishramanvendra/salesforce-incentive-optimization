# Pharma Commercial Analytics: Salesforce & Incentive Optimization

A self-directed case study in pharmaceutical commercial analytics — market sizing, geographic
white-space analysis, incentive-compensation (IC) design, and salesforce deployment — built on
a simulated prescriber-level dataset.

> **Note on origin:** This project is a generalized, self-authored case study inspired by the
> kind of commercial-analytics problems faced by specialty pharma launch brands. All company
> names, drug names, and the dataset are fictional and were constructed for this project. No
> proprietary or confidential third-party material is included.

---

## The business problem

**Aurinex Therapeutics** markets **NeuroBalm**, an oral receptor-antagonist drug for the
**preventive treatment of migraine**, launched roughly eight months ago. It competes against
three other oral drugs in the same class:

| Drug | Indication | Role |
|---|---|---|
| **Cefalix** | Acute + Preventive | Broadest label, likely class leader |
| **Tervane** | Preventive + Chronic | NeuroBalm's most direct competitor |
| **Quibane** | Acute only | Different use-occasion, not a preventive substitute |
| **NeuroBalm** | Preventive only | The subject brand |

The board has set a target: **grow NeuroBalm from its current ~7% share of the oral class to
15% within one year** — roughly a 2x increase in prescription volume. The company plans to add
**n new sales representatives** to its existing 40-person field force.

This project answers four questions a commercial-analytics team would actually be asked to solve:

1. **Market trends & opportunities** — what does the prescribing data say about where growth
   can come from?
2. **Geographic reach** — how does NeuroBalm's footprint compare to competitors, state by state?
3. **Incentive-compensation assessment** — is the current sales-goal plan fair and achievable,
   and how should it be redesigned?
4. **Salesforce deployment** — how should new reps be allocated across states to maximize
   incremental prescriptions?

---

## Repo structure

```
.
├── README.md                          ← you are here
├── scripts/
│   ├── analysis_engine.py             ← core Q1–Q4 analysis (pandas)
│   ├── rep_sizing.py                  ← data-anchored headcount sizing & n-sensitivity
│   ├── opportunity_index.py           ← the opportunity-scoring methodology, standalone
│   └── geo_windows.py                 ← time-window-consistent geographic breakdown
├── docs/
│   ├── METHODOLOGY.md                 ← full write-up of the opportunity-index formula
│   ├── FINDINGS.md                    ← summary of the analytical findings
│   └── ASSUMPTIONS_AND_LIMITATIONS.md ← every assumption, stated explicitly
└── sample_data/
    └── sample_schema.csv              ← anonymized schema example (synthetic data)
```

---

## Key methodology: the opportunity index

The centerpiece of this project is a transparent, three-component **opportunity index** used
to (a) redesign IC goals and (b) allocate new sales reps across states. Full derivation is in
[`docs/METHODOLOGY.md`](docs/METHODOLOGY.md); the short version:

```
Opportunity(state) = 0.45 × Convert(state) + 0.35 × Headroom(state) + 0.20 × Reach(state)
```

where each component is independently observable from prescribing data and rescaled to a
common 0–1 range before weighting:

- **Convert** — competitor preventive-drug volume in that state (the "warm" conversion pool)
- **Headroom** — market size × the gap between current share and the target share
- **Reach** — competitor-prescribing physicians not yet reached by the subject brand

This single score then drives two downstream decisions:
- **IC goal redistribution** — each state's goal share = its opportunity share
- **Rep allocation** — reps assigned one at a time via greedy marginal-return, with a
  saturation factor to avoid over-concentrating headcount in any one state

---

## Key findings (illustrative — see `docs/FINDINGS.md` for full detail)

- A naive full-history share calculation understates the brand's true position by roughly 4x,
  because it averages in nearly two years of pre-launch zero-sales months. The decision-relevant
  metric is the **trailing 3-month run-rate**, not the lifetime average — a recurring pitfall in
  fast-launch brand analytics.
- The current IC goal plan is **below the brand's own current run-rate** and only ~40% of what
  the growth target requires — meaning the sales force could hit its numbers without the company
  making any progress toward its actual goal.
- Twelve states share an identical flat minimum goal — a clear sign of an administrative default
  rather than a market-sized estimate.
- Goal-vs-market-share analysis reveals a **3.15x to 0.6x spread** in implied required growth
  across states — some territories are being asked for unrealistic growth, others are already
  exceeding a goal that was never raised to reflect their performance.
- New reps alone — even optimally allocated — close only roughly a quarter to a third of the
  total growth gap. The reachable conclusion: headcount is a necessary but **not sufficient**
  lever; conversion of competitor-prescribing physicians and reach into under-penetrated primary
  care segments matter more.

---

## How to run

```bash
pip install pandas numpy
python scripts/analysis_engine.py --data sample_data/sample_schema.csv --new_reps 20
python scripts/rep_sizing.py
python scripts/geo_windows.py
```

Each script is self-contained and documented inline. The sample data is fully synthetic
(randomly generated to match the real schema) — substitute your own prescriber-level dataset
with the same column structure to run on real data.

---

## Why this project

I built this as a structured exercise in commercial pharma analytics after working through a
similar case-style problem. The goal was to practice translating ambiguous business questions
into a reproducible, defensible analytical pipeline — and to be honest about every assumption
along the way (documented in `docs/ASSUMPTIONS_AND_LIMITATIONS.md`), since assumption transparency
is, in my view, the difference between an analysis that informs a decision and one that just
produces numbers.
