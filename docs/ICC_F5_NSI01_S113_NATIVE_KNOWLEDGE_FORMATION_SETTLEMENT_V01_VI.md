# ICC — S113 native knowledge formation and functional utilization
Date 2026-12-18 ICT. Parent 934ed59f41c6e8676f2a2d403dca8defc40d46b0. Scope: S113/N113 archived endpoint readout (user supplied S113_KNOWLEDGE_READOUT.json SHA256 e05693ef8187fd10d5faf0e76cd2b5e01e1fa4da7483d6e734ca271ad8073fa0). Local readout reports 8 panels / 4 checkpoints verified, paired initial checkpoint and COMMON prediction equality, original frozen B306 suffix. Author inspected the readout script, recomputed consistency of partition totals, correct/wrong subsets, all 12 paired contingency tables, selectivity ratios and bridge argmaxes from the provided JSON. Raw local binary matrices and checkpoint bytes not independently transferred here. Earlier sealed scientific outcome c308c548d27eb508963afc66bdd423ce995c9e08fd0d3eaedb53a214000f2a95. Zero new model calls, optimizer updates or experimental data. V01/V02 remain consumed.

## 1. Bridge distinction acquired, not isolated bridge labels
Both S bridge labels (0) already correct at initialization, while all four same-context TRAIN anchors (label 1) wrong. At update608 both bridges and all four anchors correct. Thus the observed joint output distinction is acquired; cannot claim both bridge labels were newly learned. Bridge margins 1.782455/1.892932 -> 4.561783/4.591753; four anchor margins negative -> positive (4.863845 to 5.353374). At final both bridges have same role argmax A/A; neither has both canonical roles, correct canonical operator, or all four canonical values. Both route signs relative to true selected bit difference are wrong (initially both correct); u,v=(.412011,.424921),(.403742,.423152). No proof the network memorized the two rows, no causal attribution of an individual learning event to an individual parameter; finite joint behavior and canonical diagnostics only.

## 2. Output competence and canonical semantics diverge
| Scope | Metric | S0 | S608 | N608 |
|---|---|---:|---:|---:|
| TRAIN 386 | correct |162|386|385|
| TRAIN | all fields exact |1|2|0|
| TRAIN | both roles exact |60|34|9|
| PRIMARY 384 | output correct |160|241|231|
| PRIMARY | all four values exact |28|26|33|
| PRIMARY | operator exact |128|145|150|
| PRIMARY | left role exact |59|122|76|
| PRIMARY | right role exact |114|44|56|
| PRIMARY | both roles exact |4|1|3|
| PRIMARY | all fields exact |1|0|0|
| PRIMARY | same-slot role argmax |141|162|181|
| PRIMARY unequal-bit 192 | ordered sign agrees with raw selected bit difference |96|96|96|
S608 all 241 correct primary rows fail the joint canonical role diagnostic; the only both-role-correct primary row has wrong output. COMMON output498/764, both roles7/764, full canonical fields0/764; 494 of498 correct outputs fail both-role diagnostic. Canonical decoding is a fixed coordinate test, not a necessary condition of native correctness. Noncanonical joint code, latent recoverability and causal acquisition/use remain unresolved. No hidden recurrent h trace in this readout.

## 3. Amplification without selective functional access
PRIMARY mean abs(u-v) .013561 -> .191907 (~14.15x). N608 .125346. Mean route L1 on selected vs irrelevant bit flips: S0 .023403/.023451 (ratio .997982); S608 .436233/.413578 (1.054778); N608 .339318/.346987 (.977898). Stronger contrast does not establish selective access. S608 changes prediction on 132/384 irrelevant-bit and 47/192 serialization pairs with invariant oracle; N608 122/384 and47/192. Both-correct changed primary witnesses S/N: selected42/192 vs35/192; operator76/192 vs61/192; swap13/64 vs7/64. COMMON one-role replacement both-correct changed witnesses S/N left15/94 vs18/94, right14/94 vs19/94. Pair counts deterministic related comparisons, not independent trials; no claim route amplitude or sign is necessary for every possible native code.

## 4. Paired changes and alternative behaviors
S608 vs S0 PRIMARY:99 both correct,142 newly correct,61 newly wrong,82 both wrong; net +81. S608 vs N608 PRIMARY:179 both correct,62 S-only correct,52 N-only correct,91 both wrong; net +10. COMMON 107 S-only vs103 N-only; BRIDGE 21 vs31. S608 agrees with abstract left/right blind predictors on257/384 and267/384 primary rows; on each shortcut's96 wrong rows agrees56 and61, hence disagrees40 and35. N608 corresponding agreement255/249, wrong agreement60/57. Neither S nor N is identical to either global blind behavior on PRIMARY; partial agreement not proof of internal mechanism. S is not a systematic monotone refinement of N or its own initial output. Joint canonical roles and routing contrast insufficient as sole progress metrics.

## 5. Scientific decision and architectural consequence
Preserve K44–K46 mathematical separation and K47–K48 actual failed exact competence/mixed gains. K49–K52 new bounded endpoint observations. The failure is localized at the native interface/functional organization boundary, not uniquely to formation or utilization; B306 independently supports the typed computation on the prior shared domain. Need not repeat output-only training with larger recurrent encoder simply because more parameters are available. Architectural contribution is a design hypothesis: separate persistent learned mappings, query-independent record state, shared identity addressing and ordered access to the retained B306 computational interface, with F3/F4 conditional composition and history capabilities explicitly inherited. See [ICC-KF capability-aligned architecture](ICC_KF_CAPABILITY_ALIGNED_ARCHITECTURE_V01_VI.md). No new training, architecture execution, or scaling. All previous lineage retained.
