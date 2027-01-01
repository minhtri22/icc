# ICC F5 — X6 Prereg V01: Baseline thông thường công bằng, luật dừng khóa trước

Ngày 2027-01-01 (ICT). Owner duyệt [đề xuất X6](ICC_F5_X6_PROPOSAL_V01_VI.md): "Duyệt X6", ngân sách 12 CPU-giờ. Cấp độ: **exploration, chỉ DEV**. Không chạm TEST, không ghi lineage. Tài liệu này được commit trước khi đọc bất kỳ số đo DEV nào của X6.

## 1. Code

| Tệp | Vai trò |
|---|---|
| `e1/l2_models.py` | Thêm `T`, `GLA`, `RA` và lớp `Embed` (embedding học được hoặc cố định) |
| `e1/l2_run.py` | Thêm AdamW (`opt`, `wd`) và điểm đo trung gian (`eval_at`), lưu cùng dạng bằng chứng vào `step10000/`. Đường chạy của các cấu hình cũ không đổi |
| `e1/campaign_x6.py` | Hai giai đoạn, quy tắc chọn lr cho giai đoạn 2, ngân sách |
| `e1/summarize_x6.py` | Chấm lại bằng verifier cả hai điểm đo; phân xử dự đoán và luật dừng |
| `e1/qa_x6.py` | QA trước khóa |

## 2. Giữ nguyên từ L2

Benchmark L2 track H, tập DEV `L2-DEV-V01` (gồm tập hồi quy L1 DEV), ngưỡng L2-H, verifier `e1/l2_verify.py`, luồng TRAIN (D 1–3, K 3–5, danh tính TRAIN), BCE tại OUT cuối, batch 128, seed 1001/1002. Đối chiếu: RG h64 lr 1e-3 trên DEV (.995); không chạy lại.

## 3. Baseline

Công thức chung: AdamW, weight decay 0,01 trên mọi tham số, warmup 1.000 bước rồi cosine về 0 tại 20.000 bước, clip 1,0.

| Họ | Kiến trúc | Tham số được học (embedding học / cố định) |
|---|---|---|
| T | Transformer decoder pre-LN, RoPE, 4 lớp, d48, 4 head, ff 192, GELU | 115.249 / 116.353 |
| GLA | 2 lớp gated linear attention (dạng song song), d64, 4 head, cổng quên α_t và cổng ghi β_t (sigmoid), MLP 4d | 103.889 / 105.361 |
| RA | GRU(64) → attention softmax nhân quả (mỗi vị trí nhìn chính nó và các trạng thái GRU trước) → GRU(64) | 77.441 / 78.913 |

- **Embedding học được:** bảng theo token, kiểu thông thường.
- **Embedding cố định:** ma trận E ngẫu nhiên, sinh theo seed của run đúng như RG, cộng một phép chiếu tuyến tính dùng chung được học.

**Giai đoạn 1**, embedding học được: T lr {3e-4, 1e-3}; GLA và RA lr {1e-3, 3e-3}; 2 seed. Tổng 12 lượt.

**Giai đoạn 2**, embedding cố định: mỗi họ chạy ở lr có điểm tổng hợp trung bình 2 seed cao nhất ở 20k bước trong giai đoạn 1, dùng số đo của verifier. Hòa điểm thì lấy lr đứng trước trong danh sách. Chọn tự động trong `campaign_x6.py`, 2 seed mỗi họ, tổng 6 lượt.

**Điểm đo:** DEV ở 10k và 20k bước. Mốc 20k là mốc chính. Mốc 10k chỉ mô tả; ở đó lịch cosine mới đi được nửa đường.

## 4. Dự đoán

| Mã | Dự đoán |
|---|---|
| X6-a | Không cấu hình T nào đạt L2-H |
| X6-b | Không cấu hình GLA nào đạt L2-H |
| X6-c | Có cấu hình RA đạt L2-H |

"Đạt": cả 2 seed qua mọi ngưỡng L2-H ở 20k bước, verifier khớp và huấn luyện kết thúc hữu hạn. Áp dụng cho mọi cấu hình của họ ở cả hai giai đoạn.

## 5. Luật dừng (giữ nguyên đề xuất §5)

| Kết quả | Điều kiện | Bước tiếp theo |
|---|---|---|
| **A** | Có cấu hình giai đoạn 1 đạt | Confirm baseline tốt nhất trên TEST mới. Nếu PASS_SCOPED: **dừng nhánh kiến trúc ICC** |
| **B** | Không cấu hình giai đoạn 1 nào đạt; có cấu hình giai đoạn 2 đạt | Confirm baseline đó. Nếu PASS_SCOPED: **dừng nhánh kiến trúc ICC**, ghi tri thức về embedding cố định |
| **C** | Không cấu hình nào đạt | Confirm RG cùng baseline có điểm tổng hợp cao nhất trên TEST mới. Nếu RG PASS_SCOPED và baseline FAIL_SCOPED: đề xuất L3 |

- Confirmation nào cũng là hợp đồng riêng, cần Owner duyệt.
- Đạt ở 20k nhưng chưa đạt ở 10k vẫn là tương đương.
- Không thêm cấu hình, số bước hay baseline sau khi đọc DEV.

## 6. Ngân sách

Trần 12 CPU-giờ (tính theo tổng wall của các lượt). 6 tiến trình đơn luồng song song, trần 5.400 s mỗi lượt. Dừng khởi chạy lượt mới khi phần đã tiêu vượt trần trừ 5.400 s; lượt không chạy được ghi NOT_LAUNCHED.

## 7. QA trước khóa (công bố)

- **Nhân quả:** cả 6 biến thể (3 họ × 2 loại embedding) có thay đổi logit bằng đúng 0 tại mọi vị trí trước hoặc tại token bị sửa. Lỗi ở hàng attention đầu tiên của bản mẫu RA đã được sửa: mỗi vị trí nhìn cả chính nó.
- **Smoke:** chạy l2_run 60 bước trên tập QA riêng (seed `X6-QA-V01`, cùng cấu trúc với DEV), cả 3 họ. Verifier khớp ở cả điểm đo trung gian lẫn cuối. Sửa một logit thì verifier báo lỗi.
- **Chạy khô toàn bộ pipeline:** 18 lượt × 40 bước trên tập QA. Campaign, quy tắc chọn giai đoạn 2 và summarize chạy đúng; verifier khớp 18/18.
- **Học thuộc:** cả 6 biến thể học thuộc tập cố định 384 episode (1.000).
- **Chạy thử 1.500 bước** (luồng TRAIN seed 9001, lr 1e-3, warmup 200; chỉ D 1–3 và danh tính TRAIN; không đo D > 3 hay danh tính mới):

  | Biến thể | Độ chính xác trên episode mới, D 1 / 2 / 3 |
  |---|---|
  | RA, embedding học được | 1.000 / 1.000 / 1.000 |
  | RA, embedding cố định | .713 / .755 / .718 |
  | T (cả hai loại) | .70–.77 |
  | GLA (cả hai loại) | .72–.76 |

  Vì vậy, các dự đoán không mù với hành vi ở D ≤ 3: RA với embedding học được đã giải được phần TRAIN sau 1.500 bước. Chúng vẫn mù với D 4–8, parity sâu, danh tính mới và các cặp.

## 8. Lệch so với đề xuất (chi tiết hóa, công bố trước)

- Số tham số chính xác như §3.
- Weight decay áp cho mọi tham số.
- Attention của RA gồm cả vị trí hiện tại (dạng chuẩn).
- Mốc 10k nằm giữa lịch cosine.
