# ICC-KF-RB01 — Phép thử đối chiếu CP192 tối thiểu V01

Ngày 2026-12-18 ICT. Operation `ICC_KF_RB01_CP192_MATCHED_DIAGNOSTIC_V01`.
Kế thừa commit `d01728496d23348a765a1901bab71959c0c32ea3` và [ứng viên đã hiện thực](ICC_KF_RB01_MINIMAL_RELATIONAL_BINDING_IMPLEMENTATION_V01_VI.md).
**Chuẩn bị phép thử, chưa cấp quyền, chưa huấn luyện, chưa thực hiện roster khoa học.**

## Câu hỏi, đối chứng và phạm vi

Liệu cơ chế liên kết địa chỉ danh tính dùng chung giữa formation và access giúp hệ hình thành năng lực tính toán quan hệ có thể tái sử dụng trên quan hệ chưa thấy, thay vì chỉ khớp TRAIN?

Dùng chính hai nhánh S/N của CP192; kết quả NSI01 V02 hoàn tất là đối chứng lịch sử so khớp theo seed/arm, không chạy lại NSI01. KF-RB01 giữ nguyên 180 tham số học và lõi B306 306 tham số đóng băng, không sửa architecture/model đã QA. So sánh hai **ứng viên kiến trúc tổng thể**; không thể quy riêng hiệu ứng nhân quả cho việc dùng chung địa chỉ, vì thay đổi cả inductive bias, framing và số tham số. Không coi CP192 từng được khai thác trong S113 là holdout ngữ nghĩa mới độc lập. Đây là phép chẩn đoán (diagnostic) cố định trong phạm vi CP192, không phải khẳng định khả năng tổng quát ngoài nhiệm vụ.

## Hợp đồng thực nghiệm khóa trước kết quả

| Điều kiện | Giá trị |
|---|---|
| Seeds | 113, 227, 349 |
| Arms | S (hai trải nghiệm phân biệt), N (hai đối chứng) |
| TRAIN | 386 dòng chính xác từng nhánh; không đổi thứ tự/token/label |
| TEST chung | 764 dòng; PRIMARY 384 dòng, 48 nhóm hoàn chỉnh |
| Lõi | 3 checkpoint B306 cuối lịch sử, đúng SHA-256 từng seed; 2448 byte mỗi lõi |
| Khởi tạo | định danh miền SHA-256 và giới hạn Xavier-style đúng code KF-RB01 đã hiện thực; cùng seed S/N phải byte-identical |
| Mục tiêu | mean cross-entropy chỉ logits đầu ra, không supervision cho latent |
| Học | full-batch Adam 608 updates/lượt, lr .01, beta .9/.999, epsilon 1e-8; dùng bias_divisors cũ |
| Lượt | 6 lượt; 3.648 cập nhật, 1.408.128 TRAIN row presentations |
| Quan sát | 12 checkpoints (0,608), 12 score passes, 13.800 native rows, 24 panel đã chấm, 64.080 witness joins |
| Quyền | 1 invocation, 0 retry, không scientific grant trong gói này |
| An toàn | 1.800s tổng thể, 60s terminal reserve, RSS 2GiB, sampled threads tối đa 4, BLAS 1, worker artifact 64MiB; **không giới hạn thời gian từng update** |

Mã nguồn bộ sinh/định nghĩa dữ liệu và verifier CP192 bảo toàn nguyên byte. Khi được cấp quyền, đọc sealed custody lịch sử, kiểm tra hash closure, own TRAIN releases, TEST release, outcome và verified panels lịch sử; đối chiếu roster với chính verifier CP192. Không tạo dữ liệu mới. So khớp lịch sử trước khi tạo worker root; kết quả đối chứng không đi vào learner. Mỗi learner chỉ nhận own TRAIN X/y, không private keys/TEST. Procedural assurance trong môi trường tin cậy, không tuyên bố OS isolation. TEST token chỉ release cho evaluator sau đủ sáu acquisition terminals và 12 checkpoints, đúng core/từng chuỗi transition; không feedback vào learner. Dùng score CP192 gốc trên native logits, operands và latent 16 chiều; tie không tính đúng. Không hard/reference rows, không thí nghiệm thêm.

## Đối chứng đã công bố (NSI01 V02, toàn bộ 6 lượt)

| Seed | Arm | TRAIN/386 | COMMON/764 | PRIMARY/384 | Exact groups/48 |
|---|---|---:|---:|---:|---:|
|113|S|386|498|241|1|
|113|N|385|494|231|0|
|227|S|366|505|242|3|
|227|N|351|463|232|0|
|349|S|375|501|253|2|
|349|N|382|487|257|1|

