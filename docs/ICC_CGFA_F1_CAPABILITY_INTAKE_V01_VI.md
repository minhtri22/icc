# ICC — CGFA-1 Capability Intake v0.1

**Operation** `ICC_CGFA_F1_CAPABILITY_INTAKE`  
**Ngày** 2026-12-03  
**Disposition** 12/12 `REGISTERED_REFERENCE` ở cấp L1. Qualification, triển khai và ứng dụng thực nghiệm trong ICC đều `DEFERRED`.

## 1. Acknowledgment và nguồn tiếp nhận

| Hồ sơ | Byte | SHA-256 đã tính lại |
|---|---:|---|
| `HS/docs/CGFA_F1_CAPABILITY_TRANSFER_TO_ICC_V01_VI.md` | 5.470 | `7ef51d2d796d3cb291664255e400e3880405e5456cc1bd25b3a8d433b3dfbef3` |
| `HS/docs/CGFA_F1_RESEARCH_CAPABILITY_REGISTER_V01_VI.md` | 23.985 | `0c7fdeaf7f44db0cc3e7af18b03f120dd981919275b6412654b3ea0dd74bbaca` |

Đọc đến EOF qua Remote-MCP Core `task_read_file`, task `tsk_852cebed16222bd64d757fdc`, Machine-1, prefix project-relative `starfish_elip/reflection_starfish_ultra/`. SHA-256 tính lại từ UTF-8 trả về khớp digest toàn tệp do Core báo và pin đã khai báo. Định danh nguồn trong các bảng dưới đây dùng đường dẫn tương đối với `HS/`, trừ nơi ghi rõ workspace cha.

