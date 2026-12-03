# ICC — CGFA-1 Knowledge Intake v0.1

**Operation:** `ICC_CGFA_F1_KNOWLEDGE_INTAKE`  
**Ngày:** 2026-12-03.  
**Vai trò:** Author, nhánh nhận ICC; không phải distinct review mới.  
**Canonical ICC tham chiếu:** `b1e0329ba11823d8f28167f2f9908c9086278937`.  
**Trạng thái:** `RECEIVED_5_OF_5_SCOPED_EXTERNAL_KNOWLEDGE`; register supplement công bố trên nhánh riêng `icc-cgfa-f1-knowledge-intake-v01`; canonical main incorporation DEFERRED, không tự cấp quyền mở phase. `roadmap_changed=false`.

## 1. Acknowledgment và custody

Nhận hồ sơ `HS/docs/CGFA_F1_TRANSFER_TO_ICC_V01_VI.md` (8.209 bytes) từ chủ nhiệm. Tính SHA-256 trực tiếp trên tệp đính kèm: MATCH. Đọc cùng đường dẫn tại Machine-1 qua Core task `tsk_852cebed16222bd64d757fdc`, EOF/MATCH. Ba canonical parents đều đọc trực tiếp đến EOF và khớp SHA-256. Transfer Knowledge Register không đọc được trên Machine-1 tại đường dẫn dự kiến; thu hồi bản raw 7.546 bytes trong Library, tính SHA-256 trực tiếp MATCH với pin, đọc toàn văn. Không tuyên bố đã xác minh source-side publication của bản register tại Machine-1. Nguồn CGFA không bị sửa.

| Artifact tương đối với HS | SHA-256 | Custody |
|---|---|---|
| docs/CGFA_F1_TRANSFER_TO_ICC_V01_VI.md | 1bcc9a4c64b09e890dc8307ea8c5d2261b570b6b6c033732fabe0a98d5eddbcc | attachment raw + Machine-1 EOF/MATCH |
| docs/CGFA_F1_TRANSFER_KNOWLEDGE_REGISTER_V01_VI.md | 1611b5a9098d5dc259af8ecb2d10596bfc0d0792040dc1d5b3098b63002b1db6 | Library raw MATCH; Machine-1 read unavailable |
| docs/CGFA_F0_SCIENTIFIC_CLOSEOUT_AND_KNOWLEDGE_REGISTER_V01_VI.md | d48b72c9188f25274d62241968e440c4753be889901b1c6e2d72b30028e1815f | Machine-1 EOF/MATCH |
| docs/CGFA_F1_SCIENTIFIC_CLOSEOUT_AND_KNOWLEDGE_REGISTER_V01_VI.md | fc994812db243cfc3df5ffc0225dd9ce7da1b9e5ba4eb11fd1dbf5f6b63f466d | Machine-1 EOF/MATCH |
| docs/CGFA_F1_DISTINCT_SCIENTIFIC_ACCEPTANCE_V01.json | 50f635ba4fbfa26ba1e79e95dd23963c16731039805fac36482b1044a3e97924 | Machine-1 EOF/MATCH |

Các lượt Core sử dụng đường dẫn project-relative `starfish_elip/reflection_starfish_ultra/HS/docs/...`. F1.4 closeout ghi K18–K22 append-only và điều kiện publication/readback. Receipt distinct ghi `science_accepted=true`, `DISTINCT_SCIENTIFIC_ACCEPTANCE_PASS_SCOPED`, SR01–09 PASS, SR10 PASS_SCOPED, 0 blocking findings; căn cứ là báo cáo Reviewer B do chủ nhiệm cung cấp, Author transcription/publication. Historical receipts giữ false, không hồi tố. Việc đọc lại xác nhận exact source documents và nội dung verdict; không tái kiểm toán raw evidence hoặc tự thực hiện review độc lập.

