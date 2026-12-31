# ICC F5 — X4 Confirmation Contract V01

Ngày 2026-12-31 (ICT). Owner duyệt: "Confirm X4 trước". Căn cứ: [prereg X4](ICC_F5_X4_PREREG_V01_VI.md), [báo cáo exploration X4](ICC_F5_X4_EXPLORATION_REPORT_V01_VI.md). Hợp đồng được commit trước release; sau release không sửa.

## 1. Cấu hình khóa (`e1/confirm_x4.py`)

Hai nhánh của prereg X4, mỗi điều kiện một cấu hình có điểm tổng hợp DEV cao nhất. Seed 113/227/349, 10.000 bước × 128.

| Điều kiện (c, r) | B_sel: p, lr | B_all: p, lr |
|---|---|---|
| Gốc (1, 0) | 8, 3e-3 | 8, 1e-3 |
| 4 mã (4, 0) | 32, 1e-3 | 32, 3e-3 |
| 8 mã (8, 0) | 8, 1e-3 | 32, 1e-3 |
| 4 token nhiễu (1, 4) | 8, 3e-3 | 8, 1e-3 |
| 6 token nhiễu (1, 6) | 8, 1e-2 | 8, 1e-2 |
| 8 token nhiễu (1, 8) | 8, 1e-3 | 8, 1e-2 |

- 2 nhánh × 6 điều kiện × 3 seed = 36 mô hình.
- **Nhánh S của X3 không chạy trên TEST**, vì như vậy là thêm nhánh ngoài prereg. So sánh "luật ghép tay trượt, luật chung đạt" vì vậy chỉ có một vế ở mức confirmatory; vế S trượt vẫn là bằng chứng exploration trên DEV.

## 2. TEST

- Seed mới, SHA-256 `cf69b13d…aa86` (`TEST_SEED_SHA256_BY_ROUND["X4"]`); seed nằm ngoài git tại `diagnostics/X4_TEST_CUSTODY/`.
- Token bề mặt (mã giá trị, token nhiễu) của TEST rút từ chính seed niêm phong này.
- 1 lần release, 0 retry. TEST không ảnh hưởng tới huấn luyện hay số bước.

## 3. Phân xử

- Seed PASS khi đạt mọi ngưỡng L1, với verifier độc lập chấm trên token đã đổi về dạng gốc. Trọng số ra khởi tạo bằng 0, nên điều kiện "ID bước 0 < .90" luôn đạt.
- Seed INVALID nếu: verifier không khớp; nạp lại không tái tạo đúng logits; cấu hình khác bản khóa; B_sel làm đổi lớp khai triển cố định; hoặc hợp đồng pool sai.
- Gộp theo (nhánh, điều kiện): INVALID > UNRESOLVED > FAIL_SCOPED > PASS_SCOPED.
- **H-X4a:** B_sel PASS_SCOPED ở cả 6 điều kiện. **H-X4b:** B_all PASS_SCOPED ở cả 6 điều kiện.

## 4. Ngân sách

Mỗi (seed, điều kiện) một tiến trình chạy cả hai nhánh, trần 600 s; 18 tiến trình, 6 song song. Dự kiến khoảng 0,3 CPU-giờ, giới hạn cứng 3 CPU-giờ. Quá trần thì UNRESOLVED.

## 5. Dry-run

- Seed giả: 18/18 tiến trình bị chốt chặn TEST chặn, không tạo tệp TEST.
- Đường TEST dùng DEV thay chỗ, seed 9001, 600 bước, tại (1, 8) và (4, 0): các nhánh PASS, UNRESOLVED và INVALID đều chạy đúng. Ba seed confirmation chưa từng được dùng với X4.
