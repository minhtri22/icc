# ICC — ROADMAP

**ICC — Science of Building Intelligence**

*Nghiên cứu nguyên lý — Xây dựng thành phần — Hợp thành trí tuệ — Kiểm chứng năng lực — Tối ưu hệ thống.*

**Phiên bản:** V02 · 19/12/2026 (Owner duyệt chương trình kiến trúc mở, §4m) · V01 05/12/2026 · tiêu chí F0–F7 không đổi  
**Phạm vi:** F0 nền tảng + 7 bước nghiên cứu F1–F7; chi tiết thực hiện F1 theo PR01–PR07.  
**Vị trí:** Tài liệu điều hướng tại gốc repository, dùng để bám sát lộ trình và chống phát sinh phạm vi. Không phải execution admission, không thay thế Charter, Scientific Precode, manifest hoặc receipt đã phê duyệt.

## 1. Mục tiêu xuyên suốt

Nghiên cứu các nguyên lý tính toán, thông tin và học; kiểm chứng năng lực của từng thành phần; hợp thành các thành phần đã được xác lập để xây dựng hệ thống trí tuệ có khả năng học, tính toán, chuyển giao, reasoning và mở rộng. Không khóa trước kiến trúc cuối cùng. Không bắt buộc phải phát minh primitive mới nếu cơ chế thông thường đủ đáp ứng câu hỏi khoa học.

## 2. Roadmap cố định F0–F7

F0 là nền tảng đã đóng. F1–F7 là bảy bước kế tiếp. Mỗi bước phải có phạm vi, mục tiêu, dependency, ngân sách áp dụng, điều kiện mở khóa và exit rõ ràng theo Charter §07–09. Không tạo phase trung gian ngoài danh mục này.

| Phase | Mục tiêu và phần việc chính | Dependency / điều kiện mở | Exit — bằng chứng cần có | Trạng thái tại checkpoint |
|---|---|---|---|---|
| F0 — Scientific Foundations | Nguyên lý tính toán, thông tin, cơ chế, học, hợp thành, chi phí; đánh giá lại roadmap; scientific precode; tổng hợp nền tảng. | Charter được duyệt. | Giả thuyết phân xử được, precode, oracle/đối chứng, budget, closeout scoped. | CLOSED — PASS SCOPED |
| F1 — Primitive Research | Kiểm chứng năng lực thành phần cơ sở, equivalence hoặc advantage đúng claim; reference thông thường trước, assay nhỏ khi cần. | F0 closeout và Owner mở F1. | Core candidate/reference đủ căn cứ cho câu hỏi học tiếp theo; verdict khoa học và closeout. Không bắt buộc local superiority. | CLOSED — NEGATIVE SCIENTIFIC CLOSURE (Pilot B) |
| F2 — Learnable Cell | Học từ input hợp lệ; gradient, acquisition, held-out, matched exposure/budget; transfer nhỏ nếu phù hợp. | F1 closeout, câu hỏi F2 có căn cứ và Owner mở phase. | Learned competence tái lập trong phạm vi, không oracle/shortcut, giới hạn rõ. | CLOSED — PASS SCOPED WITH LIMITATIONS (LC01 V02) |
| F3 — Composition | Hợp thành units, interface, role/logic, protected payload, continuation, held-out depth và compositional transfer khi claim yêu cầu. | F2 closeout và component/interface phù hợp đã được xác lập. | Competence qua chuỗi hợp lệ, downstream tests, không suy từ local gain. | CLOSED — PASS SCOPED WITH LIMITATIONS (CP01) |
| F4 — Temporal & Transfer | State chỉ khi cần; historical access/reset, delayed context, retention và source→target transfer, unseen roles/relations. | F3 closeout, câu hỏi temporal/transfer và đối chứng được duyệt. | Temporal/transfer competence có đối chứng, cost và failure boundaries. | CLOSED_SCOPED_WITH_MIXED_FINDINGS |
| F5 — Model Integration | Native language objective, generation, logic/reasoning với verifier, matched controls; tích hợp các năng lực đã kiểm chứng. | F4 closeout, interfaces và năng lực phù hợp đã xác lập. | Chất lượng đa nhiệm, learning ổn định, regression được phân xử. | OPEN — native integration chưa đạt (MI01 FAIL, NSI01 V02 FAIL); ứng viên KF-RB01 PREPARED, chưa grant (xem §4l) |
| F6 — Scaling | Nhỏ → M-scale → B-scale khi đủ căn cứ; quality/compute curves, runtime/traffic, stability và distributed feasibility. | F5 closeout, nấc scale, baseline, feasibility và budget được duyệt. | Evidence hỗ trợ nấc tiếp; không ngoại suy thành công B-scale, không tăng capacity bằng mọi giá. | UNOPENED |
| F7 — Extensions | Chỉ bổ sung cơ chế có câu hỏi falsifiable và lợi ích chức năng/học/robustness/chi phí. | F6 closeout, nhu cầu và trade-off có căn cứ, Owner duyệt. | Lợi ích/Pareto được nghiệm thu, regression/custody đóng. | UNOPENED |

