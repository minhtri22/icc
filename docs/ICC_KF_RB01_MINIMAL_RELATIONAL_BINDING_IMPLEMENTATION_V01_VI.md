# ICC-KF-RB01 — Hiện thực hóa liên kết quan hệ tối thiểu V01

Ngày 2026-12-18 (ICT). Operation `ICC_KF_RB01_MINIMAL_RELATIONAL_BINDING_ARCHITECTURE`.
Cơ sở: commit `83ba5940b5db58e54d3f4dc0d27488101cc315e6`, [thiết kế kiến trúc](ICC_KF_CAPABILITY_ALIGNED_ARCHITECTURE_V01_VI.md), [kết toán S113](ICC_F5_NSI01_S113_NATIVE_KNOWLEDGE_FORMATION_SETTLEMENT_V01_VI.md).
Phạm vi: hiện thực hóa ứng viên và tự kiểm tra bằng dữ liệu giả lập; **không huấn luyện, không chạy roster khoa học, không phân xử giả thuyết khoa học**.

## 1. Kiến trúc hiện thực

| Thành phần | Tham số học được | Vai trò |
|---|---:|---|
| `E_id` (20 x 4) | 80 | Một địa chỉ mềm chung cho ghi và cả hai vai trò đọc |
| `E_val` (20) | 20 | Giá trị mềm của token thô |
| `E_op` (20 x 4) | 80 | Biểu diễn toán tử độc lập với payload/vai trò |
| B306 | 0 (306 đóng băng) | Lõi định tuyến và tính toán đã có |
| Tổng | 180 | 486 scalar tính cả B306 |

NSI01 đối chứng có 604 scalar giao diện + 306 lõi = 910. Ứng viên giảm 424 scalar (46,6% toàn mô hình; 70,2% phần giao diện). Đếm ô nhớ tham số được cấp phát, không phải số bậc tự do độc lập hay chứng minh tối ưu. CP192 chỉ chạm 4 dòng danh tính, 2 dòng giá trị, 3 dòng toán tử; cú pháp ứng viên cũng cho phép token toán tử thứ tư nhưng không mở rộng dữ liệu CP192.

Từ các cặp token (ident, value), tính p=softmax(E_id[ident]), b=sigmoid(E_val[value]), s=sum(p), m=sum(p*b), x=m/s theo từng ô. Cài đặt dùng chuẩn hóa ổn định trên các bản ghi bằng log-softmax, lưu (log(s),x), tọa độ tương đương của (s,m) trong số học thực, tránh chia cho s đã underflow. Không gán ident vào slot chuẩn, không chuyển value thành đáp án Boolean hoặc op thành toán tử chân trị. Cú pháp theo framing CP192 được cung cấp: vị trí delimiters, loại token, bốn bản ghi khác nhau, hai vai trò khác nhau; không học segmentation. Thành phần lịch sử trong CP192 được bỏ qua, không tuyên bố native F4.

Truy cập quan hệ: q=softmax(E_op[op]), l=p(left), r=p(right). `record_state` hình thành trạng thái; `query_state` cho phép truy cập cùng trạng thái đã hình thành bằng truy vấn mới mà không đọc lại bản ghi. `predict` là đường chạy nguyên bản tương ứng đầu vào 20 token. Cả hai dùng trực tiếp `NSI01_MODEL_V01.core_forward`; không thay thế ma trận định tuyến đã học bằng gather/oracle. Phần trạng thái tạm thời chỉ dùng lại khi payload và tham số không đổi. Không phải kiến trúc memory tự chủ.

`loss_gradient` giữ đúng mean cross-entropy đầu ra của NSI01; truyền đạo hàm từ B306 qua cả đường ghi và đường đọc của E_id. Không cập nhật bất cứ tham số nào. Khởi tạo bảng đối xứng về phân bố, không mã hóa đáp án: SHA-256 domain riêng theo seed/tên/index với giới hạn Xavier-style sqrt(6/(20+d)), d=4 hoặc 1. Đây là lựa chọn implementation đã công khai, chưa tune, chưa xác nhận phù hợp thực nghiệm. Không khởi tạo seed khoa học trong lần tự kiểm tra. Không có optimizer, launcher, data release hoặc entrypoint chạy khoa học.

`load_b306` kiểm tra chính xác 2448 byte của checkpoint B306 cuối lịch sử theo SHA-256 ứng với seed 113/227/349 trong manifest CP192, rồi giải mã và đóng băng. Checkpoint mới 3888 byte, 1440 byte giao diện và 2448 byte B306 cuối nguyên trạng. `decode` là giải mã thuần và đóng băng; khi dùng cho thực nghiệm tương lai caller vẫn phải đối chiếu tail với core lịch sử đúng seed, không coi decode là kiểm tra provenance.

## 2. Tự kiểm tra (Author Self-QA)

