# Text extraction of the original report

This is a text-only access copy, not the original formatted document. Tables and page layout may be degraded. Refer to the original publication archive for authoritative formatting and checksums.


MHA RESEARCH / EXPLORATORY TECHNICAL REPORT



Architecture-Induced Compute Demand
Hidden coupling between model, harness, and acceptance in constrained agentic
software repair
Exploratory technical report | 28 November 2026

Abstract
Agent evaluation typically reports task success, but identical outcomes need not imply identical computation.
We investigate whether execution constraints and acceptance feedback jointly influence the realized
reasoning demand of a fixed model. Two paired 2 × 2 repair probes reused three frozen implementations of a
distributed order-recovery task. All 24 repair cells passed their primary isolated evaluations. Nevertheless,
narrow execution conditions were associated with 12.0% more coordinator reasoning tokens in the light probe
and 50.1% more in the strengthened probe. In the latter, all six narrow–wide pairs had higher coordinator
reasoning use under narrow execution; specific feedback reduced the aggregate narrow–wide reasoning
premium from 4,966 to 2,074 tokens (58.2%). Fifteen additional owner calls were excluded from that
coordinator contrast. These results motivate a computational compensation hypothesis: an agent may absorb
structural constraints through additional reasoning and coordination, preserving measured quality at a cost.
The evidence is exploratory; necessity, generality, and causal mediation remain untested.

1. Research question
Model (M) generates decisions and solutions; Harness (H) controls admissible actions, information visibility,
and coordination routes; Acceptance (A) specifies or communicates evaluation requirements. We initially
expected H × A interactions to appear in final correctness. Repeated ceiling-level results prompted a shift from
outcome-only evaluation to realized computation. The engineering question is whether task design and
harness/feedback configuration can reduce avoidable compute without relaxing safety requirements or
reducing delivery quality.

Claim boundary
The probes hold the requested model fixed (gpt-6.2-sol, reported high reasoning). They compare H and A
treatments, not multiple model families. The data support a descriptive architecture–compute relationship and
a candidate H × A cost interaction, not an established three-way statistical interaction or a mechanistic account
of the model’s internal allocation.




                                                                                               28 NOV 2026 • 1

MHA RESEARCH / EXPLORATORY TECHNICAL REPORT

2. Experimental design and provenance
The initial FBS order-recovery experiment compared observe-only and enforced plan predicates with generic
and domain-specific final review. All four plans omitted an intent-to-reconcile edge; enforcement blocked the
original G3/G4 dispatch. An external one-edge repair permitted their continuation. That review occurred after
code freeze and could not guide generation. The edge affected both scheduling and directly injected
dependency code; its semantic necessity was not established. This motivated the subsequent repair probes,
not a claim of autonomous replanning.
Both probes use frozen G1, G2 and externally repaired G4 implementations. The task introduces an atomic
shipping-cancellation fence to resolve an ambiguous dispatch: after confirmed cancellation, refund payment
and release inventory; if shipment wins, retain payment and commit stock. Same-key recovery and
preservation of existing behavior remain required.

 Factor                  Light probe                                            Strengthened probe

                                                                                Coordinator sees own implementation and
                         Single repair call; patch routes labelled
 H: narrow                                                                      peer signatures; separate owner requests/calls
                         owner_handoff. No separate owner reasoning.
                                                                                and patch merge.

                                                                                Single repair call, full-repository access and
 H: wide                 Single repair call, direct patch routes.
                                                                                direct changes.

                                                                                Generic failure symptoms and target; specific
 A: generic /            Generated review text, 3 vs. 5 categories;
                                                                                adds localization, causal chain and boundary
 specific                actionable content overlaps.
                                                                                conditions.

                         14,000 completion tokens for repair; 5,000 per         10,000 completion tokens for repair; 8,000 per
 Call budget
                         shared reviewer.                                       owner.

                                                                                Same paired layout; 3 cancellation scenarios
                         3 starters × 4 cells; one revision each; 11
 Evaluation                                                                     and 11 regression checks per cell; additional G4
                         regression checks per cell.
                                                                                parallel check.
Table 1. Treatments as described in the source logs and accompanying report. The strengthened H intervention bundles visibility,
ownership and execution topology; its A intervention changes feedback information, not the independent scoring target.

Primary evidence: results(1).json (light), results(2).json (strengthened), and FBS-HA-stress.canvas.tsx
(strengthened design and interpretation). The earlier FBS evidence archive is retained separately. We
recomputed totals from per-call records without rerunning models or graders.




                                                                                                                 28 NOV 2026 • 2

MHA RESEARCH / EXPLORATORY TECHNICAL REPORT

3. Outcomes and realized reasoning
The primary isolated evaluations report 12/12 full passes per probe, with 132/132 regression checks per
probe. All 36 strengthened-probe critical cancellation checks passed. This is an outcome ceiling for the tested
scenarios, not proof of equivalent real-world safety or quality.

                                         Light repair            Strong repair            Strong all-call
   Condition                                                                                                        Strong calls
                                         reasoning               reasoning                reasoning

   Narrow / generic                      9,398                   12,506                   16,597                    11

   Narrow / specific                     8,060                   8,585                    12,102                    10

   Wide / generic                        7,682                   7,540                    7,540                     3

   Wide / specific                       7,902                   6,511                    6,511                     3
Table 2. Reasoning output tokens summed over three starters. Coordinator-only totals exclude the six shared light reviewers and the 15
strengthened owner calls.




Figure 1. Observed reasoning premium (narrow / wide − 1) × 100%, by feedback condition. The probes differ in several design
dimensions; the figure is descriptive, not a causal dose-response curve.

 Starter                   Light generic              Light specific            Strong generic               Strong specific

 G1                        -45                        -119                      +1,821                       +556

 G2                        +1,774                     +888                      +1,698                       +140

 G4                        -13                        -611                      +1,447                       +1,378

 Total                     +1,716                     +158                      +4,966                       +2,074