Thứ tự quản trị là tuần tự. Assay nhỏ về learning, composition, transfer hoặc temporal behavior có thể nằm trong phase đang mở nếu trực tiếp phân xử claim và đã được duyệt scope/budget; không phải mở phase sau. Phase có thể đóng với tri thức âm hoặc HOLD; không tự động mở phase kế tiếp vì một kết quả PASS hay FAIL.

### F0 — Các phần đã đóng (không mở lại)

| Phần | Nội dung |
|---|---|
| F0.1 | Nền tảng tính toán |
| F0.2 | Nền tảng thông tin |
| F0.3 | Cơ chế tính toán |
| F0.4 | Học và hợp thành |
| F0.5 | Chi phí và scaling |
| F0-R | Đánh giá lại lộ trình: KEEP F0–F7 |
| F0.6 | Scientific Precode CC03 |
| F0.7 | Tổng hợp, nghiệm thu và đóng F0 |

F0 CLOSED PASS SCOPED: 444 mục đăng ký tri thức/tài liệu và 91 tham chiếu tài sản; không đồng nhất số mục với phát hiện mới hoặc tài sản đã qualification. Chỉ tiếp nhận delta mới khi trực tiếp ảnh hưởng đến câu hỏi đang xét; không tái nghiên cứu F0.

## 3. F1 — Lộ trình thực hiện duy nhất PR01–PR07

**Câu hỏi đầu tiên:** H0-CC03-REF — reference neural network thông thường có thể học năng lực tính toán quan hệ phụ thuộc ngữ cảnh, đạt native Boolean competence trên TRAIN và các họ tổ hợp operator–ordered-role held-out của cả ba seed theo exact Scientific Precode V02 hay không?

Đây là câu hỏi learned competence hữu hạn, không phải tuyên bố transfer learning, binding nội tại, general reasoning hoặc kiến trúc cuối cùng của ICC. Expressive sufficiency đã có phân xử lý thuyết; không thay bằng chứng học bằng oracle hoặc biểu diễn có sẵn.

| Bước | Phần việc / mục tiêu | Dependency | Exit / sản phẩm cần có | Trạng thái tại checkpoint |
|---|---|---|---|---|
| PR01 | Mở phạm vi F1; custody Charter, F0 closeout, Scientific Precode V02. | F0 đóng. | Opening contract và nguồn chính thức, authorized workspace parity. | COMPLETE |
| PR02 | Đặc tả reference implementation: component roles, numerical contract, data rights, isolation, seals, verifier, resource plan. | PR01 hoàn tất. | Specification được review, formal Owner acceptance. | CLOSED — PASS SCOPED |
| PR03 | Implementation tối thiểu và technical qualification độc lập. | PR02 đóng; quyền implementation/fixture riêng theo phạm vi. | Exact source/config/manifest, independent oracle, numerical/Adam parity, checkpoint/evidence controls, isolation/enforcement, F01–F05 và technical closeout. | CLOSED — TECHNICAL PASS SCOPED (V04) |
| PR04 | Actual assay admission và TRAIN preparation: single lawful assignment, split, atomic coverage, roster/manifest, verifier và quyền dữ liệu. | PR03 đóng; Owner mở PR04 riêng. | Actual roster/custody/split audit và admission hợp lệ; không held-out learner access. | CLOSED — SCOPED |
| PR05 | Acquisition: chạy đúng TRAIN protocol ba seed, checkpoint update 0/2000, đầy đủ step/loss/resource/stop evidence. | PR04 nghiệm thu; quyền TRAIN riêng. | Acquisition evidence và checkpoint seals; không held-out scoring, không thêm run/arm/tuning. | CLOSED — ACQUISITION ACCEPTED SCOPED |
| PR06 | Held-out evaluation và scientific adjudication: independent evaluator/verifier, sealed predictions, native/learned axes, verdict. | PR05 đóng, đủ seals; Owner cấp TEST riêng. | Exact V02 scientific verdict và positive/negative/invalid/unresolved boundaries. | CLOSED — FALSIFIED_SCOPED / PILOT_FALSIFIED_SCOPED |
| PR07 | Reaudit, consolidation và F1 disposition. | Kết quả/giới hạn PR01–PR06 được phân xử; valid negative có thể kết thúc theo scope được duyệt. | Distinct assessment, evidence/ledger/closeout, Owner acceptance, canonical settlement/merge tương ứng. | CLOSED — OWNER ACCEPTED DISTINCT DISPOSITION |

