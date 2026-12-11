# ICC F5 DL01 G2 — Actual scientific receipt V01

Date: 2026-12-12 ICT. Parent CP75, admission CP76. Operation ICC_F5_DL01_G2_ACTUAL_SCIENTIFIC_RESULT_SETTLEMENT. Author scientific result; distinct independent acceptance PENDING. No rerun, no new qualification.

## Exact authority and execution
Owner explicitly admitted one frozen diagnostic at CP75 against admission c02ee26ab5b0c8cc5e2323b0ec56f80c52eed709, implementation 92eff1c08cc9139c54186853178b74f02c8c4870, design a318759cd6caf1ce0b0dd0aed5d8bdd6aa9b043c. Grant consumed before dispatch, checkpoint CP76. Native Core only; operation icc-g2-frozen-scientific-once-v01; proxy rjob_87bfbecde8d98a54ca0bdfddd705b098; node job_b6a36a63941e65a2b5114be7e2f37fe1; argv SHA256 0fc93d2d72fd87171b8878b5f5d26f910c004427d182e963962da3de4e27ed68; terminal 6528 SUCCEEDED exit 0, stdout and stderr EOF, stderr empty.
Source SHA256 0719775403709fac8902f26cd88ff1844a9fd753c243a182ec1dfc547de01afb; manifest SHA256 005aa831a8b535f0267b8c5bb22674e41815129eb17b014dcacc405de5a405c5; design SHA256 5f5995d10479f2a3d1db7363744fd77760c181afd595c64893627d1a944d57de. Pre-dispatch exact source/design/manifest readback 3/3; allocation absent. Machine-1 ICC task tsk_8b4e3f8327f55faded5adb2b, binding generation 1. No Research Adapter.

Raw evidence: diagnostics/ICC_F5_DL01_G2_V01/result.json, 4387982 bytes, SHA256 ba68eec78a46e0184f875491661ab45e8ec885e025d98403bc228af04e2d51c9. All 37 contiguous 120000-byte read ranges (last partial) read through Ordinary Native Core; offset/length and returned whole-file SHA checked, EOF observed. Raw row sequences independently reconstructed from locked appendix: 0..1446, 1447..2890, 2891..3935, all 3936 exact ordered keys, no duplicates/missing rows. Author recomputed semantic target oracle, strict binary ranking, correctness/ties, rescue/loss, unchanged predictions, strict AC witness status and stored-reference parity on each applicable row. Zero discrepancies, 1152/1152 stored-reference parity (SELF192, full MI reference768, LC192), maximum scaled error 0; no ties. 36/36 historical read ledger matches manifest bytes/hashes; 6/6 MI and 6/6 LC before/after checkpoint hash bindings match locked pins. Author readback not a distinct reviewer result or independent full re-evaluation of model, full hybrid feature derivation from historical source rows, or physical runtime monitor. Group matched pair and family counts reported from saved summary; reviewer may reaggregate them from raw rows. Raw evidence remains in Native custody, no large raw file copied to GitHub.

## Resource accounting
192 strata; 3936/3936 exact evaluations, 78 actual batches. I1/I2/I3 each 768/12; I4 384/6; AC/AL each192/6; INV288/6; IRR/SELF/LC each192/6. Zero recurrence, optimizer updates, backward calls, new parameter sets, new TRAIN/TEST, retry or architecture modification. Historical input11140041 bytes (<=32MiB); output4387982 bytes (<=8MiB); elapsed receipt11.579s, stdout11.735s (<=90s including terminal reserve); peak sampled RSS63328256 bytes (<=2GiB), sampled threads4 (<=4), 195 observations, no monitor stop; conhost POSSIBLE_DESCENDANT in 195 samples, role attribution not attested, no hard OS isolation/descendant exclusion. Reused runtime checks per evaluator; no general physical safety certification.

