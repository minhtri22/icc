# ICC F1 PR03 — Diễn giải manifest fixture tổng hợp NON-ROSTER

> Diễn giải song hành để tham khảo (translation-only / non-authoritative). [Manifest JSON gốc](https://github.com/minhtri22/icc/blob/94a99a6c7289756e5bffca49c4819da9fe10bbea/docs/ICC_F1_PR03_CC03_NON_ROSTER_FIXTURE_MANIFEST_V01.json) quy định nội dung chính xác. SHA-256 của các byte gốc là `35d5d63f3b8ae0f2c88593256548f5a8a26793d46548111eb7f715a885e62b07`.

**Operation** `ICC_F1_CC03_REFERENCE_MINIMAL_IMPLEMENTATION_AND_TECHNICAL_QUALIFICATION`  
**Schema nguồn** `icc-cc03/pr03-synthetic-fixture-manifest/1`  
**Trạng thái ghi trong nguồn** `PROPOSED_OWNER_APPROVAL_REQUIRED; ZERO_CASES_EXECUTED`

## Điều kiện cấp quyền

Đơn vị đề nghị cấp quyền gồm đúng commit ứng viên đã công bố, SHA-256 của byte manifest nguyên gốc, toàn bộ ngân sách và danh sách ca nêu tên. Trước khi điều phối, trình giám sát độc lập phải xác thực một cấp quyền riêng của Chủ nhiệm ràng buộc toàn bộ đơn vị này. Trình giám sát ghi nhận cấp quyền và bằng chứng quan sát được về việc cưỡng chế giới hạn. Quyền truy cập kho, các tệp cục bộ và bản đề nghị chỉ cung cấp thông tin tham chiếu.

Manifest chốt commit tiền nhiệm `30c9cbf6806add7c2e730921a76f0fa2fdfbaa73`, các pin của biên nhận, V02 và PR02, byte và SHA-256 của từng tệp nguồn/cấu hình, cùng định danh và mã băm runtime. Các giá trị và trường máy đọc nằm trong JSON gốc. Runtime được nêu là ứng viên kiểm kê tĩnh `STATIC_LOCAL_CANDIDATE`, còn chờ xác nhận các cờ FP thực tế của tiến trình, đường dẫn đã nạp và thẩm định độc lập. Các byte nguồn cố định toán hạng, oracle sai số, seed giả dùng cho phép băm vô hướng, khẳng định kiểm thử và schema đầu ra.

## Kiểm tra trước khi điều phối

1. Đọc lại ứng viên được công bố và mọi pin nguồn/cấu hình. Đối chiếu cấp quyền Chủ nhiệm đã xác thực và định danh nguồn/runtime.
2. Xác minh độc lập các điều khiển FP đang có hiệu lực, tập tệp thực sự đã nạp, nguồn và thư mục gốc dùng một lần có giới hạn, việc cách ly khỏi mạng và dữ liệu thật, phạm vi cây tiến trình, cơ chế cưỡng chế RSS/luồng/thời gian/đầu ra và phần dự trù khi kết thúc. Cận RSS phải có căn cứ độc lập với việc chỉ lấy mẫu định kỳ.
3. Thiếu một điều kiện thì báo HOLD và điều phối 0 ca. Không cấp thêm đặc quyền, dùng đường tương tác để bỏ qua kiểm tra hoặc thay backend đã chốt theo cấp quyền này.

Trình điều phối phải là bộ giám sát cục bộ hiện hữu đã được phép. Nếu điều phối từ xa, chỉ dùng Machine-1 Remote-MCP Core cùng toàn bộ kiểm tra an toàn và định danh native. Driver dùng thư mục làm việc riêng tư còn trống, tách khỏi mã nguồn và dữ liệu thật, giữ các khẳng định kiểm thử ở trạng thái bật. Các đối số, mã driver và chi tiết ràng buộc môi trường được chốt trong JSON.

## Ngân sách và năm ca

| Hạng mục | Trần theo manifest |
|---|---|
| Lượt khởi chạy worker, worker đồng thời và lượt gọi ca | 5, 1, 5 tương ứng. Chạy theo thứ tự liệt kê. 0 lần chạy lại, không tiếp tục lượt dở. F01 có đúng hai lượt tính đã định trong cùng tiến trình. |
| Thời gian hoạt động | 120 giây, gồm giới hạn kiểm tra trước 18 giây và phần dự trù kết thúc/dọn dẹp 16 giây. |
| Cây tiến trình worker | 2 luồng, RSS đỉnh 268435456 byte (256 MiB). |
| Byte lưu bền tích lũy và đầu ra đang tồn tại | Mỗi mức 2097152 byte (2 MiB). |
| Phần đầu ra dành cho kết thúc/dọn dẹp và kiểm tra trước | Mỗi mức 524288 byte. |
| Mỗi ca | Tối đa 131072 byte đầu ra, trong đó stdout và stderr cộng lại tối đa 16384 byte. |
| Tác vụ bị loại trừ | 0 lần gọi mạng. Hạn mức 0 cho roster, phân bổ, trạng thái assay, tensor seed, model forward, batch, bước huấn luyện và phát hành TEST. |

| CA | Thời gian, lượt | Nội dung cố định |
|---|---|---|
| `F01-FP64` | 60 giây, 2 lượt | Đáp án SHA đã biết từ bộ độc lập và hai chỉ số vô hướng (seed giả 1009), triệt tiêu affine, ReLU/VJP với số không có dấu, lát VJP affine giải tích, sáu ca CE/gradient ổn định có giá trị dưới chuẩn, ba ca Adam vô hướng và ba ca từ chối giá trị không hữu hạn. Các bit FP64 phải khớp chính xác và lượt đối chiếu giữ nguyên thứ tự. |
| `F02-ROWS` | 6 giây, 1 lượt | Tám bản ghi Boolean chọn thủ công, không có roster hay phân bổ. Đối chiếu độc lập nhãn và bộ mã hóa, logits chính xác/hòa/không hữu hạn, khóa thô sai, encoding/nhãn/mã băm sai, dự đoán trùng và thiếu, cùng sáu đầu mút đối chiếu có tên tường minh. |
| `F03-SEAL` | 8 giây, 1 lượt | Hai vùng mới cấp cho cùng bốn byte giả. Yêu cầu công bố độc quyền và đọc lại. Từ chối ghi đè, cận byte quá thấp, kích thước checkpoint không hợp lệ và byte đã đổi trong vùng riêng dùng để giả lập hỏng dữ liệu. |
| `F04-VERDICT` | 6 giây, 1 lượt | Tám tổ hợp cố định về trạng thái seed, các ca đã khai báo về lỗi chung/lỗi cô lập/đang chờ/giới hạn tài nguyên và thứ tự ưu tiên khi tổng hợp. Chỉ dùng định danh văn bản giả. |
| `F05-CONTROL` | 6 giây, 1 lượt | Hai phiên bản ngân sách giả có giới hạn. Một phiên bản ghi nhận việc cấp phần dự trù, dừng phòng ngừa và dọn dẹp khi kết thúc. Phiên bản kia mô phỏng vượt cận RSS. Kiểm các ràng buộc vai trò bị thiếu và từ chối TEST/thao tác thật. Phạm vi loại trừ thăm dò gây tải hệ điều hành hoặc bộ nhớ. |

Đầu ra chính của mỗi ca là `evidence.bin` với byte và SHA-256 chính xác. F03 bổ sung hai vùng niêm phong giả. Đầu vào chính xác của từng ca nằm trong điểm vào có tên và các literal nội bộ của `cc03/fixtures.py` đã chốt bằng SHA-256 trong manifest.

## Điều kiện kết thúc và kết luận được phép

Ghi đường dẫn, schema, số byte, SHA-256, định danh, đỉnh tài nguyên và bộ đếm, phạm vi đã bắt đầu/hoàn thành, nguyên nhân dừng, ngân sách còn lại, lý do thiếu bằng chứng, kết quả đối chiếu chính xác và phán quyết của người thẩm định độc lập. Giữ bằng chứng thất bại và hồ sơ dọn dẹp trong giới hạn.

Dừng trước khi phần dự trù không còn đủ hoặc tại lỗi đầu tiên. Giữ toàn bộ ca trong trình tự đã chốt và không lặp ca. Lỗi, cấp quyền thiếu chữ ký, thất lạc bằng chứng bắt buộc, tài nguyên mất kiểm soát hoặc sai khác đều chặn thẩm định. Cách ly vai trò thực tế, tính khả thi của runtime, trần cứng của cây tiến trình và việc tiếp nhận khoa học thực tế giữ trạng thái `UNQUALIFIED` theo manifest. Những kết luận đó cần bằng chứng vượt ngoài kết quả fixture kỹ thuật.