PR01–PR07 là chỉ mục công việc trong F1, không phải bảy phase mới. Không thêm PR08 hoặc một chuỗi gate song song. Không mở F2 chỉ vì hoàn thành code, fixture hoặc một kết quả TRAIN.

### Scientific Precode V02 — Phạm vi đã khóa

| Tham số | Giá trị |
|---|---|
| Task | 3 Boolean operands; AND/XOR/IMP; ordered roles |
| Reference | Dense affine 12 → 128, ReLU, affine 128 → 2, cả hai bias |
| Trainable parameters | 1.922 |
| Dữ liệu | 144 observations; TRAIN 96 / held-out 48; exact legal split V02 |
| Seeds | 17, 42, 91 |
| Acquisition | FP64; full-batch Adam; 2.000 updates/seed, tổng 6.000 |
| Giới hạn assay tương lai (chưa cấp quyền chạy) | 576.864 logical example forwards theo protocol; Machine-1 CPU; ≤4 worker threads; ≤2 GiB peak worker RSS; ≤1.800 s active operation wall; ≤256 MiB artifacts |
| Kết luận | Native và learned tách riêng; giữ exact V02 aggregate verdict, strict correctness và valid negatives |

Không đổi model, seed, split, optimizer, threshold hoặc budget trong assay đang khóa. Các con số chỉ là tham chiếu đến exact protocol, không phải quyền thực thi.

## 4. PR03 — Historical checkpoint 05/12/2026 (preserved)

**Historical snapshot — superseded for current status by the F1 closeout below.** Không phải chỉ thị hiện hành; PR03–PR07 đã đóng về phạm vi đã duyệt. Không mở lại C/P/Q/S.

**Checkpoint 05/12/2026:** L1 FORMALLY ACCEPTED — L2 OPEN HOLD — L3 LOCKED.

- V03 source: `63583e00e4263f4f495541cbed7349b2d8aa4dd5`. Fixture Manifest V03 SHA-256: `88c19d9b5431f0c71068014a79577701d0f27ac6f0268896eac44a493d64e0be`. Không tạo V04 để xử lý vấn đề quản trị.
- H2 prospective contract EFFECTIVE. Historical resource compliance NOT_ESTABLISHED; historical remaining UNKNOWN; không hồi tố PASS hoặc tái cấp ngân sách.
- C-only OWNER_MANUAL và phân loại ledger đã được Owner chấp thuận có điều kiện. Owner xác nhận chưa thao tác ICC ngoài phiên ChatGPT. Gateway trace trước đó chưa ghi nhận dispatch mới sau H2 trong phạm vi snapshot. Không suy ra tổng tài nguyên còn lại hoặc hard enforcement đã đạt.
- F01–F05: 0/5; model forward/training chưa thực hiện; TEST LOCKED.

| Thứ tự trong PR03 | Việc duy nhất cần hoàn tất | Điều kiện kết thúc |
|---|---|---|
| L1 — Static acceptance | Bảo toàn nghiệm thu source V03 đã có. | DONE; không review lại. |
| C — Documentary custody | Xác minh đúng checkout ICC tại Machine-1, ưu tiên exact snapshot đã tồn tại; chỉ đồng bộ nếu cần và đủ điều kiện. | Exact V03 identity, 10/10 source/config/manifest hashes, preservation, resource receipt. |
| P — Bounded preflight | Chỉ đối chiếu các điều kiện thực tế còn thiếu: isolation, RSS/thread/time/output/cleanup, runtime/FP và entry gate. | C PASS; evidence đủ cho pre-launch và cơ chế fail-closed trước fixture body; actual entry evidence gắn đúng worker theo grant Q có điều kiện. |
| Q — Synthetic technical qualification | F01 FP64 arithmetic; F02 rows/verifier; F03 sealing/evidence; F04 verdict precedence; F05 control/chronology. | Exact Owner conditional Q grant, đủ entry predicates từng worker, 5 case results/terminal evidence, distinct acceptance L2; dừng khi điều kiện không đạt. |
| PR03 closeout | Tổng hợp technical evidence đã có, residual disposition và Owner acceptance. | PR03 đóng theo scope đã duyệt; PR04 chỉ mở riêng sau đó. |

C/P/Q chỉ là các phạm vi thẩm quyền trong PR03, không phải phase hay operation nghiên cứu mới. S là scientific admission/execution đã nằm trong PR04–PR06, không phải một bước bổ sung.

### Ràng buộc ngân sách H2 đã duyệt (không mở rộng)