Kết quả máy đọc: [ICC_KF_RB01_SELF_QA_V01.json](../ICC_KF_RB01_SELF_QA_V01.json). Chạy bằng Python 3.12.16 / NumPy 2.3.5 trên môi trường hiện tại, không phải runtime khoa học Windows mục tiêu. Lõi B306 giả lập từ seed ngoài nghiên cứu 90818, giao diện seed giả lập 90817, bốn dòng đầu vào không thuộc CP192 (history không hằng), nhãn tùy ý kiểm tra đạo hàm, không phải dữ liệu nghiên cứu. Không gọi bộ tạo roster, không đọc TRAIN/TEST, không cập nhật optimizer.

- 45/45 kiểm tra kỹ thuật đạt.
- Đối chiếu trực tiếp tham số nguồn: 7/7 hash file phụ thuộc khớp manifest lịch sử CP192 (`NSI01_MODEL_V01.py`, `lc01/model.py`, `lc01/control.py`, `cc03/reference.py`, `cc03/forward.py`, `cc03/evidence.py`, `cc03/control.py`).
- Tính trạng thái và truy cập độc lập bằng tham chiếu scalar; 24 hoán vị bản ghi, sai số tuyệt đối lớn nhất trên trạng thái/latent/logit/operand 2,220446049250313e-16.
- Trạng thái độc lập truy vấn, thay truy vấn mà không hình thành lại bản ghi, vai trò dùng chung địa chỉ, đảo vai trò hoán đổi operand của lõi. Không yêu cầu hoán đổi logits.
- Đạo hàm trung tâm sai phân 180/180 tọa độ giao diện: sai số tuyệt đối lớn nhất E_id 5,256e-12, E_val 2,090e-12, E_op 6,766e-12 (ngưỡng 2e-8). Kiểm tra riêng hai đường đạo hàm về E_id, các hàng không được truy cập có gradient 0; không đổi byte checkpoint.
- Hoàn nguyên checkpoint, từ chối core mutable, sai băm lịch sử, kích thước/cú pháp/nhãn sai, ổn định khi s underflow. Địa chỉ đồng nhất vẫn gây collision: cấu trúc không bảo đảm phân biệt.

Chưa đọc hoặc thực thi byte checkpoint B306 lịch sử trên Machine-1 trong lần này; kiểm tra hash binding có thật, kiểm tra số học sử dụng core giả lập theo đúng shape và kernel nguồn. Không coi kết quả này là bằng chứng năng lực của B306 lịch sử hay KF-RB01 đã học được tri thức.

Lệnh tái kiểm tra kỹ thuật tại root repo: `python -B ICC_KF_RB01_SELF_QA_V01.py`. Không chạy khoa học.

## 3. Phân biệt tri thức và thiết kế

Đạt bằng chứng cấu trúc/implementation có phạm vi: con đường hình thành record state độc lập truy vấn, liên kết địa chỉ ghi/đọc dùng chung, truy vấn lại trạng thái qua lõi cũ, đạo hàm đầu ra truyền đến các bảng. Đây là ràng buộc kiến trúc chứ không phải tri thức tự hình thành. Không chứng minh sẽ học đúng bản đồ địa chỉ, không collision, robust irrelevant values, tổng quát hóa, exact groups, khả năng học liên tục hoặc tích hợp native F3/F4. Không chứng minh tốt hơn NSI01. NSI01 vẫn là đối chứng đã hoàn tất V02; K47 và S113 giữ nguyên. Không sửa `lineage.md`, bảo toàn 127 scientific knowledge IDs; synthetic QA không ghi như PASS khoa học mới.

## 4. Một hướng tiếp theo duy nhất

Chuẩn bị phép thử so sánh nhỏ, khóa trước dữ liệu/seed/learning objective/update budget, gắn đúng B306 lịch sử và đo khả năng acquisition TRAIN cùng khả năng sử dụng trên quan hệ chưa thấy. Dùng kết quả NSI01 V02 làm đối chứng lịch sử và giữ NSI01 không sửa; phân biệt dữ liệu CP192 cũ mang tính diagnostic với semantic holdout độc lập mới trước khi mở claim rộng hơn. Không dùng kết quả TEST cũ để chỉnh bảng hoặc tham số; không mở training trong operation này. Nếu cấu trúc không giúp tạo khả năng tái sử dụng, không mặc định tăng tham số. Quyết định tiếp thực nghiệm chỉ sau khi chốt hợp đồng khoa học tối thiểu. Không nghiên cứu hạ tầng hoặc scale.

**IMPLEMENTATION + SYNTHETIC SELF-QA PASS — SCIENTIFIC OUTCOME NOT ADJUDICATED — ZERO OPTIMIZER UPDATES — NSI01 PRESERVED — TRAIN LOCKED.**