## Primary outcome by model/split
Columns: I1 both-end correct /32, I1 correct /64, rescue, loss, AL+AC both correct /16, strict AC correct/n, INV unchanged /24, IRR unchanged /16, overall.
| Model/split | I1 pairs | I1 correct | Rescue | Loss | Both family | Strict AC | INV | IRR | Group |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| A113 TRAIN |0|28|0|0|1|0/13|24|16|FAIL_SCOPED|
| A113 TEST |0|27|0|0|2|0/13|24|16|FAIL_SCOPED|
| A227 TRAIN |1|29|0|0|1|0/15|24|16|FAIL_SCOPED|
| A227 TEST |1|26|0|0|1|0/11|24|16|FAIL_SCOPED|
| A349 TRAIN |0|30|0|0|0|0/14|24|16|FAIL_SCOPED|
| A349 TEST |0|30|0|0|0|0/13|24|16|FAIL_SCOPED|
| B113 TRAIN |0|29|1|0|0|0/12|24|16|FAIL_SCOPED|
| B113 TEST |0|29|0|0|1|0/11|24|15|UNRESOLVED|
| B227 TRAIN |0|30|1|1|1|0/11|24|16|FAIL_SCOPED|
| B227 TEST |0|31|0|1|0|0/14|24|15|UNRESOLVED|
| B349 TRAIN |0|31|0|0|1|0/14|24|16|FAIL_SCOPED|
| B349 TEST |2|28|0|0|0|0/15|24|16|FAIL_SCOPED|

All 12 primary I1 criteria FAIL_SCOPED (both-end >=31/32 and net gain >=4/64 each group); overall group disposition 10 FAIL_SCOPED, 2 UNRESOLVED due to IRR. Neither arm passes. No pooled-only inference. Descriptively 4/384 both-end pairs; 348/768 directed correct, 764/768 unchanged non-tied recipient predictions, 2 rescues/2 losses, net 0; no group has net gain >=4. 8/192 paired shared donor families both correct; strict AC0/156, all 12 groups had >=4 eligible witnesses; fixed donor-copy exclusion not established. AC23/192 correct, AL170/192 correct; AC192/192 recipient predictions unchanged, no strict rescue. INV288/288 preserve non-tied ranking, oracle accuracy284/288; IRR190/192 preserve, 2 losses, both in B historical TEST. LC192/192 exact with stored parity.

## Progressive stages (descriptive, not primary evidence)
| Arm | Stage | Correct | Rescue | Loss | Unchanged recipient ranking |
|---|---|---:|---:|---:|---:|
| A | I1 |170/384|0|0|384|
| A | I2 |171/384|1|0|383|
| A | I3 |201/384|33|2|349|
| A | I4 |214/384|48|4|332|
| B | I1 |178/384|2|2|380|
| B | I2 |180/384|4|2|378|
| B | I3 |206/384|36|8|340|
B I3 and A I4 are exact full native interface references, not evidence of new computation. Descriptive increase when context q is restored suggests joint representation dependence, not causal isolation of operator encoding. I1 failure with near total unchanged recipient ranking rejects the specified scalar substitution sufficiency contract only. Neither absence of native computation nor pure operand disentanglement is established. Anti-copy alternative remains unresolved; not proof of answer copying. Geometry summaries present in result; distances not used for selection, no on-manifold claim. No new hypothesis/threshold or architecture selection.

Author verdict: COMPLETE_VALID_CONTROLS_SCOPED; primary I1 FAIL_SCOPED_ALL_12; 10 overall groups FAIL_SCOPED, 2 UNRESOLVED; native computation versus representation incompatibility UNRESOLVED. Distinct independent scientific acceptance required, no canonical settlement or lineage mutation before Owner acceptance. D1 closed, 53 lineage entries and canonical main 713c5086999fc4cb14d1e882e5bbc77d5735befa preserved. F5 OPEN; G2 additional execution, TRAIN/TEST, D2–D4, architecture and F6/F7 locked. Next: ICC_F5_DL01_G2_DISTINCT_INDEPENDENT_SCIENTIFIC_RESULT_ACCEPTANCE.

Scientific Knowledge First — Capability Before Efficiency.
Reuse First — Adapt Second — Build Only What Is Missing.