Outer prospective ≤300 s = 120 s preparation + 120 s inner + 60 s reserve. C-only có điều kiện ≤90 s (75 s công việc + 15 s kết thúc) và ≤1 MiB technical evidence, trong preparation và outer evidence cap; không suy ra đã có đủ số dư. Inner: 18 s preflight cộng dồn + 86 s bodies + 16 s cleanup. Giữ outer technical worker ≤1 thread, ≤1 GiB RSS, ≤32 MiB technical evidence; inner worker ≤1 thread, ≤256 MiB RSS, ≤2 MiB persisted/live output theo manifest; tối đa 5 launches, 5 case invocations, 1 concurrent worker, 0 retry, 0 scientific computation. C-only Git/tài liệu ghi nhận số đo khả dụng, không tuyên bố hard-cap compliance chưa chứng minh; không áp dụng ngoại lệ C cho P/Q. Ghi chi phí thực tế và evidence đúng phạm vi ledger; không dùng reserve cho việc thường. Entry gate feasibility chưa xác lập; không launch để kiểm tra khi chưa đủ điều kiện bảo vệ.

**Bước tiếp theo duy nhất:** tiếp tục `ICC_F1_PR03_L2_H2_C_DOCUMENTARY_CUSTODY_SETTLEMENT`, hoàn tất C thực tế khi đủ điều kiện đã duyệt; nếu không đủ, chỉ nêu blocker có căn cứ và cách giải quyết tối thiểu trong operation hiện hữu. Không tạo thêm proposal/receipt chỉ để xác nhận lại quyết định cũ. Không mở P/Q/S trước điều kiện tương ứng.

## 4a. F1 — Final scientific disposition 07/12/2026

Owner accepted exact PR07 disposition `e99023b79c315306d81654186ad731067134c2db`, SHA-256 `0e6b87f40f7f22ab5518f5c62500e78361ecdea1478dce87c55739b920dddf5d`. [F1 final closeout receipt](docs/ICC_F1_FINAL_NEGATIVE_SCIENTIFIC_CLOSEOUT_RECEIPT_V01.json).

- H0-CC03-REF: FALSIFIED_SCOPED; assurance: PILOT_FALSIFIED_SCOPED. Full V02 assurance NOT ESTABLISHED.
- 3/3 seeds exact TRAIN; 0/3 exact held-out recombination. Final aggregate TRAIN 288/288, TEST 92/144, joint contrasts 630/804.
- Conventional reference retained as finite negative comparator. No causal mechanism, alternative primitive necessity or final architecture established.
- F1 CLOSED — NEGATIVE SCIENTIFIC CLOSURE. PR01–PR07 CLOSED SCOPED. F2–F7 UNOPENED; no training, retry or new scientific execution authorized. No next phase automatically admitted.


## 4b. F2 — Final scientific disposition 09/12/2026

Supersedes historical phase-status statements above; F0/F1 findings unchanged. [Owner-directed closeout](docs/ICC_F2_LC01_V02_OWNER_SCIENTIFIC_CLOSEOUT.md) · [Independent acceptance](docs/ICC_F2_LC01_V02_INDEPENDENT_SCIENTIFIC_ACCEPTANCE_RECEIPT.md) · [Lineage](lineage.md) · [Canonical settlement](docs/ICC_F2_CANONICAL_SCIENTIFIC_SETTLEMENT.md).

- LC01 V02 CLOSED — PASS_SCOPED_WITH_LIMITATIONS. F2 scientific exit SATISFIED_SCOPED; F2 CLOSED SCOPED upon canonical settlement.
- B (306 params) sufficiency PASS_SCOPED; A (562 params) also acquired full-cell competence. 3/3 seeds per arm, each final TRAIN 512/512, TEST 256/256, contrasts 1152/1152, routes 64/64. Comparative NOT_SUPPORTED, k=0. No parameter-minimality or physical-efficiency claim.
- One committed finite Boolean table/split assignment; preserve functional routing scope and unresolved semantic invariance, causal mediation, dynamic selection, composition and broader transfer. No new mechanism justified by LC01.
- Preserve B as candidate and A as comparator. F3 may be opened by Owner decision only; start with minimal composition contract and falsifiable downstream question, not infrastructure. F3–F7 remain UNOPENED; no scientific execution granted.

## 4c. F3 — Owner opening 09/12/2026

F3 OPEN — DESIGN_ONLY under explicit Owner direction. [CP01 scientific question and minimal design V01](docs/ICC_F3_COMPOSITION_SCIENTIFIC_QUESTION_AND_MINIMAL_DESIGN_V01_VI.md). First question: zero-shot composition of the six frozen LC01 checkpoints, hard typed interface versus continuous soft continuation, depth 2/3; no new parameters or TRAIN. Candidate design and proposed assay envelope pending distinct scientific review and Owner execution approval. This supersedes prior historical F3 UNOPENED statements only; F0–F2 closed, F4–F7 unopened. No new infrastructure, automatic F3 exit or execution grant.

