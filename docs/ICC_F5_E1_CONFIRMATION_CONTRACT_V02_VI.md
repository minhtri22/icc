# ICC F5 — E1 Confirmation Contract V02

Ngày 2026-12-19 (ICT). Thay §6 của [prereg V01](ICC_F5_E1_BINDING_SYMBOL_RANDOMIZATION_PREREG_V01_VI.md) ở các điểm ghi dưới đây; các điều khoản khác giữ nguyên. Cấu hình được chọn theo quy tắc [prereg V02](ICC_F5_E1_EXPLORATION_PREREG_V02_VI.md) §5, dựa trên [báo cáo V02](ICC_F5_E1_EXPLORATION_REPORT_V02_VI.md). Ngưỡng, seed và dữ liệu TEST **không đổi** so với V01. Trạng thái: **khóa; Owner release TEST ngày 2026-12-19 với FP32, trần 2 CPU-giờ (§3a)**.

## 1. Run

Seed 113, 227, 349. Batch 128. Adam, không weight decay, clip 1.0. Đánh giá TEST ở bước 0 và bước cuối.

| Ứng viên | Cấu hình | Bước |
|---|---|---:|
| C0 | Transformer 2 lớp, nope, lr 1e-3 | 3.000 |
| C1 | GRU 128, lr 3e-3 | 20.000 |
| C2 | ICC-Bind, tied (W_q=W_k) + freeze_id, lr 1e-2 | 3.000 |

Tổng 9 run, 1 lần release TEST, 0 retry. Lệnh chạy: `python -B -m e1.confirm run <root_mới> <test_seed_file> <dtype> <cap_giờ>`. Root phải mới tinh; driver từ chối dùng lại root đã có.

## 2. Ngưỡng (giữ nguyên như V01)

**Seed PASS** khi đạt đồng thời:
- ID ≥ .99;
- NEWID ≥ .95;
- LONGK K6 ≥ .95 và K8 ≥ .95;
- mỗi loại cặp IRR/SER/RELABEL/SEL/SWAP đúng cả hai đầu ≥ .95;
- độ chính xác ID trên TEST ở bước 0 < .90 (acquisition).

Metric phân xử lấy từ **verifier độc lập** (`e1/verify.py`: oracle parse tên token, chấm từ raw logits); runner và verifier phải khớp, nếu không thì INVALID.

**Gộp theo ứng viên** (thứ tự ưu tiên như MI01 R02): INVALID > UNRESOLVED (thiếu run hoặc run dừng sớm; seed đầy đủ bị FAIL vẫn được báo cáo) > FAIL_SCOPED (có seed FAIL) > PASS_SCOPED (3/3 seed PASS).

**Giả thuyết:**
- H-E1a: C0 PASS_SCOPED.
- H-E1b: C2 PASS_SCOPED.
- H-E1c: NEWID của C1 < .95 ở cả ba seed; thiếu seed thì UNRESOLVED.

Bộ phân xử `e1/confirm.py adjudicate` đã tự kiểm thử trên cây giả lập dựng từ evidence DEV, gồm đối chứng dương, đối chứng âm và trường hợp TIMEOUT → UNRESOLVED.

## 3. Ngân sách và precision — CẦN OWNER QUYẾT

Chi phí đo trên một luồng (s/bước): C0 .043 (FP32) / .067 (FP64); C1 .058 / .135; C2 .017 / .013.

| Phương án | Ước tính | So với trần đã duyệt (2 CPU-giờ) |
|---|---:|---|
| FP64, giữ đúng phương pháp đã duyệt | ≈ 2,7 CPU-giờ (C1 ≈ 45 phút/run) | **vượt**; cần nâng trần lên 3 CPU-giờ |
| FP32 | ≈ 1,4 CPU-giờ | trong trần |

Author đề xuất **FP64 với trần 3 CPU-giờ**: giữ nguyên precision đã duyệt; phần tăng thêm là 1 CPU-giờ. Trần từng run: C0 20 phút, C1 70 phút, C2 10 phút. RSS ≤ 4 GiB. Tối đa 4 run song song, mỗi run 1 luồng. Nếu Owner chọn FP32, trần giữ 2 CPU-giờ. Hai phương án dùng cùng code và cùng tiêu chí.

## 3a. Quyết định Owner (2026-12-19)

Owner chọn **FP32, trần tổng 2 CPU-giờ** và release TEST cho 9 run ở §1. Trần từng run cho FP32 (đặt trước khi chạy, từ thời gian đo ở V01/V02): C0 900 s, C1 2100 s, C2 300 s; tổng 7200 s nên không run nào bị chặn vì ngân sách. Ngưỡng, seed, cấu hình không đổi. Precision FP32 là giới hạn phạm vi đã công bố của kết quả.

## 3b. Quyết định Owner — hoàn tất roster (2026-12-19)

Sau khi 3 run bị NOT_LAUNCHED_BUDGET ([báo cáo](ICC_F5_E1_CONFIRMATION_REPORT_V02_VI.md)), Owner duyệt "Chạy nốt 3 run". Chạy đúng một lần C0 s227, C0 s349, C2 s227, giữ nguyên cấu hình, seed, FP32 và code. Ghi vào cùng root; không chạm các run đã hoàn tất. Trần bổ sung 0,6 CPU-giờ (C0 900 s, C2 300 s). Lệnh: `python -B -m e1.confirm complete <root> <test_seed_file> 0.6`. Ledger gốc được giữ lại thành `ledger_initial.json`.

## 4. Sau khi chạy

1. Chạy verifier và adjudication.
2. Author tự QA theo AGENTS.md (2026-12-14), dựa trên raw evidence.
3. Kết quả confirmation ghi vào lineage (PASS/FAIL/UNRESOLVED đúng phạm vi S0/L1).
4. Không retry, không đổi cấu hình sau khi đã thấy TEST.
