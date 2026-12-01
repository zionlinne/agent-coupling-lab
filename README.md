# Agent Coupling Lab

Exploratory research on architecture-induced compute demand and the failure boundaries of programmable control in agentic systems.

## Start here
- [Latest research note (29 November 2026, text-only extraction)](reports/PCFB_Research_Note_v0.1.extracted.md)
- [Architecture-Induced Compute Demand technical report (28 November 2026, text-only extraction)](reports/MHA_Architecture_Induced_Compute_Demand_Report.extracted.md)
- [FL-OST-01 full-load open-task report (Chinese)](reports/FL-OST-01-report.md)
- [Nonblind dirty-input probe](reports/FL-OST-01-dirty-probe.md)
- [Historical closed-task data](data/closed-task/) and [open-task data](data/open-task/)

## Current findings and limits

- The initial distributed order-recovery study crossed observation/enforcement with generic/domain-specific final review. The two enforced original plans were blocked before dispatch; an external dependency-edge repair allowed them to resume. This is not an autonomous replanning experiment. The absence of that loop in this run must not be interpreted as an architectural inability to replan.
- In paired closed-task repair probes, all 24 cells passed primary isolated evaluations and each probe passed 132/132 regression checks. Narrow versus wide coordinator reasoning premiums were 12.0% (light protocol) and 50.1% (strengthened protocol); 15 additional owner calls are excluded from the latter contrast. The treatments bundle information visibility, ownership, execution topology and other protocol differences.
- The open-ended experiments did not establish a consistent extension of the closed-task compute pattern. FL-OST-01 comprises 12 trajectories with four shocks; the final evaluator lacked the shock manifest, so the recorded scores are not valid comparative estimates of post-shock quality. Correct local decision-bound updates coexisted with resource inconsistencies.
- The evidence supports protocol-specific directional responses and motivates a coupling hypothesis, not a fitted function, universal law, or established three-factor causal interaction. Explicitly name factors rather than relying on inconsistent M/H/A labels in historical files.

## Reproducibility and provenance

The `reports/` and `data/` entries are access copies recovered from the author's archived files; JSON is normalized, not byte-identical to the original. The original formatted reports, evidence bundles, execution traces, recomputation scripts, and checksums are retained in the release package. They are not all present in Git at this stage. Historical raw logs must not be reconstructed from summaries. No new experiment was performed for this organization.

The full internal archive contains earlier materials outside the proposed public release; those require separate scope and redistribution review. No new license or authorship declaration is inferred. All work here predates the December 2026 Agent Attribution Hackathon.

## Scheduler implementation

The original clean-room Feasibility Scheduler kernel and adapters remain in `src/`, with tests in `tests/`. For adapter-only experiments, do not modify the kernel core; keep adapter changes at the adapter/entry layer. See [original README](docs/SCHEDULER_README.md) and [exploration validation](docs/EXPLORATION_VALIDATION.md).

## Research status

Exploratory, not peer-reviewed. Preserve the negative results and evaluation defects. Distinguish pre-existing research from any new hackathon work.