## 4d. F3 — CP01 scientific settlement 10/12/2026

CP01 CLOSED — ACCEPTED_SCOPED_WITH_LIMITATIONS. [Actual receipt and independent acceptance](docs/ICC_F3_CP01_ACTUAL_SCIENTIFIC_RECEIPT_V01.json) · [lineage](lineage.md). Both A/B H/S exact 129024/129024 prefixes, 98304/98304 whole depth-3 trajectories, 18480/18480 genuine continuous dependency witnesses; zero new parameters or updates. One-shot consumed. F3 OPEN; F4–F7 UNOPENED. Next sole action: F3 scientific exit assessment against Charter; determine whether a genuinely missing composition capability warrants another assay. No automatic new experiment, learned planner, or infrastructure work. This supersedes prior CP01 DESIGN_ONLY status; historical documents unchanged.

## 4e. F3 — Scientific exit assessment and closeout 10/12/2026

F3 CLOSED — PASS SCOPED WITH LIMITATIONS; scientific exit SATISFIED_SCOPED. [Exit assessment and handoff](docs/ICC_F3_SCIENTIFIC_EXIT_ASSESSMENT_V01_VI.md). Accepted CP01 meets Charter §07 within its finite supplied-schedule contract. No CP02, no new experiment. Preserve both A/B and all 14 lineage entries, F0–F2 historical results, one-shot and limitations. Unresolved arbitrary depth/state, planner, cross-task transfer and physical superiority are not compulsory F3 blockers. F4 scientific handoff ready; F4 UNOPENED pending phase-specific Owner opening/question and comparator approval; F5–F7 UNOPENED. This supersedes the prior F3 OPEN status, without changing Charter or roadmap criteria.

## 4f. F4 — Owner opening 10/12/2026

F4 OPEN — TS01 DESIGN_ONLY under explicit Owner instruction. [Temporal & Transfer scientific question and minimal design V01](docs/ICC_F4_TEMPORAL_AND_TRANSFER_SCIENTIFIC_QUESTION_AND_MINIMAL_DESIGN_V01_VI.md). TS01: conditional two-bit historical-information lower bound under full work-state replacement and delayed recall/computation contract; exact packed-state reference, frozen A/B H/S with delayed selection/reset; proposed 76800 native forwards, 60 batches, zero training and new parameters. Transfer remains a distinct F4 claim, not yet designed. No execution authorization; distinct scientific design review then Owner exact assay/budget approval. F0–F3 closed, F5–F7 unopened. Supersedes prior F4 UNOPENED status; no infrastructure research.

## 4g. F4 — TS01 canonical settlement 10/12/2026

TS01 CLOSED_PASS_SCOPED_WITH_LIMITATIONS; [settlement and transfer readiness](docs/ICC_F4_TS01_CANONICAL_SCIENTIFIC_SETTLEMENT_AND_TRANSFER_READINESS_ASSESSMENT_V01_VI.md). Distinct reviewer acceptance terminal 6452; 108/108 sealed members verified, A/B H/S 76800/76800 native rows, 8064/8064 continuous historical and 2784/2784 joint witnesses exact. Eight scientific entries appended; prior 14 preserved. Temporal leg satisfied scoped; Transfer unresolved; F4 OPEN. Next sole action ICC_F4_TRANSFER_SCIENTIFIC_QUESTION_AND_MINIMAL_DESIGN. No TS02, new mechanism, TRAIN, execution grant or F5 opening. Supersedes prior TS01 DESIGN_ONLY status.

## 4h. F4 — TR01 transfer design 10/12/2026

[TR01 scientific question and minimal design V01](docs/ICC_F4_TRANSFER_SCIENTIFIC_QUESTION_AND_MINIMAL_DESIGN_V01_VI.md). Four disjoint target operator tables, altered parity-function count, sufficient target labels and held-out target role pairs; A/B source initialization versus paired scratch, matched target exposure; proposed 2400 optimizer updates, 660480 logical forwards, 240s two-stage budget. No actual target draw, TRAIN, implementation or TEST release. TR01 DESIGN_ONLY; distinct scientific design review pending. TS01 closed scoped, F4 OPEN, F5–F7 unopened. No TS02 or infrastructure study.

## 4i. F4 — TR01 settlement and exit proposal 10/12/2026