ICC baseline được đọc trực tiếp tại exact commit trên: F0.1 blob 9abdb0873f41ef19d9f02e1c37925a1e163ee307; F0.2 bece94c4f49d00d34e4fcbd47485ba9cddd9f647; F0.3 99e12c65b5ea4958d4b30c21a63b375cd6ab2388; F0.4 9ad652c4004bd0d84ec89bb804469367b077077c; F0.5 841e2c5dd85aef3d68c830c7b036b6aa25348fc6; C-KTR v0.1r1 ca9dde4c210b69ef750b39354a35cf803458d8f5. Không sửa 215 mục K/IF/CM/LF/DC hoặc KT01–12 đã đóng. Dùng namespace CGFA-F1:K18–K22 để tránh trùng ICC K18.

## 2. Hợp đồng nguồn — bảo toàn phạm vi

Frozen Reflection-E2 pre-SFT, d=318, 640 native final-query observations; A FIT/B EVAL mỗi panel 320 dòng/128 nhóm, lexical pools riêng, chung template/filler structure. BLOCK_OUTPUT và MEMORY_READ xét riêng; mỗi site 36 directed pairs (6 self, 10 adjacent, 20 nonadjacent); 120 off-diagonal map/site/direction combinations cho M3/M4. M3 orthogonal Procrustes có thể phản xạ, M4 positive similarity; mean/rotation/scale fit trên FIT và cố định trên EVAL. 31 null phá FIT correspondence theo signature đã khóa, không phải p-value. Absolute support nếu E_hi và Gram ≤0,10−ε, no support nếu E_lo hoặc Gram >0,10+ε khi các đại lượng cần thiết defined. Gain support nếu lower ≥0,05+ε, no support nếu upper <0,05−ε; ε=10⁻⁸. Composite là conjunction. Weak-subspace family sensitivity intervals không phải confidence intervals hoặc cận mọi perturbation.

## 3. External scoped Knowledge Register — 5/5

| ID nguồn | Loại và nội dung tiếp nhận | Mapping ICC (liên hệ, không thay thế verdict canonical) | Giới hạn |
|---|---|---|---|
| CGFA-F1:K18 | E-FROZEN / NEGATIVE_SCOPED: 120/120 offdiag M3/M4 absolute và composite NO_SUPPORT_SCOPED; H1 và H2 mỗi 60/60. | CM07/38/40; IF36; LF31/34; KT09. | Không bác mọi affine/nonlinear/subspace map; không chứng minh thiếu semantics, native use, causal function hoặc lỗi kiến trúc. Không phủ định scoped causal transfer trong Six-Layer Functional Atlas. |
| CGFA-F1:K19 | E-FROZEN / MIXED: 117 gain UNRESOLVED, 3 NO_SUPPORT_SCOPED, 0 gain supported; M3 57/3, M4 60/0. Upper âm BLOCK_OUTPUT M3 L5→L1 −0,036109, L6→L1 −1,372119, L6→L2 −0,040117. | IF06/07/08/14/16; LF16/17/21/25; DC44/45; KT01/03/09. | Không đổi 117 unresolved thành no gain; không suy scale vô ích; composite không thay gain. Không suy readout/learning cost từ geometric gain. |
| CGFA-F1:K20 | E-FROZEN / IDENTIFICATION_LIMIT: 120/120 REPRESENTATIVE_ONLY theo tiêu chuẩn numerical identification. | ICC K11/K18, IF17/40; CM17/38/47; LF21/39; DC44; KT02/09/12. | Không chứng minh exact algebraic rank deficiency mọi cặp, không suy full-space map duy nhất hoặc thiếu functional subspace. Sensitivity family không phải CI. |
| CGFA-F1:K21 | E-FROZEN / DESCRIPTIVE + UNRESOLVED: nominal ADJACENT_BETTER 4/4, robust UNRESOLVED 4/4. | K07/K14/K18; IF21/22/30/48; CM25/28/36/37; LF33/35/36; KT09/10/11. | Không suy nhân quả theo độ sâu, robust law, population hoặc an toàn skip/composition. |
| CGFA-F1:K22 | E-QA / REPRODUCIBILITY_SCOPED của numerical evidence: replay 2.316 SVD, 2.232 null digest matches, 4.824 records, 1.543.680 residual slots đối chiếu; SR01–09 PASS, SR10 PASS SCOPED. | KT12; LF39, CM47, DC01/50 (liên hệ ranh giới bằng chứng). | Cùng code/data/environment, không independent algorithm/dataset replication. Replay actual exit code MISSING, non-blocking theo Reviewer B; không gán 0. |

