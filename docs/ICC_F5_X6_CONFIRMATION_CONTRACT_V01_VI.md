# ICC F5 — X6 Confirmation Contract V01 (RG so với RA)

Ngày 2027-01-01 (ICT). Owner duyệt: "Mở confirmation". Căn cứ: [prereg X6](ICC_F5_X6_PREREG_V01_VI.md) §5, kết quả C; [báo cáo exploration X6](ICC_F5_X6_EXPLORATION_REPORT_V01_VI.md); [hợp đồng confirmation L2](ICC_F5_L2_CONFIRMATION_CONTRACT_V01_VI.md). Hợp đồng được commit trước khi release TEST; sau release không sửa.

## 1. Câu hỏi

Trên một TEST niêm phong mới, RG có đạt L2-H trong khi baseline thông thường tốt nhất của X6 trượt không? Nếu có, lợi thế "binding với danh tính chưa từng thấy" của ICC được confirm so với một baseline công bằng. Nếu không, lợi thế đó chưa được confirm.

## 2. Cấu hình khóa (`e1/confirm_x6.py`)

Luật dừng C của prereg X6: confirm RG cùng baseline có điểm tổng hợp DEV cao nhất. Baseline đó là RA_fixed_lr0.003, điểm tổng hợp trung bình .833 (`rows["RA_fixed_lr0.003"]` trong `e1/results/x6_exploration_summary.json`).

| Nhánh | Mô hình | Huấn luyện | Điểm đo |
|---|---|---|---|
| RG | GRU h64, bộ nhớ Hebbian, cổng ghi được học, khóa tied cố định. Đúng cấu hình đã confirm ở L2 | Adam, lr 1e-3, 10.000 bước × 128, clip 1,0 | Cuối (10.000) |
| RA | GRU(64) → attention nhân quả → GRU(64), embedding ngẫu nhiên cố định + phép chiếu được học | AdamW (wd 0,01), lr 3e-3, warmup 1.000 bước rồi cosine, 20.000 bước × 128, clip 1,0 | 10.000 và cuối (20.000) |

- Track H, luồng TRAIN như L2. Seed 113 / 227 / 349. 2 nhánh × 3 seed = 6 mô hình.
- Cấu hình RA giữ nguyên công thức X6: gấp đôi số bước của RG và nhiều tham số được học hơn (78.913 so với 41.474). **RA có hai điểm đo và chỉ cần đạt ở một trong hai**, như cách X6 chấm. Cả hai điều này đều nghiêng về phía baseline.
- Không chạy nhánh nào khác trên TEST (T, GLA, RA embedding được học, RL…). Thêm nhánh là ngoài hợp đồng.

## 3. TEST

- Seed mới, SHA-256 `9e2d8466…6323` (`TEST_SEED_SHA256_BY_ROUND["X6C"]` trong `e1/bench.py`). Seed nằm ngoài git, tại `diagnostics/X6C_TEST_CUSTODY/`.
- Các tập L2 (`l2_bench.eval_sets("test", …, "X6C")`, cỡ TEST) và các tập hồi quy L1 (`bench.eval_sets("test", …, "X6C")`) đều rút từ seed niêm phong này. Danh tính mới lấy từ TEST_NEW_POOL (28–31), chưa từng dùng ở TRAIN hay DEV. Các episode TEST là mới; pool danh tính dùng chung với các vòng TEST trước, như mọi vòng từ E2.
- 1 lần release, 0 retry. TEST không ảnh hưởng tới huấn luyện, số bước hay việc chọn cấu hình.

## 4. Phân xử

- **Điểm đo đạt** khi đạt mọi ngưỡng của prereg L2 §4, chấm bằng verifier độc lập `e1/l2_verify.py`: id D1–3 ≥ .99 và D4–8 ≥ .95; newid và parity ≥ .95 ở mỗi D; ba loại cặp ≥ .95; longk K6 và K8 ≥ .95; mọi ngưỡng L1. Kết quả hòa tính là sai.
- **Seed PASS** khi huấn luyện kết thúc hữu hạn và có điểm đo đạt (RG: điểm cuối; RA: 10.000 hoặc cuối). Ngược lại là FAIL.
- **Seed INVALID** khi, ở bất kỳ điểm đo nào, có một trong các lỗi sau:
  - verifier không khớp với số đo đã báo;
  - nạp lại checkpoint không tái tạo đúng từng bit logits;
  - token trong bản ghi thô khác các tập dựng lại từ seed niêm phong;
  - cấu hình hoặc bước của điểm đo khác bản khóa;
  - buffer cố định (embedding E, khóa tied) bị thay đổi;
  - hợp đồng pool danh tính sai.
- **Seed UNRESOLVED** khi lượt chạy quá trần hoặc lỗi tiến trình.
- Gộp theo nhánh: INVALID > UNRESOLVED > FAIL_SCOPED > PASS_SCOPED.
- **H-X6C-RG:** RG PASS_SCOPED. **H-X6C-RA:** RA FAIL_SCOPED.

| RG | RA | Kết luận theo luật dừng |
|---|---|---|
| PASS_SCOPED | FAIL_SCOPED | Lợi thế binding danh tính mới được confirm so với baseline công bằng. Bước sau: đề xuất L3 |
| bất kỳ | PASS_SCOPED | Baseline thông thường đạt L2-H. **Dừng nhánh kiến trúc ICC** |
| FAIL_SCOPED | FAIL_SCOPED | Lợi thế của RG chưa được confirm; không đề xuất L3 |
| INVALID hoặc UNRESOLVED ở một nhánh | | UNRESOLVED, không kết luận |

- Kỳ vọng trước release, theo DEV: cả hai giả thuyết đều SUPPORTED. RA trên DEV trượt newid ở mọi D, .86–.89 so với ngưỡng .95. Rủi ro lớn nhất là một seed RA vượt .95; trên DEV chưa seed nào gần ngưỡng.

## 5. Ngân sách

- Mỗi (nhánh, seed) chạy một tiến trình đơn luồng, trần 2.400 s; 6 tiến trình song song. Tổng tối đa 4 CPU-giờ.
- Ước tính khoảng 1,1 CPU-giờ. Trên DEV, RA tốn 890 CPU-s; RG trong confirmation L2 tốn 250 CPU-s. Phần đánh giá trên tập TEST lớn gấp đôi DEV.

## 6. Dry-run (trước khóa, không chạm TEST)

- **Chốt chặn TEST:** với seed giả, `confirm_x6 run` từ chối trước khi tạo tệp hay thư mục nào; `l2_run` dùng cùng phép kiểm hash.
- **Run DEV đã huấn luyện đầy đủ, đổi tên vào khung phân xử:** lấy RG từ X5 và RA_fixed_lr0.003 từ X6.
  - RG cho PASS, composite .993 / .996.
  - RA cho FAIL ở cả hai điểm đo, newid D1 .85–.87.
  - Một RG chấm theo cấu hình khóa sai cho INVALID.
  - Khi mọi cấu hình đúng, luật dừng cho "lợi thế được confirm, đề xuất L3".
  - Nạp lại checkpoint tái tạo đúng từng bit logits ở mọi điểm đo.
- **Đường TEST dùng DEV thay chỗ, 400 bước, đủ 3 seed:** các trường hợp FAIL, INVALID (sửa một logit ở điểm đo 200 bước của RA) và UNRESOLVED (giả lập quá trần) đều được phân xử đúng. Các mô hình này chỉ để thử đường chạy và đã bị bỏ đi.