TR01 CLOSED_SCOPED_MIXED_FINDINGS — [canonical settlement and F4 exit proposal](docs/ICC_F4_TR01_CANONICAL_SCIENTIFIC_SETTLEMENT_AND_F4_EXIT_ADJUDICATION_PROPOSAL_V01_VI.md). Independent terminal6476 PASS_SCOPED; 46080 raw rows, 60 panels, 69120 contrasts, 3840 routes. Target full competence T5/6 vs S1/6; transfer routing30/30 panels exact. Consistent material positive transfer A/B NOT_SUPPORTED; B349 valid negative gain and routing-insufficiency counterexample. 11 knowledge entries appended, prior22 preserved (33 total). F4 OPEN — Owner exit adjudication pending; proposed scoped closure with limitations, no F5 opening, TR02, TS02 or new execution authority. Source/manifest consolidation pending phase closeout. Supersedes prior TR01 DESIGN_ONLY status.

## 4j. F4 — Owner scientific closeout 10/12/2026

F4 CLOSED_SCOPED_WITH_MIXED_FINDINGS — [Owner scientific closeout](docs/ICC_F4_OWNER_SCIENTIFIC_CLOSEOUT_V01_VI.md). Temporal and scoped transfer competence accepted; consistent positive transfer A/B NOT_SUPPORTED, B349 negative-transfer counterexample preserved; source-task retention and causal mechanism unresolved. All 33 lineage entries preserved. Exact TR01 accepted source and frozen manifests consolidated; no new scientific execution. F5–F7 UNOPENED; no TR02 or TS02. Supersedes earlier F4 OPEN status.

## 4k. F5 — Owner opening 10/12/2026

F5 OPEN — [Owner opening and proposed MI01 scientific question](docs/ICC_F5_OWNER_PHASE_OPENING_AND_SCIENTIFIC_QUESTION_V01_VI.md). First question: native causal token-to-computation integration using one shared trainable sequence model and next-token objective, held-out free-running generation and independent logic/continuation checks. No externally supplied semantic operands, oracle schedule or gold intermediate values in native inference. Exact architecture, baseline, split, thresholds and budget not yet locked; no implementation, scientific data draw, TRAIN or TEST authority. F0–F4 closed, 33 lineage entries preserved, F6–F7 unopened. Next sole action ICC_F5_MI01_NATIVE_CAUSAL_TOKEN_COMPUTATION_SCIENTIFIC_DESIGN.

## 4l. F5 — Trạng thái thực tế 19/12/2026

Supersedes trạng thái "MI01 SCIENTIFIC_QUESTION_PROPOSED" ở §2/§4k. Chỉ tổng hợp kết quả đã kết toán; không sửa receipt, lineage hay tiêu chí phase. F0–F4 CLOSED, F6–F7 UNOPENED.