Table 3. Narrow minus wide repair reasoning tokens. Two of six light pairs and six of six strengthened pairs have a positive premium.

The descriptive cost difference-in-differences, defined as (narrow generic − wide generic) − (narrow specific −
wide specific), is 1,558 tokens in the light probe and 2,892 tokens in the strengthened probe. The strengthened
premium is 58.2% smaller under specific feedback. These are aggregate contrasts over three reused starters,
not significance estimates.




                                                                                                                  28 NOV 2026 • 3

MHA RESEARCH / EXPLORATORY TECHNICAL REPORT

4. What the architecture changes
4.1 Programmatic constraints and legal alternatives
H changes what can be executed directly and what information is available. In the light probe, ownership
routing changed how a proposed patch was applied, but a single model call still produced the repair. In the
strengthened probe, a coordinator had to specify interfaces and delegate work to independent module
owners. The logs record 15 owner calls across six narrow cells. This creates a mechanism by which restricted
local autonomy can coexist with system-level task reachability. It also introduces coordination overhead by
construction; that overhead must not be conflated with autonomous reasoning compensation.

4.2 Acceptance feedback and search scope
Specific feedback reduces uncertainty about fault location, causal relationships and boundary behavior. The
strengthened probe reports 214 changed lines with generic feedback versus 129 with specific feedback (39.7%
fewer). Four of six paired comparisons decrease, one ties and one increases. In G2 narrow-generic, the
coordinator asks persistence to expose an IN_DOUBT representation; narrow-specific retains the existing
UNKNOWN representation. The persistence owner reports that the existing journal already meets the required
contract and returns no changed file. This illustrates a possible route to avoiding unnecessary structural edits,
but fewer lines are not inherently better code.

 Probe                              Generic patch lines              Specific patch lines            Primary full pass

 Light                              116                              123                             12/12

 Strengthened                       214                              129                             12/12
Table 4. Patch additions and deletions summed over three starters and both H levels. Light-probe feedback is largely semantically
overlapping.

4.3 System cost and parallel robustness
The light probe records 18 calls (including six reviewers), 393,118 input tokens, 49,573 output tokens and
1,032.7 s wall time. The strengthened probe records 27 calls, 544,610 input tokens, 61,986 output tokens and
1,214.8 s wall time. Its narrow cells use 21 calls versus six in wide cells. Thus extra coordinator reasoning is only
part of system cost. Provider-reported reasoning tokens are included within output tokens; cache usage and
latency must be evaluated separately.
G4 wide-generic failed ship_denied in the separate parallel regression evaluation (10/11), while the other
three G4 cells passed 11/11. All four passed isolated reevaluation and the three critical cancellation checks.
The accompanying report attributes the failure to exceeding the convergence window; the supplied logs do not
establish its root cause. No stable compensatory safety interaction can be inferred from this single failure.




                                                                                                                 28 NOV 2026 • 4

MHA RESEARCH / EXPLORATORY TECHNICAL REPORT

5. Engineering contribution and hypothesis
The proposed contribution is an architecture-aware view of compute demand. A fixed model and a fixed task
do not fix the amount of inference performed. The structure of legal actions and the precision of feedback can
change the problem that the model must solve, including coordination, search and interface reasoning.
Working hypothesis: C = g(M, T, H, A, B), and Q = f(M, T, H, A, C), where T is the task, B is the available budget,
C is realized computation and Q is measured quality. H and A may induce changes in C that preserve Q. This is a
conceptual model, not a fitted equation.

Practical consequences if validated
Task design: optimize decomposition, interface contracts, information routing and acceptance feedback before
increasing model effort. Enterprise harness design: minimize total compute subject to unchanged task
requirements and hard safety invariants. Resource allocation: estimate compute demand using architecture
and feedback characteristics, rather than task difficulty alone. Programmatic control should retain its non-
negotiable boundary; optimize the permitted routes and feedback, not the safety requirement itself.

6. Limitations and decisive next experiment
Three frozen implementations of one task are not independent task samples; each cell is a single stochastic
revision. Model identity and reasoning-token counts are provider reported. Stronger H includes extra
responsibilities, visibility restrictions and owner calls; the probes also differ in prompts, feedback and
completion caps. The supplied strengthened logs do not include full prompts, source patches or enforceable-
policy tests, so the precise implementation and causal source of the compute premium cannot be
independently audited here. The cost premium may reflect longer coordination contracts rather than
computation necessary to preserve quality. Natural-language versus programmatic constraint enforcement
and pre-planning acceptance standards have not been separately manipulated.
Next: freeze one task, starter, scoring protocol, feedback facts and H implementation. Cross narrow/wide
execution and generic/specific feedback with matched, progressively smaller compute budgets; equalize or
explicitly account for owner-call and feedback-generation costs. Repeat seeds, add held-out tasks and
independent safety tests, and measure quality, constraint violations, reasoning, total billed tokens, latency and
patch scope. Include feasible and provably infeasible controls. The compensation hypothesis predicts that a
budget reduction will expose a quality penalty under a constrained configuration that extra compute had
masked; more informative feedback should attenuate it. If quality remains unchanged after eliminating the
premium, the excess may be avoidable overhead instead. Vary models only after identifying the within-model
mechanism.

7. Reproducibility and scope
The companion evidence archive contains unchanged source files, 24 paired cell records, 45 model-call
records, condition totals, per-starter contrasts, scenario details, review text and the analysis script. The report
is a data-grounded exploratory technical note, not a literature novelty claim or a submission-ready causal
study.




                                                                                                 28 NOV 2026 • 5