Tất cả năm ID được ACCEPTED_SCOPED_EXTERNAL_REFERENCE, không phải năm định lý ICC mới. Đối chiếu trực tiếp bảng K18–K22 canonical F1.4, transfer register và acceptance JSON: các count chính và verdict tương ứng. Các giá trị upper, Δ và residual detail được dẫn theo transfer artifacts; không tái tính từ raw arrays.

| Site/map | Δ nominal | Δ_L | Δ_U |
|---|---:|---:|---:|
| BLOCK_OUTPUT M3 | 0,976889 | 0,027786 | 2,192644 |
| BLOCK_OUTPUT M4 | 0,146226 | −0,214050 | 0,520305 |
| MEMORY_READ M3 | 0,127113 | −0,710821 | 1,033242 |
| MEMORY_READ M4 | 0,055795 | −0,632188 | 0,762013 |

Δ = mean E(nonadjacent) − mean E(adjacent). Lower cao nhất 0,027786 <0,05+ε. M4 mean E thấp hơn M3 ở mọi khoảng cách/site là mô tả, không chứng minh robust gain. Không suy rộng ngoài cùng template, panel, site, map family và frozen checkpoint.

## 4. Hệ quả lý thuyết có điều kiện — bốn trục ICC

### 4.1 Geometric Equivalence

CGFA-0 K08/K09: trên paired points cùng số chiều, exact centered Gram equality (hoặc theo s² với s>0 cố định) tương đương existence của orthogonal alignment (hoặc positive similarity tương ứng). K10: spectrum equality riêng không đủ. K04/K05: rank cross-covariance quyết định uniqueness trong bài toán orthogonal LS đã khai báo; n≥d+1 chỉ cần, không đủ. K18–20 là case study finite approximation/transfer/identification, không chứng minh các định lý đó cho mọi neural map. ICC CM07/38/40, LF31, DC44/45, KT09: tách existence, fit error, EVAL generalization, numerical identifiability; chỉ dùng metric và ngưỡng có domain xác định. Không gán functional error từ geometric error.

### 4.2 Functional Equivalence

CGFA-0 K11: với bijections A,B hợp lệ, F_hat=B∘F∘A⁻¹, g_hat=g∘B⁻¹ bảo toàn declared computation/readout khi đổi đồng bộ; fixed native readout không tự có biến đổi đó. K14/K15: finite fiber sufficiency và geometry/semantics là các nghĩa vụ khác. K16: output bound ≤L_c·representation error chỉ khi intervention/context hợp lệ và L_c có căn cứ; logit infinity error nghiêm ngặt nhỏ hơn nửa positive top-1 gap bảo toàn unique top-1. Chưa có cận E2 được xác minh trong F0; K18 không xác lập causal failure. ICC IF18/30/36/40/47, CM07/39, LF33/34, KT09: phân biệt paired geometry, conjugated observable function, native substitution và future behavior; claim functional cần evidence đúng endpoint.

### 4.3 Identifiability

CGFA-0 K04–07: finite restriction injectivity cần để nhận diện mọi hàm trong class; nhận diện một ứng viên đòi singleton fiber; membership cần căn cứ độc lập. Exact affine fit đồng nhất trên affine span không suy đồng nhất ngoài support. Full algebraic rank và numerical identification là khác nhau. CGFA-F1:K20 chứng nhận REPRESENTATIVE_ONLY theo tiêu chuẩn nguồn, không phải định lý universal non-identifiability. ICC K11/K18, IF17, CM17/38/47, LF21/39, DC44, KT02/09/12: khai báo class, observation, support, uncertainty và off-support claims; nếu có nhiều maps tương đương trên observation, không suy unique mechanism.

### 4.4 Computational Mechanism