| Nhánh việc F5 | Kết quả đã kết toán | Nguồn |
|---|---|---|
| MI01 — tích hợp native token→computation (B1155, A1411, RNN R1149; 9 run × 608 updates) | CLOSED_NEGATIVE_SCOPED. Cả ba arm FAIL, kể cả trên TRAIN (0/36 family đạt ngưỡng); whole TEST 58–61%. MI01-K01…K09. | [MI01 terminal acceptance](docs/ICC_F5_MI01_DISTINCT_TERMINAL_ACCEPTANCE_RECEIPT_V01_VI.md) |
| DL01 D0–D6 — phân rã và định vị thất bại (hồi cứu + D4 Local-only) | Thay canonical riêng lẻ không cứu được (D1, G2). Local-only không cứu được (D4 H-L/H-J FAIL). Gradient có nhưng rất yếu ở Local (D5). Mã role-order không nhất quán (D6). Cơ chế D5-K05 UNRESOLVED. | [lineage](lineage.md) DL01-D0…D6-K10 |
| NSI01 — giao diện ngữ nghĩa học được (604) + B306 đóng băng | B306 typed exact 1728/1728. Giao diện học được FAIL tổng quát hóa (K02–K03). Chỉ thay đồng thời value+role+operator mới khôi phục exact (K18, K27). K41: hai nghiệm cùng 384/384 TRAIN lệch 362/768 trên held-out. Science-first V02 trên hợp đồng separating FAIL (K47), gain mixed (K48). | [nhánh NSI01 @030c0b9](https://github.com/minhtri22/icc/blob/030c0b917a136cae48601d239a536fec24573967/lineage.md) — NSI01-K01…K52, **chưa merge vào main** |
| ICC-KF RB01 — liên kết địa chỉ danh tính dùng chung (180 tham số + B306 = 486) | Ứng viên kiến trúc; hiện thực + self-QA tổng hợp 45/45; gói CP192 matched diagnostic PREPARED 39/39. Không có kết quả khoa học; chưa grant, TRAIN/TEST LOCKED. | [kiến trúc](https://github.com/minhtri22/icc/blob/030c0b917a136cae48601d239a536fec24573967/docs/ICC_KF_CAPABILITY_ALIGNED_ARCHITECTURE_V01_VI.md) · [diagnostic](https://github.com/minhtri22/icc/blob/030c0b917a136cae48601d239a536fec24573967/docs/ICC_KF_RB01_CP192_MATCHED_DIAGNOSTIC_V01_VI.md) |

Lineage: 75 mục trên main; 127 mục trên nhánh NSI01 (77 PASS, 29 FAIL, 21 UNRESOLVED).

Kết luận vận hành: lõi tính toán B306 đủ trên input typed. Nút thắt F5 là hình thành giao diện tri thức native từ token thô: binding identity/value/role/operator phải tổng quát hóa, không chỉ khớp TRAIN. Các câu hỏi K22/K33 (cơ chế hình thành) còn UNRESOLVED.

Còn mở trước F5 exit: (1) native integration exact và tổng quát hóa; (2) semantic holdout mới, độc lập (CP192 nay chỉ có giá trị chẩn đoán); (3) hợp thành/bộ nhớ native, không cần schedule/control cấp từ ngoài; (4) ngôn ngữ ngoài synthetic; (5) đa nhiệm, ổn định khi học, regression và giữ kỹ năng nguồn; (6) logic/reasoning có verifier.

Việc tồn đọng (không phải tri thức khoa học): merge nhánh NSI01 sau Author self-QA theo AGENTS.md; xác nhận dữ liệu và checkpoint B306 lịch sử trên Machine-1 trước mọi grant mới.

**Đề xuất chiến lược kế tiếp:** [ICC B-scale Open-Architecture Program V01](docs/ICC_BSCALE_OPEN_ARCHITECTURE_PROGRAM_PROPOSAL_V01_VI.md). Owner đã duyệt, xem §4m.

## 4m. Roadmap V02 — Owner duyệt chương trình kiến trúc mở 19/12/2026

Quyết định Owner trong hội thoại: "Duyệt đề xuất, merge PR và bắt đầu đợt E1".

Có hiệu lực từ ngày này:
- Chương trình trong [đề xuất V01](docs/ICC_BSCALE_OPEN_ARCHITECTURE_PROGRAM_PROPOSAL_V01_VI.md): Axiom Conformance Suite làm tiêu chí khóa kiến trúc (L0–L3; chỉ khóa khi đạt đủ 9 tiên đề), ICC-Bench, portfolio C0–C3, thang S0–S3 ánh xạ vào F5–F7, tầng Exploration/DEV, quy tắc dừng chẩn đoán.
- PyTorch CPU được dùng cho exploration. Confirmation giữ FP64 và verifier NumPy độc lập.
- Đợt E1 được mở với ngân sách: exploration ≤8 CPU-giờ cho cả đợt; confirmation ≤2 CPU-giờ, 1 lần release TEST, 0 retry, RSS ≤4 GiB. Theo §8 của đề xuất, release TEST cho confirmation vẫn cần Owner cấp riêng sau khi exploration khép lại.

Chưa quyết định, vẫn mở: grant hay bỏ gói KF-RB01 CP192; merge nhánh `research/f5-nsi01-design-v01`.

Giữ nguyên: thứ tự F0–F7, Charter v0.2, lineage và mọi receipt. F5 OPEN; F6–F7 UNOPENED. Kiến trúc ở mức L0 (mở).

## 5. Kỷ luật chống phát sinh

Áp dụng Charter §07–09 và F1 Opening Contract. Mục tiêu là đi tới evidence khoa học, không tối đa hóa số operation, tài liệu hay gate.

1. **Một bước hiện hành, một mục tiêu phân xử.** Bám đúng F0–F7 và PR01–PR07. Mọi phần việc phải ánh xạ tới một nghĩa vụ đã tồn tại và một bằng chứng đầu ra. Không mở operation nghiên cứu mới để xử lý cùng blocker.
2. **Reuse first — Adapt second — Build only what is missing.** Dùng exact evidence/receipt/candidate đã được nghiệm thu; chỉ xử lý phần thiếu hoặc lỗi mới có ảnh hưởng trực tiếp. Không lặp H1/L1/F0, không cấp lại quyền đã duyệt, không nghiên cứu lại hạ tầng nếu không cần cho claim.
3. **Không phát sinh gate, framework, benchmark, training arm, phase hoặc scope ngoài roadmap.** Nếu một công việc không phục vụ exit hiện hành, hoãn về phase phù hợp hoặc loại bỏ. Không biến tài liệu hành chính thành điều kiện khoa học mới.
4. **Không bỏ nghĩa vụ kiểm chứng để chạy nhanh.** Thiếu authority, dữ liệu, cận tài nguyên, isolation, verifier, parity hoặc bằng chứng bắt buộc: HOLD đúng phạm vi. Tách scientific failure khỏi execution/custody failure. Không tự tăng ngân sách hoặc đổi protocol.
5. **Blocker thực sự:** nêu điều khoản gốc, bằng chứng thiếu, tác động tới exit và hành động tối thiểu; tận dụng quyền hiện hữu nếu đủ. Chỉ trình Owner khi cần quyết định mới về scope, budget, authority hoặc contract. Nếu chưa có bằng chứng mới và không có hành động hợp lệ, giữ HOLD thay vì lặp vòng phê duyệt.
6. **Hoàn thành trước khi mở tiếp.** Exit theo scope đã duyệt, reaudit có trọng tâm, consolidation và merge evidence được Owner chấp thuận. Không tạo thêm gate đóng phase ngoài yêu cầu Charter. Giữ đầy đủ negative results, invalid/unresolved, provenance và resource ledger.
7. **Thay đổi roadmap:** chỉ khi có lý do khoa học hoặc dependency thực sự, phân tích impact và Owner duyệt version riêng. Không tự mở F2–F7, không tự bổ sung PR08; cập nhật trạng thái khi có evidence mới, không viết lại lộ trình chỉ vì gặp HOLD.

Mọi báo cáo tiếp theo nên nêu ngắn: phase/PR hiện hành → nghĩa vụ đang xử lý → kết quả/bằng chứng → blocker (nếu có) → một bước kế tiếp. Không tạo thêm tài liệu cho chính định dạng báo cáo này.

## 6. Nguồn thẩm quyền bất biến

- [Charter v0.2 — §07–09](https://github.com/minhtri22/icc/blob/190eaead46f0743ee61f6c1635b1368adb56b0af/docs/NEURAL_FOUNDATIONS_CHARTER_V02_TARGETED_SUCCESSOR_VI.md)
- [F0-R Roadmap Reassessment](https://github.com/minhtri22/icc/blob/190eaead46f0743ee61f6c1635b1368adb56b0af/docs/ICC_F0_R_ROADMAP_REASSESSMENT_V01_VI.md)
- [F0 Final Closeout](https://github.com/minhtri22/icc/blob/190eaead46f0743ee61f6c1635b1368adb56b0af/docs/ICC_F0_FINAL_DISTINCT_ACCEPTANCE_AND_CLOSEOUT_RECEIPT_V01_VI.md)
- [Scientific Precode CC03 V02](https://github.com/minhtri22/icc/blob/f32fa24f342d19e4d86e9e7b09115c19b64cfcf4/docs/ICC_F0_6_CC03_SCIENTIFIC_PRECODE_V02_VI.md)
- [F1 Opening Contract — PR01–PR07](https://github.com/minhtri22/icc/blob/94426c8a69ae6edc81553d047fdd3d20b33b4e6e/docs/ICC_F1_PRIMITIVE_RESEARCH_OPENING_CONTRACT_V01_VI.md)
- [L1 Formal Acceptance](https://github.com/minhtri22/icc/blob/da4ddb007ec58ab07e1c0944d2ba954c330ff1f2/docs/ICC_F1_PR03_V03_L1_FORMAL_ACCEPTANCE_AND_L2_ADMISSION_PREREQUISITE_SETTLEMENT_RECEIPT_V01_VI.md)
- [Manifest V03](https://github.com/minhtri22/icc/blob/63583e00e4263f4f495541cbed7349b2d8aa4dd5/docs/ICC_F1_PR03_CC03_NON_ROSTER_FIXTURE_MANIFEST_V03.json)
- [H2 Formal Owner Acceptance](https://github.com/minhtri22/icc/blob/f832b022c4eba07ae9de9386749eb6b624bcab17/docs/ICC_F1_PR03_L2_H2_PROSPECTIVE_CONTRACT_FORMAL_OWNER_ACCEPTANCE_RECEIPT_V01_VI.md)
- [C Owner Manual Acceptance & Admission Settlement](https://github.com/minhtri22/icc/blob/3422485be758726436b72cb370783aac6673e2fc/docs/ICC_F1_PR03_L2_H2_C_OWNER_MANUAL_ACCEPTANCE_AND_ADMISSION_SETTLEMENT_RECEIPT_V01_VI.md)

Nếu cách diễn đạt trong roadmap khác exact source, exact approved source và Owner receipt tương ứng có hiệu lực; chỉ sửa diễn đạt cần thiết, không tự thay đổi hợp đồng.

**ICC — Science of Building Intelligence.**