Kế thừa disposition `ACCEPTED_SCOPED_EXTERNAL_REFERENCE` của CGFA-F1:K18–K22 với exact commit `5e7ad85d41eaf48eb47c58d851cd25f1ce0a4f9b`, blob `78ab552c1f6687b2d2b8b5fb6582e32af82364d3`. Đã giải mã blob GitHub và tính lại SHA-256 `48261bbc5e8151a01e9202778238c53f5ce7d30fc532ac62b27068bf3fee73e5` trên 13.432 byte. Tại lúc kiểm tra, GitHub `main` ở `b1e0329ba11823d8f28167f2f9908c9086278937`; exact Knowledge Intake đi trước baseline đó một commit chứa một tệp bổ sung. Nhánh capability lấy Knowledge Intake làm parent để giữ nguyên acknowledgment và lineage. [Knowledge Intake tại exact commit](https://github.com/minhtri22/icc/blob/5e7ad85d41eaf48eb47c58d851cd25f1ce0a4f9b/docs/ICC_CGFA_F1_KNOWLEDGE_INTAKE_V01_VI.md) · [So sánh với baseline canonical](https://github.com/minhtri22/icc/compare/b1e0329ba11823d8f28167f2f9908c9086278937...5e7ad85d41eaf48eb47c58d851cd25f1ce0a4f9b)

## 2. ICC Research Capability Register — phụ lục tham chiếu ngoài

Mỗi dòng đăng ký một ID gốc ở cấp L1. Nhóm chức năng do ICC gán để tra cứu. Tên hàm trỏ tới module CGFA-1 được ghim ở §3. Các đề cử L2/L3 giữ ý nghĩa xem xét component/protocol trong tương lai, với qualification và ủy quyền riêng theo hợp đồng ICC lúc đó.

| ID nguồn | Nhóm chính | Disposition | Hợp đồng tham chiếu và giới hạn |
|---|---|---|---|
| CGFA-F1:RC01 | Mathematical primitives | `REGISTERED_REFERENCE` | **Orthogonal Procrustes** (`cgfa_numeric.centered/fit_pair`). FIT FP64 hữu hạn, cùng chiều và ghép cặp; SVD của cross-covariance trả về R, phổ, weak basis và các kiểm tra. M3 dùng s=1; họ O(d) cho phép reflection. Uniqueness cần giả thiết rank riêng; conditioning quyết định tính ổn định số. K01–K05, SR03–04. |
| CGFA-F1:RC02 | Mathematical primitives | `REGISTERED_REFERENCE` | **Positive-similarity least squares** (`fit_pair/metrics` M4). Scale s=t/a chỉ khi t,a>0, translation lấy từ FIT means; suy biến trả undefined. Áp map cố định lên EVAL; không chọn scale trên EVAL. K03/K09, SR05. |
| CGFA-F1:RC03 | Measurement tools | `REGISTERED_REFERENCE` | **Rank, spectrum, conditioning** (`centered/SvdBudget/rank_info`). Diagnostic FP64 tại các ngưỡng tương đối 1e−12, 1e−10, 1e−8 với lý do khi condition ratio vô định. Exact algebraic rank, class membership và injectivity của restriction cần căn cứ riêng. SR03. |
| CGFA-F1:RC04 | Measurement tools | `REGISTERED_REFERENCE` | **Weak-subspace sensitivity** (`fit_pair/metrics`). FIT weak directions, scale, EVAL đã trừ FIT mean và D>0 cho biên E_lo/E_hi của normalized SSE. Biên điều kiện theo họ perturbation đã khóa; confidence intervals, logit bounds và robustness của nonlinear map cần giả thiết khác. Design §6–7, SR07. |
| CGFA-F1:RC05 | Measurement tools | `REGISTERED_REFERENCE` | **Paired Gram và squared distances** (`eval_geometry`). Paired EVAL cùng chiều, scale khóa từ FIT, centering EVAL chỉ để mô tả. Trả discrepancy, mẫu số và trạng thái undefined; Gram dùng bộ nhớ O(n²). Phổ riêng không đủ để xác định paired geometry. K08–K10, SR08. |
| CGFA-F1:RC06 | Research protocols | `REGISTERED_REFERENCE` | **Group-aware FIT/EVAL** (`cgfa_inputs.load_inputs`). Kiểm roster, capture/index order và group disjointness; schema 320/320 rows và 128 groups mỗi panel gắn E2. Hai panel dùng chung cấu trúc template; lexical transfer không chứng nhận template holdout hoặc i.i.d. F1.0, SR02. |
| CGFA-F1:RC07 | Verification methods | `REGISTERED_REFERENCE` | **Matched null controls** (`signature/make_permutations`). 31 dịch vòng duy trì family/signature và phá FIT correspondence trong bốn strata, mỗi stratum 32 nhóm; EVAL giữ pairing gốc. Digest và roster gắn assay; các null làm đối chứng, không cung cấp p-value. SR06. |
| CGFA-F1:RC08 | Research protocols | `REGISTERED_REFERENCE` | **Directed layer-pair assay** (`matrices`, `cgfa_run.science_body`, `cgfa_numeric.h3`). Hai site, 72 cặp có hướng gồm self-pairs, 120 verdict off-diagonal theo map và bốn H3 summaries. H3 yêu cầu đủ 10 adjacent và 20 nonadjacent mỗi site/map; kết quả mô tả, robust unresolved trong E2. SR08–09. |
| CGFA-F1:RC09 | Research protocols | `REGISTERED_REFERENCE` | **Frozen-capture provenance và evidence reuse** (`pins/load_inputs/matrices`, Register §5). Native final-query FP32 cache và khóa row/site/layer/endpoint; donor dispatch là endpoint khác. Đăng ký hợp đồng và bằng chứng lịch sử cho frozen E2, chưa qualification thành benchmark ICC. F1.0, SR01–02, SR10. |
| CGFA-F1:RC10 | Verification methods | `REGISTERED_REFERENCE` | **Exact numerical replay** (`digest_rotation`, `environment`, `cgfa_replay.replay`). Kiểm source/input/backend/roster/order và null rotation digest trước khi chấm metric. Null R canonical ở dạng 318×318 little-endian FP64 C-order. Bằng chứng thuộc cùng solver và môi trường; thiếu exit code replay theo SR10. |
| CGFA-F1:RC11 | Verification methods | `REGISTERED_REFERENCE` | **Adjudication và synthetic QA** (`metrics/verdict/h3`, `enrich_undefined_reasons`, `cgfa_synthetic.fixture/case_fit/qa/probe`). Giữ mẫu số, validity masks, lý do undefined và complete comparator roster. Tách kiểm kỹ thuật khỏi absolute/gain/composite/H3, phân biệt FAIL, N/A và MISSING. Ngưỡng và fixture thuộc assay. SR03–09, historical synthetic QA và RA02 schema checks. |
| CGFA-F1:RC12 | Research protocols | `REGISTERED_REFERENCE` | **CPU-first bounded execution** (`cgfa_run.preflight/launch`, `cgfa_inputs.environment`, `SvdBudget`). Readiness, version/source pins, ngân sách SVD, output mới và receipt riêng. Wall/RSS/output/calls là phép đo đã quan sát; polling không bảo đảm giới hạn cứng cấp OS. Qualification về cost, portability và terminal observability thuộc workload tương lai. |

Phân loại chính gồm 2 mathematical primitives, 3 measurement tools, 3 verification methods và 4 research protocols. Các reference về geometry, error và rank phục vụ Geometric Equivalence và Identifiability theo đúng miền FIT/EVAL. Functional Equivalence, khả năng thay thế native và continuation cần evidence ở đúng endpoint và legal context. Các phép đo CPU lịch sử ghi nhận chi phí thực thi của assay. Learning, restricted accessibility và đóng góp của Computational Mechanism cần phép đo phù hợp với claim ICC.

## 3. Source pins và kết quả đọc lại

Các dòng sau đều được đọc qua Core đến EOF. SHA-256 được tính lại từ nội dung UTF-8 và đối chiếu với digest toàn tệp của Core và pin nguồn. Năm module khớp cả byte count lẫn SHA-256 trong `implementation_manifest.json`. Đọc tĩnh entry points và hợp đồng; không import hoặc chạy module.

| Nguồn tương đối với HS | SHA-256 |
|---|---|
| `runner/cgfa_f1_v02/cgfa_numeric.py` | `a83cfbf8c52d55cad60eeb3f6d5b139124963ed6e085e163e20de5813cc6fdf2` |
| `runner/cgfa_f1_v02/cgfa_inputs.py` | `2b9e335f50343d82dabc61d9098f6c575a3dedff832a2749020a18192cd07208` |
| `runner/cgfa_f1_v02/cgfa_synthetic.py` | `86136862262221b8c8cbc81301db314bb4a5a47623828ce09fc1dbecd3b27808` |
| `runner/cgfa_f1_v02/cgfa_run.py` | `e11508e8364911769eb00843f61c4d8074c92bd07a657bcbe61a4a0f93032754` |
| `runner/cgfa_f1_v02/cgfa_replay.py` | `afbfcb391ab69fcf411a1ba740fd905a1c0d1dae5ef1c170282fabaf3206e98b` |
| `docs/CGFA_F0_SCIENTIFIC_CLOSEOUT_AND_KNOWLEDGE_REGISTER_V01_VI.md` | `d48b72c9188f25274d62241968e440c4753be889901b1c6e2d72b30028e1815f` |
| `docs/CGFA_F1_FROZEN_CAPTURE_ELIGIBILITY_REPORT_V01_VI.md` | `152011482afd6c832af21591f673f3c4a763b20ac66c996e031872da89547275` |
| `docs/CGFA_F1_GEOMETRIC_ALIGNMENT_PRECODE_DESIGN_V02_VI.md` | `e586ed07b1b4578e5163c13b73ed6a3e7c4f28058f6f4c555a4a6aeced47b03a` |
| `docs/CGFA_F1_GEOMETRIC_ALIGNMENT_PRECODE_V02_FOCUSED_REVIEWER_B_VI.md` | `bebba6cb8ec64da5697a97edcbd16cdcfe56120e32419c5bd6d0e310f580b4d5` |
| `runner/cgfa_f1_v02/implementation_manifest.json` | `1860c841d069e1afc5560998ae90f9f822aa0070ae6c99284242bfc06b5bb09b` |
| `docs/CGFA_F1_RUNNER_READINESS_RECEIPT_V02.json` | `311ab7aa985761d9bbd995bcc2ef0b7d6ed906aa09c66046559d4cca18fe9fc3` |
| `docs/CGFA_F1_RUNNER_DISTINCT_ACCEPTANCE_V02.json` | `f24f0175011d27525c428232dccdadc952f06fb57ffb2ec806e862debe60b356` |
| `_evidents/CGFA_F1_GEOMETRIC_ALIGNMENT_RUN_V01/run_receipt.json` | `141b1c9569e1ac91333b92026e05a3652ab47d9b41486baf6f8b77e366f8e51f` |
| `_evidents/CGFA_F1_GEOMETRIC_ALIGNMENT_REPLAY_V01/replay_receipt.json` | `5e7890b1401a3d4aab7005fe14afc493ba1afc46b64d3a60910ddeae7cd5244e` |
| `docs/CGFA_F1_DISTINCT_SCIENTIFIC_ACCEPTANCE_V01.json` | `50f635ba4fbfa26ba1e79e95dd23963c16731039805fac36482b1044a3e97924` |
| `docs/CGFA_F1_SCIENTIFIC_CLOSEOUT_AND_KNOWLEDGE_REGISTER_V01_VI.md` | `fc994812db243cfc3df5ffc0225dd9ce7da1b9e5ba4eb11fd1dbf5f6b63f466d` |
| `docs/CGFA_F1_GEOMETRIC_ALIGNMENT_RESEARCH_CONTRACT_V01_VI.md` | `ec66fa696435f22bb12590a9d5715eed9719a7532ab62068fe4d17880e55c852` |
| `_evidents/CGFA_F1_GEOMETRIC_ALIGNMENT_RUN_V01/body_receipt.json` | `f95179b6dcfb7e5b66fa388091507ae9c990c1b72d5836a57fc9d5eaa4986558` |
| `_evidents/CGFA_F1_GEOMETRIC_ALIGNMENT_RUN_V01/verdicts.json` | `ea1d3e9ad6c123d3a5060887089ac7f512c69a81e46c8ea499e901ddca72dd94` |

## 4. Reusable evidence — phạm vi lịch sử

- **Native capture.** Register §5.1 và `cgfa_inputs.py` thống nhất bảy pin của workspace cha. Core báo digest khớp cho sáu nguồn chữ đã đọc phần đầu, gồm index, schedule, receipt, roster, execution manifest và runner lịch sử. Cache `patch_baseline_cache.npy` FP32 [640,6,2,318] được tham chiếu theo pin lịch sử `6d8a968781f74cb385ebabbdd3f4c096e6820bbd8e96fb054dcc11e1026f830c` và capture eligibility. Phạm vi là native final-query, MASK63, hai site và cohort/site/layer order đã khóa.
- **CGFA outputs.** Đối chiếu 13/13 mục size/digest của Register §5.2 với manifest trong `run_receipt.json`. Đọc đủ `body_receipt.json` và `verdicts.json`, đọc đầu `roster.json` và đối chiếu digest toàn tệp do Core báo. Roster khóa thứ tự record/null/group. `eval_residuals.npz` dùng row SSE, D_rows và validity mask. `spectra_maps.npz` giữ spectra, true maps và scale validity. Null digests và permutations có dtype/order riêng. Mảng nhị phân và output lớn còn lại được dẫn theo manifest đã nghiệm thu. Đối chiếu pin ở cấp manifest không phải phép tính lại hash từng payload. Giá trị masked hoặc undefined giữ nguyên ý nghĩa.
- **Distinct technical và scientific acceptance.** Runner v0.2 có `DISTINCT_RUNNER_ACCEPTANCE_PASS_SCOPED`; QA synthetic lịch sử 15 SVD kế thừa theo ba module giữ nguyên, RA02 có 12 schema checks. Biên nhận distinct scientific mang `science_accepted=true`, SR01–SR09 PASS, SR10 PASS SCOPED, 0 blocking scientific findings. Run/replay receipts lịch sử mang `science_accepted=false` theo trạng thái lúc phát hành.
- **Scientific verdict cho reuse.** 120/120 verdict off-diagonal absolute/composite `NO_SUPPORT_SCOPED`; gain 117 `UNRESOLVED`, 3 `NO_SUPPORT_SCOPED`; 4/4 H3 robust `UNRESOLVED`. Đây là bằng chứng trong frozen Reflection-E2 với A FIT/B EVAL, cùng site, họ M3/M4, roster và ngưỡng đã khóa. K18–K22 chứa diễn giải lịch sử đã tiếp nhận. Dùng làm case study, với mỗi suy luận giới hạn theo observation, support, map family và endpoint.
- **Replay và chi phí.** Run lịch sử có 2.316 SVD, 4.824 records, 1.543.680 slots, 0 model forwards, wall 197,281 s, peak RSS quan sát 190.316.544 B. Replay có 2.316 SVD, 2.232 null digest matches, 4.824 records, wall 191,804 s và peak RSS quan sát 184.008.704 B theo Register. Exit code replay `MISSING`; Reviewer B xếp `NON_BLOCKING_TERMINAL_OBSERVABILITY_LIMITATION`. Phạm vi reproducibility là cùng input, kernel, solver và môi trường. Các số đo gắn đúng workload, backend và cách giám sát lịch sử.

## 5. Disposition và vị trí công bố

- **Vị trí đăng ký ICC** `minhtri22/icc`, nhánh `icc-cgfa-f1-capability-intake-v01`, `docs/ICC_CGFA_F1_CAPABILITY_INTAKE_V01_VI.md`, §2. Một tài liệu mới trên exact Knowledge Intake parent. SHA-256 của chính acknowledgment được ghi trong biên nhận công bố sau khi đọc lại blob.
- **Tiếp nhận cấp reference** `CGFA-F1:RC01` đến `CGFA-F1:RC12`, 12/12 `REGISTERED_REFERENCE`. `ICC_QUALIFICATION=DEFERRED`; `ICC_TOOLKIT_IMPLEMENTATION=DEFERRED`; `ICC_EXPERIMENTAL_USE=DEFERRED`; `CANONICAL_MAIN_INCORPORATION=DEFERRED`. L2/L3 là ứng viên phụ thuộc domain, I/O, dtype, giả thiết số học, nguồn, readiness và quyền của ICC tại thời điểm sử dụng.
- **Phạm vi xác nhận** Acknowledgment phía ICC cho transfer capability. Đóng F1.5 phía CGFA cần publication và bộ acknowledgment phía nguồn theo Register §7. I-Q01–04 và KT-Q01–03 kế thừa trạng thái deferred của Knowledge Intake.
- **Thay đổi thực hiện** `roadmap_changed=false`, `source_changes=0`, `toolkit_changes=0`, `new_phases=0`, `new_experiments=0`, `new_forwards=0`, `new_svd=0`, `new_training=0`, `new_benchmarks=0`. Việc tiếp nhận chỉ dùng đọc tĩnh và công bố tài liệu.
