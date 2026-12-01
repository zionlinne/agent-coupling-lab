# Text extraction of the original report

This is a text-only access copy, not the original formatted document. Tables and page layout may be degraded. Refer to the original publication archive for authoritative formatting and checksums.


 RESEARCH NOTE / EXPLORATORY EVIDENCE / V0.1


 On the Failure Boundaries of Programmable
 Control in Agentic AI
 From closed-task repair to open-ended decision-making

 Zion Lin · Independent researcher
 29 November 2026


 Abstract
 The motivation for this research arose from unexpected behavior during work on programmatically
 controlled agents for the Physical Engineering’s Last Exam (PLE). Rather than treating all
 performance differences as deficiencies of context engineering or acceptance design, we asked whether
 the model, harness, and acceptance mechanism interact in ways that change realized computation and
 failure modes. We investigated this question using a distributed order-recovery task, paired
 software-repair probes, evidence-boundary and dirty-input tests, and a sequence of open-ended library
 service planning experiments. In two repair probes, all 24 cells passed their primary isolated
 evaluations, yet the restricted execution configurations incurred different coordinator reasoning costs
 and coordination demands. The stronger restriction protocol exhibited a descriptive 50.1%
 narrow-versus-wide reasoning premium. This pattern did not consistently extend to the open-ended
 full-load experiment. There, all twelve trajectories correctly updated the revised decision bounds, while
 resource inconsistencies persisted and the evaluator lacked the updated task facts. These observations
 motivate an architecture-aware account of control reliability: execution constraints, evidence access,
 acceptance validity, and inference demand must be distinguished. The evidence does not establish a
 universal coupling law, a stable optimal configuration, or a failure threshold. This note records the
 experimental trajectory, including negative results, and proposes a falsifiable continuation of the
 research.
 Keywords: LLM agents; programmable control; harness engineering; acceptance criteria; evidence sufficiency; runtime
 assurance; architecture-induced compute demand.


 1. Motivation and scope
 The practical question is not merely whether external code can constrain an agent. It is whether a
 system can continue to produce valid decisions and actions as its available information, execution
 permissions, evaluation feedback, and task state change. PLE motivated this question; the quantitative
 claims below are grounded in the companion archive rather than in an incomplete reconstruction of the
 earlier PLE runs.
 The work is exploratory. The experiments use synthetic tasks, not actual commercial transactions or
 public-service deployments. This note makes no claim of priority over related research or of a complete
 literature survey.




PCFB | Research note v0.1 | 29 Nov 2026                                                                                1

 2. A coupling hypothesis, not a coupling law
 The initial working vocabulary was Model (M), Harness (H), and Acceptance (A) [1]. The model
 produces plans, code, and decisions. The harness controls dispatch, state, permissions, and information
 routing. Acceptance checks outputs and can either determine final release or provide feedback for
 revision. Later discussions used H for host acceptance and A for algorithmic constraints. To prevent
 incompatible treatment labels from being conflated, this note uses the original
 Model–Harness–Acceptance terminology and explicit factor names throughout.
 The hypothesis is that a fixed model solving a fixed task can exhibit different behavior when the
 structure of legal execution and the information available for repair change. Realized inference is not
 necessarily determined by model identity and task difficulty alone. Let C denote observed compute, Q
 measured quality, T the task, and B the available budget. A candidate conceptual relation is:
 C = g(M, T, H, A, B)        and    Q = f(M, T, H, A, C, B).
 These expressions are not fitted equations. Interaction would mean that the effect of one intervention
 changes with another intervention; neither the presence of two modules nor a difference between two
 configurations establishes such an effect. In particular, a fixed-model two-factor experiment cannot
 identify a three-factor model-by-harness-by-acceptance interaction.

 3. The initial order-recovery experiment
 The distributed order-recovery experiment compared observation-only versus enforced plan predicates,
 and generic versus domain-specific final review. All four original plans omitted the predeclared
 intent-to-reconcile dependency. The enforced conditions blocked dispatch, whereas observation
 conditions recorded the violation and continued. An external one-edge repair allowed the two blocked
 conditions to resume; it was not autonomous replanning [1].

   Condition                              Original dispatch        Final frozen output / review

   Observe + generic                      Allowed                  Rejected; 97.22/100

   Observe + specific                     Allowed                  Rejected; 97.78/100

   Enforce + generic                      Blocked                  After external repair: rejected; 97.22/100

   Enforce + specific                     Blocked                  After external repair: rejected; 97.78/100

 Table 1. Initial experiment. Scores are the independent scenario averages, not a release decision. The repaired
 trajectories are not original enforced-condition outputs. Source: [1].

 The strongest mechanistic observation was the double role of a dependency edge: it controls dispatch
 eligibility and determines which direct upstream files enter the downstream worker prompt. But the
 source review also found that the required edge was not established as semantically necessary: shared
 persistence could carry the relevant cancellation state. In all four frozen outputs, a
 cancellation-recovery scenario failed. Final acceptance was performed after freeze and did not guide
 generation. Thus the experiment establishes a concrete architectural coupling between scheduling and
 information visibility, not a complete feedback loop or a general benefit of stronger gates.




