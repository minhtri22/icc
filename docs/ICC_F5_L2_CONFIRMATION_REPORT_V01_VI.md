# ICC F5 — L2 Confirmation Report V01 (RG và RL)

Ngày 2026-12-31 (ICT). Cấp độ: **scientific confirmation**, phạm vi L2-H (chuỗi truy vấn phụ thuộc, track H) ở S0. [Hợp đồng](ICC_F5_L2_CONFIRMATION_CONTRACT_V01_VI.md) khóa tại `67bbe7b` trước release TEST.

Bằng chứng: [ledger](../e1/results/l2_confirmation_ledger.json), [adjudication](../e1/results/l2_confirmation_adjudication.json); run thô ở `diagnostics/ICC_F5_L2_CONFIRMATION_V01/` (ngoài git).

## 1. Kết quả TEST

6/6 mô hình hoàn tất, 1 lần release, 0 retry, 1.536 CPU-giây (0,43 / 3 CPU-giờ). **Cả hai nhánh PASS_SCOPED, mỗi nhánh 3/3 seed. H-L2C-RG và H-L2C-RL đều được ủng hộ.**

Giá trị thấp nhất trên 3 seed:

| Số đo | Ngưỡng | RG | RL |
|---|---|---:|---:|
| id D1 / D4 / D8 | .99 / .95 / .95 | 1.000 / .9996 / 1.000 | 1.000 / 1.000 / .9988 |
| newid D1 / D4 / D8 | .95 | 1.000 / .9992 / .9967 | .9783 / .9779 / .9767 |
| parity D4 / D8 | .95 | .9988 / .9979 | 1.000 / .9912 |
| Cặp lật sớm / không liên quan / đổi thứ tự | .95 | .9979 / .9992 / 1.000 | .9912 / .9967 / .9992 |
| longk K6 / K8 | .95 | .999 / .994 | 1.000 / 1.000 |
| L1: ID / NEWID / K8 / cặp | theo L1 | 1.000 / .9998 / .9965 / .9995 | 1.000 / .9774 / .9995 / 1.000 |
| Điểm tổng hợp từng seed | | .9965 / .995 / .994 | .975 / .9858 / .9767 |

- RG: số đo thấp nhất ở mỗi seed là K dài (K8), vẫn ≥ .994.
- RL: số đo thấp nhất luôn là danh tính mới (.977–.986), đúng chỗ rủi ro đã ghi trước release. Nó vẫn qua ngưỡng ở cả 3 seed.
- Kết quả TEST khớp DEV: RG .995 so với .995; RL .976–.986 so với .972.

## 2. Tự QA của Author (không phải nghiệm thu độc lập)

- Verifier độc lập (oracle theo tên token, bảng chân trị riêng) chấm lại 6/6 run và khớp mọi số đo.
- Nạp lại `final.pt` tái tạo đúng từng bit logits TEST cho cả tập L2 và L1, 6/6.
- Token trong bản ghi thô trùng khít các tập dựng lại từ seed niêm phong, 6/6.
- Cấu hình khớp bản khóa 6/6; embedding ngẫu nhiên cố định không đổi 6/6.
- Hợp đồng pool đạt: ở newid, mọi bản ghi được đọc đều mang danh tính TEST mới (28–31).
- Seed TEST nằm ngoài git; hash khớp với giá trị đã commit trước release.

## 3. Tri thức

**Một mô hình hồi quy có bộ nhớ Hebbian với cổng ghi được học giải được chuỗi truy vấn phụ thuộc tới độ sâu 8 trên TEST niêm phong.** TRAIN chỉ có độ sâu 1–3 với danh tính TRAIN. Kết quả giữ được với danh tính chưa từng thấy, parity sâu (lối tắt "3 bước cuối" chỉ đạt khoảng .5), các cặp chống lối tắt, K dài và hồi quy L1.

- Cổng ghi là một MLP nhỏ dùng chung cho mọi cặp token. Không có bảng riêng theo token, cửa sổ hay ranh giới bước do người thiết kế cấp.
- Thêm phép chiếu khóa được học (RL) vẫn đạt, nhưng biên ở danh tính mới hẹp hơn hẳn (.977 so với .997).

## 4. Giới hạn

- **Không có nhánh đối chứng trên TEST.** Ý "cổng ghi là phần sửa lỗi của R ở L2" (R trượt parity D8, RG đạt) vẫn chỉ là bằng chứng exploration trên DEV (báo cáo L2; X5-O1, X5-O4).
- Phần do người thiết kế cấp: dạng bộ nhớ (cặp liền kề, khóa tied, đọc khi token đến) và embedding ngẫu nhiên cố định.
- Benchmark tổng hợp L2, chỉ track H, 3 seed, học có giám sát bằng backprop.
- Chưa có so sánh có nghĩa với mô hình thông thường: Transformer và GRU thông thường không học được L2 trên DEV.
- Kiến trúc vẫn ở L0, F5 vẫn OPEN. Không mở đợt mới khi chưa có Owner duyệt.
