# ICC F3 — CP01 Author scientific design review V01

2026-12-09. Requested operation ICC_F3_CP01_DISTINCT_SCIENTIFIC_DESIGN_REVIEW.
Disposition: ACCEPTABLE_WITH_REQUIRED_CLARIFICATIONS (Author-level static review); distinct reviewer acceptance PENDING. The current author designed V01; Charter forbids calling the same actor independent. No separate reviewer invocation performed. No model execution, raw checkpoint access, new data draw, tuning, infrastructure qualification, or lineage mutation. Budget and execution not approved by this receipt.

## Exact review target
- Main parent d55de3512342eac6c955385cfe12f31089119976; immutable V01 design commit f3f33f4158e11a396213fca20828e05310a6d999, blob aa03017a881c4a709380a98edd6f138671bf72b0.
- LC01 model blob 2fdc6e5f7f7dda708d6ee16103f012c18080d01f; lineage blob 63f66c72e4117a5d5302a1d4778db1d6b459d834.
- All six checkpoint parameter and seal digest pairs match the published F2 acquisition closure receipt 98d5ded83fd97a6b3017b85558766ee2cf73667ba28888f4d9730b1d6d58b283. This checks documentary identity, not fresh raw byte integrity.
- Charter A01–A09, §07, AGENTS.md, original LC01 verifier and V01 CP01 contract read directly.

## Review matrix
| ID | Verdict | Evidence |
|---|---|---|
| R01 | PASS | F0–F2 scopes, both arms and comparative negative inherited |
| R02 | PASS | All six documentary checkpoint identity bindings match |
| R03 | PASS | H induction conditional on exact Boolean inference; S new interface, discriminating |
| R04 | PASS | Native runner receives only legal context and actual prior state; independent oracle |
| R05 | PASS_SCOPED | Protected payload copied by contract, not learned isolation |
| R06 | CLARIFICATION_REQUIRED | Soft sigmoid can produce exact 0/1 in finite precision; distinguish actual interior-valued continuation from discrete-equivalent traces |
| R07 | PASS_SCOPED | Real-arithmetic Lipschitz bound correct for signed logit/state, not by itself routing or FP64 proof |
| R08 | CLARIFICATION_REQUIRED | Fix parity/provenance, numerical ties, structural invalidity and outcome precedence explicitly |
| R09 | PASS_DESIGN | 512+2048+8192=10752 prefixes/panel; 12 panels=129024 forwards, 36 batches; 98304 depth-3 trajectories; 96 bytes/row=12386304 bytes; budget feasibility untested |
| R10 | PASS | No learned planner, arbitrary depth, physical advantage, or whole-F3 claim |

## Required prospective clarifications (proposed, not yet adopted)
C01 — Nonvacuous continuous exposure. For each arm/seed/depth t>=2 report count of inputs with 0<s_r<1, interior-valued prefix count intersecting the predeclared oracle stale witness, and exactness in those strata. Report maximum/minimum actual accumulator error and any sigmoid saturation to 0/1. The stale witness establishes sensitivity of the target to prior state, not exclusive causal mediation by a learned router. If a model has no interior-valued input on any dependency witness at a depth, its claim of genuinely continuous dependent continuation at that depth is UNRESOLVED_COVERAGE, even when all finite executed rows are exact. Preserve exact observed behavioral counts separately. Do not add artificial perturbations, change sigmoid, or tune thresholds. These are prospective scope/coverage definitions, not new performance thresholds selected from observed data.

C02 — H uses the original Boolean lc01.model.forward; S uses the declared arithmetic extension. Both same weights, expression order, dtype, schedule and legal onehots. Compare each depth-1 row to corresponding F2 sealed row with key (q,i+1,j+1,*bits); depth-1 coverage is a 512-row subset of F2's 768 legal rows, not full domain replay. No additional native forward. Independent verifier recomputes expected routes using sealed R and actual pre-state (not oracle state), using F2 provenance rule abs_tol=2e-15 and same strict sign agreement relative to .5; independently score intended route sign versus oracle bits. A mismatch of provenance or ambiguous numerical sign between implementations is validity discrepancy, not a wrong learned answer. Where needed, report raw values and numerical tolerance; no new tolerance chosen after data. Score logits directly z_y>z_other, not only sigmoid or subtraction sign. Exact sigmoid .5 and logit ties remain incorrect. Enforce bit-for-bit copy of protected coordinates and exact parent-to-child state identity; failure of a required deterministic copy/transition implementation is INVALID, not learned isolation failure. For S use specified stable sigmoid expression; FP64 implementation and replay rule bound before execution. H tie retains write 0 and is failure of the expected control, no silent repair. Common H/F2 discrepancy blocks dependent S inference; preserve isolated valid evidence only if isolation shown.

C03 — Analytic scope. With fixed c,r and |s_r-b_r|<=epsilon, the logit bound in V01 correctly bounds g and next soft-state error in real arithmetic. It does not prove intended route signs. For role k, |u_k(s)-u_k(b)|<=p[k,r]*epsilon. If minimum binary routing margin rho_k,c,r exceeds that term, strict sign survives (real arithmetic). Require verified rounding allowances for an actual FP64 theorem; otherwise report numerical diagnostic only. No analytic bound required to pass empirical CP01, no optional native forwards, no skipping predeclared evaluation based on numerical diagnostic. A finite exact result establishes the given interfaces and schedule, not learned composition policy or causal mediation. Structural copy ensures retention only by construction.

## Disposition and next action

No fundamental scientific blocker. Clarifications C01–C03 address genuine interpretation/validity gaps, do not change weights, schedule, arms, depth, data enumeration, model-forward count or proposed budget. Owner may accept a distinct reviewer's confirmation and these exact prospective clarifications with the assay budget in a single decision. No recursive infrastructure gate. Recommended next action: distinct reviewer evaluates pinned V01 plus this Author review; confirm/correct clarifications and verdict, then Owner approves one CP01 bounded frozen evaluation. If a genuinely distinct reviewer is unavailable, do not fabricate acceptance; Owner may expressly change governance prospectively, but this receipt alone does not. F3 OPEN DESIGN_ONLY; zero new parameters, training, forward calls, and draws; lineage unchanged.