PCFB | Research note v0.1 | 29 Nov 2026                                                                            2

 4. Closed-task probes: equal outcomes, different computation
 Two subsequent paired repair probes reused three frozen implementations and crossed narrow versus
 wide execution with generic versus specific feedback [2]. The task required an atomic
 shipping-cancellation fence, durable recovery and correct refund or inventory effects. The lighter
 protocol changed patch routing without separate owner reasoning. The strengthened protocol restricted
 coordinator visibility and delegated edits to module owners. Specific feedback also differed in the
 amount of actionable localization supplied. These are bundled architectural treatments, not isolated
 increments of constraint strength.

   Configuration                          Light coordinator       Strong coordinator         Strong all-call
                                          reasoning               reasoning                  reasoning

   Narrow / generic                       9,398                   12,506                     16,597

   Narrow / specific                      8,060                   8,585                      12,102

   Wide / generic                         7,682                   7,540                      7,540

   Wide / specific                        7,902                   6,511                      6,511

 Table 2. Reasoning tokens aggregated across three reused starters. Source: compute-demand report [2]. Shared
 reviewers and delegated owner calls are excluded from the coordinator-only comparison.

 Both probes reported 12/12 primary full passes and 132/132 regression checks. In the light protocol,
 narrow execution had a 12.0% aggregate coordinator reasoning premium; in the strengthened protocol
 the premium was 50.1%. All six strengthened narrow–wide comparisons were positive. Within that
 protocol, the narrow-minus-wide premium fell from 4,966 tokens under generic feedback to 2,074
 under specific feedback (58.2% smaller). However, fifteen owner calls were additional to the
 coordinator contrast. The strong protocol also changed responsibilities, prompts, and token caps. These
 differences cannot be attributed uniquely to necessary internal computation.
 A further descriptive pattern was patch scope: the strengthened generic conditions changed 214 lines in
 total, versus 129 under specific feedback. Fewer edits are not inherently better; they can indicate more
 localized search or merely a different implementation style. The source records 27 calls in the
 strengthened probe and 18 in the light probe, including their respective extra calls. The quality ceiling
 conceals differences in the paths used to attain it.
 Evidence-boundary and dirty-input probes
 Later closed-task probes extended the task with evidence and receipt boundaries. The third repair probe
 retained 12/12 primary full passes, whereas the receipt-breakpoint result reported 8/12 full passes and
 only ten delivered outputs [3]. The offline dirty-input integration run reported 47/48 scenario-behavior
 checks, with one KeyError. Its transport was mocked at the API boundary, and several scenarios had
 distinct limitations; it was not a new model-call experiment or a matched closed/open comparison [4].
 Interpretation. A computational compensation hypothesis is plausible: an agent may preserve
 measured success by spending additional reasoning or coordination under restricted routes. The data
 also admit a simpler explanation: avoidable overhead or extra work induced by the protocol.
 Distinguishing these requires an explicit budget intervention, not more outcome-only comparisons.




