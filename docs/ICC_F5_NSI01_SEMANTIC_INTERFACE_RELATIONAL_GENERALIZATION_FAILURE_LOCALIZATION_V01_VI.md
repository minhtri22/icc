# ICC F5 NSI01 — Định vị thất bại giao diện ngữ nghĩa và tổng quát hóa quan hệ
Operation ICC_F5_NSI01_SEMANTIC_INTERFACE_RELATIONAL_GENERALIZATION_FAILURE_LOCALIZATION; parent CP133; scientific V02 closed. Author self-QA. Read-only descriptive localization, not intervention or new training. Exact aggregate ledger: [JSON](ICC_F5_NSI01_RELATIONAL_GENERALIZATION_LOCALIZATION_LEDGER_V01.json), commit f45e4a0d4d233698674b464ca520c00c6025bd0f, blob 7ad0ab58edd150b3588b072fbe332bf36d967bf0.
## 1. Evidence and method
Ordinary Native Core job rjob_f5b95633aa5c5e771717b57fb3999944, terminal6970 SUCCEEDED exit0, stdout/stderr EOF, stderr empty. Python stdlib read-only analysis of 36 existing native panels (3 seeds x3 arms x2 snapshots x2 partitions), 20736 observed rows, 96768 pre-existing witness joins, 18 final hard panels. Raw SHA256 and lengths checked against member seal for every accessed keys/observed/metrics/valid/logits file; all native binary correctness, joint canonical semantics, witness totals/changed/both-correct/changed-both-correct and final hard correctness independently recalculated and matched saved verifier. No model imports, new model calls, updates, new roster, new loss, or new architecture. Not a full 16507-event journal audit or independent recomputation of logits from parameters. Native u,v columns present and finite, but a distinct proposed typed-reference route-distance analysis was not dispatched: session no longer active at epoch134. No claim about quantitative u,v distance or causal sufficiency. No retry of refused dispatch. Preserve CP133 scope and acknowledge this remaining diagnostic limitation. All counts below are retrospective descriptive on fixed data; no new confirmatory threshold or posthoc fitting.
## 2. Field formation in Arm I
Each split pooled across three seeds at update608. Value columns are strict thresholded A/B/C/D vs oracle bits (ties wrong); operator/left/right unique argmax vs canonical target. Joint value correctness is all four bits; joint ordered role correctness requires both exact role fields. No assumption of independent marginal fields or random classifier significance.
| Field | TRAIN /1152 | TEST /2304 |
|---|---:|---:|
| A |603|1239|
| B |637|1278|
| C |572|1134|
| D |615|1180|
| All four values |103|189|
| Canonical operator |544|1062|
| Left role |304|523|
| Right role |293|508|
| Both ordered roles |47|91|
| All seven fields |3|1|
| True selected left bit read from decoded value vector |622|1210|
| True selected right bit read from decoded value vector |633|1196|
All-four value initial TRAIN74/1152 TEST152/2304; final103/1152 and189/2304. Both-role initial TRAIN183/1152 TEST3/2304; final47/1152 and91/2304. Initial paired interfaces identical in recorded field counts. Marginal value accuracy near the 50% balanced-bit baseline, not reliable extraction of payload. The selected-value diagnostic reads canonical true selected slots from decoded values, NOT native routed u/v. Operator field correct 544/1152 and1062/2304, imperfect and not independent of role/value errors. For seed113 left argmax never C (slot2) in either split; seed227/349 left argmax never A (slot0) in either split. Seed349 right argmax D in564/768 TEST rows. True canonical ordered role accuracy remains low even on TRAIN despite native output correctness. Alternative encodings and continuous soft computation may retain information not captured by threshold/argmax.
## 3. Distinct role legality vs native success
| Arm | TRAIN native correct | TEST native correct | TRAIN same-slot argmax | TEST same-slot argmax | TRAIN hard valid | TEST hard valid |
|---|---:|---:|---:|---:|---:|---:|
| I |1125|1512|656|1257|496|1047|
| R |818|1604|128|256|1024|2048|
| J |1067|1549|210|417|942|1887|
I native correct despite invalid hard projection: TRAIN637/1125; TEST776/1512; total1413/2637. Hard valid I1543/3456 and hard correct1110/3456, compared with native correct2637/3456. Each I panel's same-slot count equals hard invalid count; n.hard requires unique argmax, no bit threshold tie and distinct role argmax. Same-slot argmax is not equality of continuous distributions or of actual operands; legal soft role overlap was permitted by design. This supports a noncanonical continuous solution and hard-decode incompatibility, not proof that same-slot choice is the causal bottleneck or that adding a mask would solve generalization.
## 4. Functional invariance and response to changed relationships
Arm I pooled final. For oracle-unchanged pairs output flip means predicted class changed; for changed pairs output flip counts both unique and different classes; both correct is stronger. Denominators from locked witness families, no new model calls.
| Witness | TRAIN relevant count | TRAIN correct behavior | TEST relevant count | TEST correct behavior |
|---|---:|---:|---:|---:|
| Serialization (unchanged): predicted flip |576|23|1152|216|
| Irrelevant-bit (unchanged): predicted flip |1152|38|2304|700|
| Selected-bit oracle-changing: both correct |576|540|1152|247|
| Selected-bit oracle-changing: predicted flip |576|540|1152|377|
| Operator oracle-changing: both correct |576|545|1152|517|
| Operator oracle-changing: predicted flip |576|550|1152|559|
| Role swap oracle-changing: both correct |192|171|384|108|
| Role swap oracle-changing: predicted flip |192|177|384|171|
| One-role replacement oracle-changing: both correct |0|0|576|99|
| One-role replacement oracle-changing: predicted flip |0|0|576|159|
TEST selected-bit changes: both correct 21.44%, operator changes44.88%, role swap28.13%, one-role replacement17.19%. Serialization changed output despite invariant truth 18.75%; irrelevant bits 30.38%. TRAIN role swap and selected changes often succeed; failure is not absence of all learned response to relation. Pair count is fixed correlated finite witness corpus, not independent samples; differences across families are descriptive, not a causal rank. Arm R has zero both-correct on changed selected/swap/one-role TEST pairs (all three seeds), retained from CP133. Exact TEST role correctness varies across heldout role pairs; e.g. I-113 only1/768 jointly correct roles, I-227 28/768, I-349 62/768. No new generalization claim.
## 5. Scientific claims and boundary
NSI01-K06 PASS_SCOPED: field-level localization: Arm I final all-four value exact103/1152 TRAIN and189/2304 TEST, canonical op544/1152 and1062/2304; selected canonical value slots622/633 of1152 TRAIN and1210/1196 of2304 TEST; joint ordered roles47/1152 and91/2304. Native TRAIN correctness1125/1152 does not imply recovery of canonical interface. Fixed decode only, not an information-theoretic impossibility.
NSI01-K07 PASS_SCOPED: same-slot hard role argmax in656/1152 TRAIN and1257/2304 TEST; coincident aggregate hard-invalid counts;1413/2637 native-correct rows have invalid hard projection. Distinct role decoding is not necessary for observed soft native success under this design. Causal role of overlap unresolved; soft distributions may differ.
NSI01-K08 PASS_SCOPED: heldout functional invariance breakdown, serialization flips216/1152 and irrelevant-bit flips700/2304 despite invariant oracle. TRAIN23/576 and38/1152. Descriptive contrast; no causal mechanism or universal invariance claim.
NSI01-K09 PASS_SCOPED: partial relational discrimination and uneven transfer: changed-pair both-correct selected TRAIN540/576 TEST247/1152, operator545/576 vs517/1152, swap171/192 vs108/384, one-role TEST99/576. Some relational behavior present, no exact heldout competence. No H-I re-adjudication.
NSI01-K10 UNRESOLVED: whether alternate continuous encoding gives transferable functional operands, or noncanonical value/role/operator formation causally accounts for failed generalization. Cannot infer from canonical decoding or observational witnesses alone. Typed reference competence remains established.
## 6. Next single scientific question
ICC_F5_NSI01_CONTINUOUS_OPERAND_REFERENCE_ALIGNMENT_AND_ALTERNATE_CODE_ADJUDICATION. On frozen existing native and typed-reference ledgers only, compare u,v to exact typed B306 reference for same (q,i,j,x), test ordered contrast and response to role changes, examine whether any consistent noncanonical code can be supported by fixed, non-fitted comparisons (no posthoc decoder tuning). Distinguish failure of operand formation from noncanonical but functional representation. No model call, no architecture or loss change, no supervision. No new execution admission. F5 OPEN.