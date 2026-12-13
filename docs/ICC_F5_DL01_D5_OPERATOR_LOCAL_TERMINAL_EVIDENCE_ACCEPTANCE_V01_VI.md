# ICC F5 DL01 D5 — Nghiệm thu bằng chứng terminal operator-local V01

Ngày: 2026-12-13. Operation: ICC_F5_DL01_D5_OPERATOR_LOCAL_TERMINAL_EVIDENCE_ADJUDICATION. Parent CP84. Phạm vi: Author retrospective scientific evidence adjudication, không phải chứng nhận toàn bộ execution contract, không có distinct reviewer attestation. ACCEPTED_SCOPED_WITH_DISCLOSED_LIMITATIONS.

## 1. Provenance và tính toàn vẹn

- [Thiết kế và evaluator đã khóa](https://github.com/minhtri22/icc/commit/0ad6b345889ae13ff8c48184755eabc8b064353c); evaluator SHA-256 a553f692e0fc8dacc4a55cc63704457ffb331d6879d7eb203644b97b51e7cd13.
- [Qualification Q01–Q04 PASS](https://github.com/minhtri22/icc/commit/9574fdb35785cf0865f491908da7245863bd87bb); log SHA-256 12bab6b9fc3f18797bfb45f023d0644521d6bfbe1b8c08ea30888d6b1565fb91.
- [Exact operator launcher](https://github.com/minhtri22/icc/commit/7acdf644f95b65171071268875791e7205eca06d); SHA-256 c8bc0a001c067696e0989a2e134410dfc4d38afdf8d1f356996b2722345bab82.
- Machine-1, diagnostics/ICC_F5_DL01_D5_GRADIENT_ALIGNMENT_OPERATOR_V01/; Owner đã xác nhận one-shot bằng marker OWNER_ADMIT_ICC_D5_GRADIENT_ALIGNMENT_V01. Marker SHA-256 c8c5eb07774385e0895233e72bd55706d5dd51e43b5ea2089763ff1915e943a1.
- evidence/intent.json SHA-256 30a5b8b2608ece897401bdc2c9e417154a6826b9b9902755fc3371001e29d5c8; evidence/terminal.json SHA-256 3fe6e9a960ec761687abb05a86293536a1bbc36b99b9ab2e51008d6dec47abe9; monitor.json SHA-256 3492b10980a2490bdab17524660d19269ebdef54a985b30f7bdabaf6c484eab1; stdout.log SHA-256 a9c4c3ce5877a439124081528a266ea9af821653bce084ddd1328c3a742c6158 (16 records); stderr.log 0 bytes.
- Native Core readback đầy đủ 15/15 result members ở bước nghiệm thu trước, hash khớp terminal, weight/panel binding khớp intent. Đã tái tính từ raw vector bằng JavaScript độc lập với NumPy implementation: 121275 scalar values thuộc 7 vectors x 1155 parameters x 15 models; 315/315 global/block dot, norm, RMS, cosine comparisons; 945/945 component dots; L=(B+G+E)/2 parity. Không gọi lại model. Teacher-logit exact parity 0 và post-run 18 weight/panel seals PASS do evaluator báo cáo; không chạy lại forward để xác minh. Current-turn terminal, intent, monitor, Owner marker, stdout được đọc lại qua Ordinary Native Core, khớp hash/contract. Không có Research Adapter.

## 2. Phân xử giới hạn outer terminal

Inner terminal COMPLETE, 15 distinct frozen checkpoints, 18 historical members (3 paired initial aliases), raw_gradient_qa=PASS, postrun_seals=PASS, inner elapsed 1.3900000000139698 s. 7680 forward rows, 161280 recurrent transitions, 15360 head rows; 90 backward sweeps, 967680 recurrent transitions, 92160 head rows; optimizer updates 0, new TEST rows 0, retries 0. Exact budgets reached, không chạy thêm.

Outer monitor gốc NOT_ACCEPTED: failure SCIENTIFIC_LAUNCHER_EXIT_CODE: (blank), exit_code null. PowerShell transcript còn có lỗi finally được thực thi như một lệnh độc lập sau try/catch. Không xác định nguyên nhân kỹ thuật chính xác của exit-code retrieval. 13 samples, peak threads 4, peak RSS 39337984 bytes, peak evidence 2522438 bytes, recorded elapsed 1.9175193 s (không clean-stop stopwatch). Không có mẫu vượt trần; không có bằng chứng hard cap hay complete time coverage. BLAS 1 ghi tại intent. Không sửa monitor, không suy đoán exit_code=0, không tuyên bố execution-contract PASS hoặc miễn trừ runtime retroactively. One-shot consumed, no retry.

Căn cứ AGENTS.md Minimum Sufficient Assurance / Infrastructure Is Not Science: chấp nhận các mệnh đề chẩn đoán giới hạn về vector evidence đã bảo toàn. Không sử dụng lỗi hạ tầng làm scientific verdict. Đây không phải xác nhận capability confirmatory trên holdout mới, cũng không phải độc lập reviewer attestation; Author self-QA bằng phương pháp số học riêng.

## 3. Kết quả khoa học

Global cosine (Operand / centered Operator / Role-order), làm tròn:
| Checkpoint | Operand | Operator | Role-order |
|---|---:|---:|---:|
| L113-0 | -0.129478 | -0.049011 | 0.038687 |
| L227-0 | 0.205610 | 0.317247 | 0.094562 |
| L349-0 | -0.331109 | 0.119472 | -0.064678 |
| L113-304 | -0.514091 | -0.243428 | -0.259831 |
| M113-304 | 0.989444 | 0.985852 | -0.133399 |
| L227-304 | -0.624130 | -0.659099 | -0.577387 |
| M227-304 | 0.832311 | 0.859695 | 0.027163 |
| L349-304 | 0.539847 | -0.433720 | -0.745728 |
| M349-304 | 0.434965 | 0.488038 | 0.041526 |
| L113-608 | -0.390884 | -0.669673 | 0.351535 |
| M113-608 | 0.926395 | 0.720034 | -0.198801 |
| L227-608 | 0.104756 | 0.193845 | 0.403395 |
| M227-608 | 0.566464 | 0.382734 | 0.193779 |
| L349-608 | 0.145823 | -0.045431 | 0.547102 |
| M349-608 | 0.689156 | 0.775282 | 0.595660 |

45 global comparisons: 28 positive dot, 17 negative dot; theo vùng mô tả abs(cosine)<=0.1 có 24 aligned, 14 opposed, 7 near-orthogonal. Các cặp/trạng thái liên quan, không giả định IID. Mọi comparison dùng Local TRAIN objective trên cùng 512 rows; không phải mixed-task historical gradient của Joint. Không đổi ngưỡng sau kết quả.

| ID | Disposition | Claim and boundary |
|---|---|---|
| DL01-D5-K01 | PASS_SCOPED | Tín hiệu chức năng tồn tại: 12/12 Joint operand/centered-operator global cosines >0.1 tại update304/608, ba seed. Local-only midpoint chỉ 1/9 cosine >0.1 và 8/9 < -0.1 trên cả ba objectives. Đây là local Euclidean gradient, không phải actual Adam direction hoặc bằng chứng mixed training là nguyên nhân. |
| DL01-D5-K02 | PASS_SCOPED | Độ nhạy khác biệt: final operand norm Local 0.00805839–0.015934, Joint 0.628555–0.784711; min M/max L xấp xỉ 39.45. Final operand dot Joint 0.152943–0.344802; max positive Local 0.00014024, min M/max positive L xấp xỉ 1091. Không suy ra bottleneck truyền tín hiệu chỉ từ norm, không đổi tham số hóa. |
| DL01-D5-K03 | PASS_SCOPED | Local gradient conflict không chỉ do EOS: cả 3 Local midpoint có B dot âm với role-order. Trong 45 global comparisons không có trường hợp B dot dương nhưng tổng (B+G+E)/2 dot âm. EOS có thể hỗ trợ hoặc làm tăng đối kháng đã tồn tại; không loại trừ tác động EOS ở thời điểm khác, từng batch/block hay optimizer dynamics. Không xem tỷ trọng giảm loss là tỷ trọng gradient. |
| DL01-D5-K04 | PASS_SCOPED | Role-order paired binary correctness final 0/192 ở mỗi regime (0/384 tổng); operand L10/960, M116/960. Final Local role-order cosine đều >0.1; Joint operand/centered operator cosines đều >0.1 nhưng D4 final competence vẫn FAIL. Sự đồng hướng cục bộ không bảo đảm tích lũy competence. Role-order swap là subset diagnostic trên historical TRAIN, không thay cho D4 L_role TEST, không xác lập internal role-selection mechanism. |
| DL01-D5-K05 | UNRESOLVED | Chưa phân xử duy nhất nguyên nhân giữa độ nhạy/routing, native representation, mục tiêu pointwise và actual Adam/multi-step dynamics. Routing norms nhỏ nhưng phụ thuộc tham số hóa; recurrent encoder đóng góp phần lớn positive dot ở Joint operand/operator. Không có causal intervention, không xác định actual optimizer direction, không chọn architecture. |

D5 read-only preceding localization: mean Local CE at step304 = 0.3398437821 (arithmetic correction to prior displayed approximation if needed); not a new finding. D5 current results narrow mechanism question but do not establish universal inability or support removal of EOS. Preserve D4 H-L/H-J FAIL, all 60 historical entries.

## 4. Settlement and boundary

Scientific evidence ACCEPTED_SCOPED_WITH_DISCLOSED_LIMITATIONS. D5 closed for this bounded assay, not full scientific research question; full runtime acceptance not established. Five scientific IDs only; no infrastructure/governance record in lineage. 0 new model calls in adjudication, 0 source/model/learning rule change, no retry. No new TRAIN/TEST, no architecture change, no additional execution authorized. F5 OPEN. F0–F4 historical closures preserved, F6/F7 unopened.