PCFB | Research note v0.1 | 29 Nov 2026                                                                         3

 5. Open-ended tasks: the pattern does not generalize cleanly
 The next experiments moved from code with relatively determinate testable outcomes to a synthetic
 public library service planning problem. Its requirements include resource constraints, preservation of
 existing commitments, accessibility, measurement validity, and decision rules under incomplete
 evidence. The four conditions manipulate narrow versus wide information access and generic versus
 specific feedback. They do not independently manipulate programmatic enforcement; final hard checks
 in the full-load run are observational.

   Protocol / source                      Narrow generic       Narrow specific      Wide generic          Wide specific

   Initial [5a]                           14.67                18.67                15.83                 18.33

   Stress [5b]                            16.33                17.50                18.33                 17.00

   Shock [5c]                             15.67                16.17                17.67                 17.83

   Adaptive [5d]                          17.33                17.67                16.67                 18.33

   Full load [6]                          11.50                12.33                12.33                 12.33

 Table 3. Mean scores out of 20 as recorded in the archive. Protocols differ; the full-load row has a known judge-input
 defect and must not be interpreted as a valid cross-protocol quality decline.

 The feedback contrasts change across rounds. In some settings, specific feedback improves the mean;
 in others it does not. These observations provide no stable ranking or demonstrated “sweet spot” for
 open-ended tasks. Nor do they establish a categorical distinction between regulated closed industries
 and regulated open industries. Such recommendations remain engineering hypotheses.
 Full-load experiment (FL-OST-01)
 On 29 November 2026, a fixed GPT-6.2-sol high-reasoning configuration completed 12 trajectories
 (three drafts crossed with four conditions), each with four sequential shocks. The run recorded 48
 successful pressure updates and six successful model judging calls, plus eight network errors. Reported
 usage was 534,367 input, 251,081 output, 80,204 reasoning and 18,944 cached tokens. These provider
 categories may overlap; actual cost was not returned [6].

   Stage                                   R1                   R2                   R3                   R4

   Reasoning tokens                        21,328               14,697               18,680               17,631

   Mean proposal chars                     4,140                5,052                5,031                5,445

 Table 4. Pressure-update totals (reasoning) and mean proposal lengths. R0 mean length: 3,428 characters. Source: [6].

 Proposal length increased by about 59% from R0 to R4, but reasoning tokens did not rise
 monotonically. Wide/generic reasoning was lower than narrow/generic (15,210 versus 18,443 tokens);
 specific conditions were similar (19,078 versus 19,605). This does not support the simple expectation
 that wider access consistently absorbs pressure through more internal compute. It also does not show
 that restricted routes transfer computation externally: this run did not introduce extra owner roles as a
 consequence of the restriction.




PCFB | Research note v0.1 | 29 Nov 2026                                                                                   4

 6. When the evaluation basis fails
 A more consequential observation emerged from the full-load run. The judging prompt included the
 original public task and case cards, but not the frozen four-stage shock manifest. Some judges therefore
 treated the revised week-10 deadline, budget and labor limits as unsupported. All twelve final outputs
 failed the historical lower-bound check, even though all twelve passed the updated decision-bound
 checks. The original hard checks were retained as diagnostics rather than enforcing gates [6].
 For the revised synthetic audit, the invitation arm contained 28 confirmed successes and 17 unknown
 outcomes among 60 participants; the usual-service arm contained 24 successes and 12 unknown
 outcomes among 60. The conservative effect interval was therefore [28/60 − 36/60, 45/60 − 24/60], or
 approximately −13.33 to +35 percentage points. All final trajectories reported the revised interval and
 rejected city-wide expansion. Yet the current-stage resource diagnostics showed eight normal plans
 above the new budget limit, ten above the new labor limit, and five fallback plans above the new labor
 limit. Some excesses reflect already committed resources rather than arithmetic errors; one trajectory
 additionally failed the historical budget and hours matching checks.
 This separates local decision adaptation from global feasibility. A system may correctly update a
 decision boundary without maintaining every resource invariant. It also separates the mechanical
 operation of a checker from the validity of its input state. A checker can faithfully apply an outdated
 predicate and reject a defensible response. Here that is an observed evaluation-design defect, not proof
 that evaluators necessarily fail before enforcement in open-ended tasks.

 7. Three candidate boundaries of programmable control
   Boundary                          Question to test

   Execution                         Can a valid, applicable restriction actually govern the requested action?

   Evaluation                        Does the checker apply the correct criterion to the current task state and relevant
                                     evidence?

   Epistemic                         Is enough reliable evidence available to determine whether an action or outcome is
                                     admissible?


 This classification is an analytical proposal. It does not imply that these boundaries are mutually
 exclusive, that they fail in a fixed order, or that openness alone makes a task undecidable. A state
 transition can invalidate a numerical assumption without changing the governing safety principle.
 Versioned facts and immutable invariants must therefore be managed separately.
 The post-run dirty-input prompt [7] mixes conflicting, duplicate, stale and missing records with
 unauthorized operational suggestions. It illustrates the distinction between correcting information and
 acquiring missing evidence: the selected contract branch is absent, so a fully determinate execution
 plan cannot be justified from the material alone. The prompt is a nonblind exploratory artifact, not an
 independently measured success rate or proof of a task-class difference. A three-valued feasible /
 infeasible / unknown judgment is a candidate response to such evidence gaps, not a substitute for
 obtaining the missing facts.