Đối chiếu từ [báo cáo kết toán V02](ICC_F5_NSI01_SCIENCE_FIRST_V02_SCIENTIFIC_SETTLEMENT_V01_VI.md). Code bắt buộc đọc lại các panel lịch sử được neo bởi seal outcome `c308c548d27eb508963afc66bdd423ce995c9e08fd0d3eaedb53a214000f2a95` và đối chiếu chính xác sáu dòng trên trước khi thực thi; dữ liệu thô trên Machine-1 **chưa được đọc trong lần chuẩn bị này**. V01 dừng kỹ thuật và V02 scientific FAIL vẫn bảo toàn, không retry.

## Tiêu chí khoa học

- Năng lực mới chính: cả ba S đều TRAIN 386/386 và PRIMARY 384/384, đủ 48/48 exact groups tại update 608; không seed S nào đồng thời đạt chuẩn này ở update 0. Nếu đạt: `PASS_SCOPED_NEW_EXACT_RELATIONAL_COMPETENCE`. Vì đối chứng NSI01 S chưa seed nào đạt, đây là năng lực hữu hạn tốt hơn trên bài thử CP192, không phải kết luận ngoài dữ liệu.
- Nếu final S exact nhưng có seed initial đã đồng thời exact: `UNRESOLVED_INITIAL_COMPETENCE`; không quy thành quả cho học.
- Nếu bất kỳ S nào không đạt chuẩn final: `FAIL_SCOPED_S_NOT_EXACT`; vẫn báo từng seed, TRAIN, COMMON, PRIMARY, exact groups, chênh lệch RB−NSI và gain primary tổng/all-seed. Không biến cải thiện một phần thành PASS.
- Giữ phép phân xử H_sep CP192 cũ độc lập (S/N). Nếu S và N đều đạt thì evidence chống lại tính cần thiết của hai trải nghiệm phân biệt trong kiến trúc này; nếu N chưa học đúng TRAIN, không kết luận sự cần thiết. Nếu cả hai thất bại, phân biệt chưa acquisition với acquisition nhưng không khai thác. Báo breakdown verifier cũ theo operator, selected/irrelevant, role replacement, swap, serialization và nhóm; không thêm forward.
- S113 được xem riêng nhưng không thay tiêu chí ba seed. Không chọn seed tốt nhất, không thay ngưỡng, không tuning theo TEST đã biết.
- Lỗi thực thi, sai hash, roster hoặc thiếu terminal là technical HOLD/INVALID, không scientific FAIL. Không retry. Không mở chương trình hạ tầng.

## Chuẩn bị và giới hạn

Source gốc phụ thuộc CP192 15/15 hash trùng manifest lịch sử. Tự QA mới 39/39: so sánh cú pháp công thức Adam và cùng bias-divisors, hợp đồng grant/khóa, tiêu chí quyết định với số liệu giả lập (negative controls), neo và đọc lại seal giả lập, chuỗi checkpoint giả lập, kiểm tra trình tự release, phân xử archive qua metadata giả lập. Không thực hiện bước Adam nào kể cả giả lập; không gọi model, không sinh/đọc roster khoa học, không đọc checkpoint thô lịch sử. Độ chính xác gradient RB01 đã kiểm tra ở operation trước (45/45), không lặp. Chưa kiểm tra động learner/launcher Windows, chưa thử full end-to-end, chưa xác nhận file data/core của Machine-1 tồn tại nguyên trạng. Giữ runtime khoa học cũ, verify ở entrypoint sau grant, không thêm qualification hạ tầng. Đây là gói **đã chuẩn bị**, không có claim full execution QA.

Entry point tương lai: `python -B ICC_KF_RB01_ASSAY_LAUNCH_V01.py <package_commit> <manifest_sha256> <grant_sha256>`. Cần grant riêng đúng exact commit/manifest và băm grant. Launcher chỉ có một timeout tổng 1.800s; worker sử dụng TotalGuard hiện hữu; không áp trần từng optimizer update. Không khởi tạo tệp grant, không mở root thực thi. Thư mục mới tách biệt, không sửa bằng chứng V01/V02. Mọi lần khởi động không đầy đủ terminal giữ lại như technical evidence. Lệnh self-QA preparation (không thực nghiệm): `python -B ICC_KF_RB01_ASSAY_SELF_QA_V01.py`.

Manifest: [ICC_KF_RB01_ASSAY_MANIFEST_V01.json](../ICC_KF_RB01_ASSAY_MANIFEST_V01.json).
Kết quả QA: [ICC_KF_RB01_ASSAY_SELF_QA_V01.json](../ICC_KF_RB01_ASSAY_SELF_QA_V01.json).
Lineage 127 IDs nguyên byte; không thêm tri thức khoa học từ self-QA.

**PREPARED — 39/39 PREPARATION SELF-QA — ZERO MODEL CALLS — ZERO OPTIMIZER UPDATES — NO SCIENTIFIC GRANT — TRAIN/TEST LOCKED.**
