# ICC — Information–Computation–Continuation

> Bản dịch song hành để tham khảo (translation-only / non-authoritative). Các trạng thái dưới đây thuộc [bản gốc tại mốc PR03](https://github.com/minhtri22/icc/blob/94a99a6c7289756e5bffca49c4819da9fe10bbea/README.md).

Chương trình nghiên cứu độc lập với Reflection E2/E3 và MPR. Chủ nhiệm (Owner) chỉ định [minhtri22/icc](https://github.com/minhtri22/icc) là kho chính thức. Nhánh main trên GitHub là nguồn có thẩm quyền (commit xác minh ban đầu `77a654b`). Checkout cục bộ `D:/WORK/RESEARCH/ICC` là bản làm việc của kho này.

## Thẩm quyền và trạng thái nghiên cứu

- [Charter v0.2 đã được Chủ nhiệm phê duyệt](docs/NEURAL_FOUNDATIONS_CHARTER_V02_TARGETED_SUCCESSOR_VI.md), SHA-256 `f51c29ae05801ec8ed9e5527aad215d210877686300991874fe3a6f012ad5a12`. Tiêu đề ứng viên lịch sử của tài liệu được chủ ý giữ nguyên. Ngày 2026-12-02, Chủ nhiệm phê duyệt đúng các byte của tài liệu và chấp nhận giới hạn về nguồn gốc lịch sử.
- [F0.1 — Hợp đồng tính toán nền tảng](docs/F0.1.md) — CLOSED SCOPED, K01–K18.
- [F0.2 — Nền tảng thông tin](docs/F0.2.md) — CLOSED SCOPED (v1.0, hợp nhất nền tảng cấp tác giả). Bảo toàn IF01–IF50. F0 vẫn OPEN.
- [F0.3 — Các cơ chế tính toán](docs/F0.3.md) — CLOSED SCOPED (v1.0-vi, bản dịch tiếng Việt của bản tiếng Anh v1.0 bất biến tại `509726e42aa6d01ee91deb7bf3ba3a29dd6c2063`, không thay đổi nội dung khoa học). Bảo toàn CM01–CM47. Năng lực của oracle quy ước chưa chứng minh năng lực đã học. F0 vẫn OPEN. Chưa chọn primitive.
- [F0.4 — Tính khả thi của học và hợp thành](docs/F0.4.md) — CLOSED SCOPED (v1.0, hợp nhất nền tảng cấp tác giả). Bảo toàn LF01–LF50. LG02–LG06 NOT_TESTED. F0 vẫn OPEN. Chủ nhiệm đã cấp quyền mở F0.5. Chưa chọn primitive.
- [F0.5 — Luồng dữ liệu, chi phí và khả năng mở rộng](docs/F0.5.md) — CLOSED SCOPED (v1.0, hợp nhất khoa học cấp tác giả). F0.5a–f đã hoàn tất. Bảo toàn DC01–DC50. Lợi thế vật lý và năng lực đã học chưa được kiểm thử. F0 vẫn OPEN. F0.6/F0.7/F1 chưa mở theo ghi nhận lịch sử này.
- [Manifest di chuyển](archive/MIGRATION_MANIFEST.json) ghi nhận định danh nguồn, mã băm và giới hạn lưu giữ.
- Hồ sơ rà soát Charter và bằng chứng F0.1/F0.2 lịch sử nằm trong `archive/`. Các gói nhị phân DOCX/ZIP lịch sử vẫn ở Library ban đầu, với trạng thái chưa xác nhận di chuyển.

## Quy tắc làm việc

Đọc main trên GitHub và xác minh commit cha trước khi thay đổi nội dung nghiên cứu. Cập nhật `docs/F0.n.md` ngay sau từng phần nghiên cứu, lưu lại các chứng minh, phản ví dụ, tri thức âm tính, giới hạn bằng chứng, phiên bản và nhật ký thay đổi. Commit, push và đọc lại để xác minh chính xác. Bảo toàn Charter đã được phê duyệt. Chỉ chuyển giai đoạn sau khi đã kết thúc giai đoạn trước. F0.4/F0.5 loại trừ hiện thực mô hình, lựa chọn kiến trúc bộ nhớ, huấn luyện và cấp quyền TEST. F0.5 chỉ nghiên cứu lý thuyết và loại trừ benchmark phần cứng. Dừng ghi tài liệu ICC mới vào `MPR/docs`. Các bản cũ có giá trị lịch sử cho đến khi được đưa ra khỏi sử dụng một cách an toàn.