CGFA-0 K12: deterministic processing của full legal input không tăng source mutual information dưới Markov contract; bổ sung context cần tính vào input đầy đủ. K13: nonlinear bijection có thể đổi restricted accessibility, affine invertible giữ expressiveness của unrestricted affine readout; fixed native readout có thể khác. K17: composition bound có điều kiện e_chain≤L·e_ij+e_jk; direct-vs-chain cộng e_ik. Continuation equivalence theo observable trên mọi legal future input của domain chung; fiber condition chỉ cho unrestricted factorization, không suy native implementability. CGFA-F1:K19/K21 không đo learning/access cost hoặc native composition. ICC IF06–08/11/14/16/21/22/48, CM28/36/37/39/40, LF17/18/31/33/35, DC01/31/44/45/50, KT01/09/10: tách information preservation, accessible class, native use, learned transition, continuation và cost. Layer proximity không phải cơ sở đủ cho mechanism hoặc skip.

### 4.5 Transfer implications

KT-I01 (tách geometry/access/native effect/continuation), KT-I02 (không dùng representative fit làm unique transition law), KT-I03 (không dùng proximity làm proxy functional substitution): ACCEPTED_CONDITIONAL_METHOD_REFERENCE. Không tái định danh thành KT mới trong register C-KTR. CGFA-F0 K01–K17/N01–N06 dùng làm tham chiếu theo giả thiết; không sửa hoặc nhập lại toàn bộ theorem register.

## 5. Deferred — không mở research

| ID nguồn | Câu hỏi | ICC liên hệ | Disposition |
|---|---|---|---|
| I-Q01 | Phân loại geometry/observable/native/future equivalence theo domain | U-KT04, IF30, CM38, LF33 | DEFERRED |
| I-Q02 | Observation/restriction đủ để định danh mechanism/interface | U-KT01/03, K18, LF39 | DEFERRED |
| I-Q03 | Đo cost readout/learning khi representation đổi mà không thêm Shannon information | U-KT01/03, DC01/31/44 | DEFERRED |
| I-Q04 | Điều kiện đủ cho composition/continuation trên miền hợp lệ | U-KT04, IF21–22, CM28/36 | DEFERRED |

Các KT-Q01–03 của transfer register cũng DEFERRED (không mở nghiên cứu trùng): accessibility/native effect, task/context equivalence, interface/functional-subspace identification. Không chọn assay, architecture, primitive, memory hoặc optimizer.

## 6. Acknowledgment và settlement

- Recipient: ICC; branch publication: `icc-cgfa-f1-knowledge-intake-v01`; register supplement location: `docs/ICC_CGFA_F1_KNOWLEDGE_INTAKE_V01_VI.md`.
- Received artifact SHA-256: `1bcc9a4c64b09e890dc8307ea8c5d2261b570b6b6c033732fabe0a98d5eddbcc`.
- Received source IDs: CGFA-F1:K18, K19, K20, K21, K22; ACCEPTED_SCOPED_EXTERNAL_REFERENCE 5/5. KT-I01–03 conditional method reference; I-Q01–04 và KT-Q01–03 deferred. Không thêm theorem IDs vào 215 baseline.
- Integration: external knowledge supplement hoàn chỉnh, công bố nhánh riêng; canonical main incorporation DEFERRED để không thay đổi baseline/phase hiện hành khi chưa có ủy quyền exact publication. Không đồng bộ working tree Machine-1 trong lượt này. Source register raw bytes verified qua Library, source-side Machine-1 register publication chưa verified.
- `roadmap_changed=false`; `new_scientific_execution=false`; model forwards 0, SVD 0, training 0, benchmark 0, TEST 0. Không đổi phase hiện tại hoặc C-KTR closed; không mở CGFA phase/E3 hay ICC phase. Không sửa source workspace, 215 canonical IDs và KT01–KT12.

**Verdict:** `ICC_CGFA_F1_INTAKE_ACCEPTED_SCOPED` — `EXTERNAL_KNOWLEDGE_SUPPLEMENT_READY` — `RESEARCH_QUESTIONS_DEFERRED` — `CANONICAL_MAIN_INCORPORATION_DEFERRED`.

**Remember — Route — Compose — Learn — Think.**