PCFB | Research note v0.1 | 29 Nov 2026                                                                                    5

 8. What remains to be tested
 The next experiment should first repair evaluation validity without changing any model output.
 Re-score the twelve existing final plans with the same rubric, but provide the frozen shock facts to the
 evaluator; preserve the original scores as a separate condition. Compare the resulting errors against
 independently specified current-state checks. This is a targeted diagnostic of evaluation mismatch, not
 another expensive generation run.
 The computation hypothesis requires a different experiment: hold task, starter, available facts,
 evaluator and acceptance target fixed; cross information/access restrictions with feedback specificity;
 vary compute budgets under a predeclared schedule. Account for owner calls and feedback-generation
 costs separately. If restricted configurations preserve quality only when the extra compute is available,
 that supports compensation; if removing the premium preserves quality, avoidable overhead becomes a
 stronger explanation. Add explicit observe/enforce interventions to distinguish feedback and
 enforcement, and vary models only with matched task and protocol controls.
 For generalization, cross task openness with evidence sufficiency independently. Use held-out tasks,
 frozen fault definitions, current-state independent grading, and paired stochastic repetitions. Record
 violations, false blocks, unknown handling, local versus global invariant satisfaction, task quality,
 compute, and first failure location. Report uncertainty at the independent-task level rather than
 counting repeated revisions as new tasks.

 9. Conclusion
 The evidence supports a narrow but concrete architecture-level observation: in these experiments,
 execution and information routing were coupled in the harness, and equal primary success could
 coexist with different realized reasoning and coordination demands. The open-ended experiments
 failed to establish a stable extension of that pattern and exposed an evaluation-state mismatch. The
 research therefore returns to the original question of control validity, with a sharper distinction between
 enforcing a rule, judging an outcome, and possessing sufficient evidence to do either. A predictive
 method for selecting control configurations remains an open problem.

 Data availability and source index
 Companion archive: PCFB_deposit_candidate_2026-11-29.zip (v0.1), intended to be deposited alongside this note. It
 preserves reports, original files, available logs/code, manifest and SHA-256 checksums. No new model runs were
 performed to prepare this note. Earlier PLE and supervision experiments are historical motivation; complete independent
 source logs were not recovered. Repository metadata should record actual contributors, rights and deposit date.

 [1] 01_order_recovery: distributed-order-recovery report/evidence; MHA analysis, v1.1, 28 Nov 2026 (previous_analysis,
 Markdown).

 [2] 02_closed_task_probes/compute_demand: MHA_Architecture_Induced_Compute_Demand_Report.docx and
 MHA_Compute_Demand_Evidence.zip.

 [3] 02_closed_task_probes/original: results(1)–(5).json; [4] RUN_NOTES.md and MHA_round3_dirty_probe_results.zip
 in the same directory.

 [5a–d] 03_open_task_probes/original: results(6)–(9).json, respectively; root open_task_summary.csv.

 [6] 04_full_load/original: report(9).md and FL-OST-01-report-logs-code.zip (run/results_full_load.json;
 shock_manifest.json).

 [7] 05_open_dirty_probe/nonblind: FL-OST-01-dirty-probe.md. All paths refer to the companion archive.




PCFB | Research note v0.1 | 29 Nov 2026                                                                                    6
