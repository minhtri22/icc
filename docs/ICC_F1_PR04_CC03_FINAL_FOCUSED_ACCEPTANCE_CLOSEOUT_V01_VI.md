# ICC F1 PR04 — Nghiệm thu tập trung cuối cùng và closeout V01

Ngày 2026-12-06. Phạm vi: Scientific Pilot B, exact candidate 65e33fe603e5bb30ff55aca71756a8da1b7b2190. Parent 4ec6c21a1f842a7126892f6d2228d1c1e0b5ce7c. Quyết định Owner hiện hành yêu cầu nghiệm thu và đóng PR04 nếu đạt, không cấp PR05 grant. Vai trò: nghiệm thu tích hợp có phạm vi, cùng lineage Author; không nhận là Distinct Reviewer B độc lập.

## 1. Phân xử
PR04-I01/I02/I03 PASS SCOPED trong phạm vi static và no-model fixtures. Dataset acceptance kế thừa; không redraw, không audit lại roster, không đọc private data. PR03/V04 frozen. PR04 CLOSED — SCOPED NO-MODEL ACCEPTANCE; PR05 PENDING EXACT OWNER GRANT — LOCKED; PR06/TEST LOCKED. Không có quyền acquisition, learner delivery, training, evaluation hoặc scientific claim.

## 2. Source và lineage
Research branch trước publication: 4c836df97ff1fbc352791038a9cd643759906084. Candidate ahead 3 / behind 0; chỉ thêm ba integration modules. Exact successor so với parent chỉ sửa pilot_acquisition.ps1 và pilot_learner.py; không sửa numerical modules.
- cc03/pilot_admission.py: a34248938f5b623583a5f6728bbb9f2e00f873e489a51bd36c8ba9b9c1466eec
- cc03/pilot_learner.py: 2d8e70a3b05a25a9923529200f2cd3460be448812a6ae323b673bfcaf7441720
- cc03/pilot_acquisition.ps1: 2029bf91073a3e3909c256931637a5f5d173359cae282cc53bdf65a43c3acf8c
Machine-1 kiểm tra lại các SHA-256 trên raw bytes của snapshot trong fixture, control.py/evidence.py khớp V04. Ba integration modules chưa đồng bộ vào working cc03; kiểm tra snapshot không phải readback local installation.

## 3. Bằng chứng Machine-1
Existing project prj_e41d10043c0e87d137ff9dcb; existing task tsk_94e53238c245a9076f934f19 được dùng làm đường thực thi kỹ thuật, không mở lại PR03 về khoa học. Python 3.12.10. Fixture ngoài source tại D:\WORK\RESEARCH\ICC\ICC_PR04_NO_MODEL_ACCEPTANCE_65e33fe.py.
Lượt đầu: rjob_4e59308dfaa648ed66500e3063ea2b47, event 6210, exit 1; fixture SHA-256 bbcad6f92d5da58e89faf4d030283408469e4a1a890f28f7c6188a8e4470ce01. Lỗi fixture cô lập chưa nạp hàm Need; sửa riêng fixture, không sửa candidate. Không phải scientific retry.
Lượt cuối: rjob_f096d9c6e0e894192d22ab86e2bd6058, node job job_57d563b955e01929c94386498359fbe2, terminal event 6214, exit 0, SUCCEEDED, stdout EOF, stderr rỗng.
Fixture SHA-256 31a67eebcd9c71513e3be1b433f74bc0a51be053ef9c6c1cdc4f3033965d0203.
Các dòng witness stdout:

```
PASS PINNED_PYTHON
PASS V04_control.py
PASS V04_evidence.py
PASS EXACT_cc03/pilot_admission.py
PASS EXACT_cc03/pilot_learner.py
PASS EXACT_cc03/pilot_acquisition.ps1
PASS SYNTAX_cc03/pilot_admission.py
PASS SYNTAX_cc03/pilot_learner.py
PASS DEFAULT_LIVE_DENIED
PASS TEST_LOCKED
PASS ALLOCATION
PASS DENY_BAD_preparation_charge_seconds
PASS DENY_BAD_acquisition_cap_seconds
PASS DENY_BAD_evaluation_reserve_seconds
PASS DENY_BAD_preparation_byte_charge
PASS DENY_BAD_acquisition_byte_cap
PASS DENY_BAD_evaluation_byte_reserve
PASS DENY_BAD_terminal_reserve_ns
PASS DENY_BAD_terminal_byte_reserve
PASS DENY_BAD_step_reserve_ns
PASS POWERSHELL_PARSER_COMMAND_AND_HIGHWATER
PASS PARSER_WITNESS
PASS SYNTHETIC_COMPLETE
PASS CLOSURE_COMPLETE
PASS DISPOSITIONS_COMPLETE
PASS SYNTHETIC_TIME
PASS CLOSURE_TIME
PASS DISPOSITIONS_TIME
PASS SYNTHETIC_BYTES
PASS CLOSURE_BYTES
PASS DISPOSITIONS_BYTES
PASS TAMPER_DENIED
PASS NO_MODEL_MODULES_IMPORTED
FINAL PASS NO_MODEL_ONLY; NO_PRIVATE_INPUT; TEST_LOCKED
```

## 4. Giới hạn kết luận
I01: verify_acquisition thực thi trên journal giả lập đầy đủ 6000 logical update records, sáu checkpoint giả lập và ba seed; xác nhận closure/stop/tamper. Không phải model initialization, numerical updates hoặc proof of learning. I02: PowerShell AST parser, phân giải hàm và phép đo high-water cô lập đã chạy; reservation timestamp và deadline kiểm tra tĩnh. I03: synthetic closure và terminal disposition đạt; ràng buộc postwrite witness và 15 giây terminal reserve kiểm tra tĩnh, không chạy full live controller. Không chứng minh runtime throughput, hard resource enforcement, full process tree, exact cumulative writes, full OS isolation, actual loaded library attestation hoặc same-worker FP flags. Những nghĩa vụ observation và terminal evidence của live acquisition chỉ phân xử sau thực thi hợp lệ. Không nhận định đây là independent acceptance hoặc full V02 qualification.

## 5. Allocation và bước tiếp theo
Giữ 1800 s / 256 MiB toàn assay: PR04 90 s / 4 MiB; PR05 1500 s / 192 MiB (learner 160 + control 32); PR06 210 s / 60 MiB. PR05 deadline 1460 s learner, readback 1480 s, overhead 5 s, terminal reserve 15 s; reserve 1 MiB. Per-unit 5 s là đề xuất prospective, không phải bound throughput đã đo; không tăng ngân sách, retry 0. Giữ 2 GiB RSS, 4 threads, 1 worker và 1 acquisition run. Scientific protocol V02, seed 17/42/91, 2000 updates mỗi seed, 576000 TRAIN logical forwards, 864 evaluation logical forwards. Cần exact Owner grant riêng và exact local integration readback trước PR05. Không mở TEST.
Reuse first — Adapt second — Build only what is missing.
