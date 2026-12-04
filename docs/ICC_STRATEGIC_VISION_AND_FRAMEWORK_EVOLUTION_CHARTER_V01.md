# ICC — Science of Building Intelligence

*Nghiên cứu khoa học về cách xây dựng trí tuệ.*

**Research the principles. Build the components. Compose the intelligence. Verify the capabilities. Optimize the system.**

**Nghiên cứu nguyên lý — Xây dựng thành phần — Hợp thành trí tuệ — Kiểm chứng năng lực — Tối ưu hệ thống.**

*Tuyên bố tầm nhìn chiến lược và định hướng phát triển framework · V01*

## 1. Sứ mệnh và phạm vi

ICC (Information–Computation–Continuation) nghiên cứu cách tổ chức thông tin, tính toán và quá trình học để hình thành năng lực trong các hệ neural. ICC tìm các nguyên lý và giới hạn có thể kiểm chứng, xây dựng primitive và thuật toán có thể tái sử dụng, rồi phát triển phương pháp thiết kế, huấn luyện, kiểm chứng và tối ưu mô hình theo mục tiêu và ngân sách cụ thể. Thành quả dài hạn là tri thức, thành phần và phương pháp dùng được cho nhiều họ kiến trúc, từ mô hình chuyên biệt đến hệ neural tích hợp.

Câu hỏi trung tâm của ICC là **cơ chế nào đủ để hình thành năng lực cần thiết, trong điều kiện nào, với chi phí nào và bằng chứng nào đủ để tin cậy kết luận đó?** ICC nghiên cứu cả trường hợp cơ chế thành công, trường hợp cơ chế đơn giản hơn đã đủ và trường hợp các giả thiết bị bác bỏ. Hướng phát triển thành framework nhằm đưa những kết quả đó vào quy trình làm việc của người nghiên cứu.

Tài liệu này xác lập định vị dài hạn. Scientific Charter v0.2 và roadmap F0–F7 tiếp tục quy định hoạt động khoa học, thứ tự mở phase và thẩm quyền thực thi. QA PR02 tiếp tục theo đặc tả và nghĩa vụ rà soát của chính ứng viên đó. Các lớp framework và vòng đời tài sản dưới đây mô tả định hướng thiết kế tương lai.

## 2. Scientific LEGO

Scientific LEGO cho phép người nghiên cứu bắt đầu từ năng lực cần đạt, chọn thành phần phù hợp rồi cấu hình và hợp thành hệ theo ràng buộc đã xác định. Primitive, toán tử, tế bào có thể học, thuật toán học và quy tắc hợp thành đều có thể là tài sản tái sử dụng. Một năng lực có thể cần nhiều thành phần phối hợp. Một thành phần có thể đóng góp vào nhiều năng lực.

Mỗi thành phần cần một **hợp đồng khoa học** để người dùng quyết định khi nào có thể áp dụng và cần kiểm tra điều gì sau khi lắp ghép.

| Nội dung hợp đồng | Thông tin cần ghi |
| --- | --- |
| Chức năng và giao diện | Năng lực dự kiến, ngữ nghĩa đầu vào và đầu ra, trạng thái, phép chuyển trạng thái và hành vi khi vượt miền hợp lệ. |
| Điều kiện áp dụng | Giả thiết, bất biến, độ chính xác hoặc sai số cho phép, điều kiện học được và phụ thuộc vào ngữ cảnh. |
| Hợp thành và huấn luyện | Tương thích kiểu và ngữ nghĩa, luồng thông tin và gradient, điều kiện bảo toàn năng lực khi thay thế, kết nối hoặc huấn luyện chung. |
| Chi phí và giới hạn | Chi phí tính toán, bộ nhớ và di chuyển dữ liệu, phạm vi phần cứng và quy mô đã đo, trường hợp thất bại đã biết. |
| Bằng chứng và phiên bản | Loại claim, đối chứng, phép kiểm chứng, kết quả âm, hồ sơ tái lập, nguồn gốc bằng chứng và phạm vi mà phiên bản được nghiệm thu. |

Tương thích giao diện chỉ xác lập điều kiện kết nối. Tính đúng đắn về ngữ nghĩa, độ ổn định khi huấn luyện và hiệu quả toàn hệ cần được đánh giá trong cấu hình hợp thành. Ví dụ, hai thành phần lưu và truy xuất trạng thái có thể đạt phép thử riêng lẻ. Sau khi kết nối, quy tắc cập nhật trạng thái có thể làm mất thông tin mà tác vụ sau cần đọc. Phép thử hợp thành phải đo trực tiếp việc bảo toàn và sử dụng thông tin đó.

## 3. Phương pháp thiết kế mô hình có chất lượng và hiệu quả

1. **Định nghĩa mục tiêu.** Xác định tác vụ, miền dữ liệu, hành vi cần đạt, ngưỡng chất lượng và điều kiện thất bại. Ghi ngân sách huấn luyện và suy luận, cùng điều kiện phần cứng hoặc môi trường sử dụng có liên quan.
2. **Chọn cơ chế đủ dùng.** Xác định thông tin cần biểu diễn, truy cập, biến đổi hoặc duy trì. Dùng baseline đơn giản đủ sức cạnh tranh để kiểm tra cơ chế nào cần thiết. Tách giả thuyết về năng lực, khả năng học và lợi ích chi phí.
3. **Thiết kế hợp thành và quá trình học.** Lập luồng dữ liệu và trạng thái, xác định hợp đồng tại điểm nối, rồi chọn mục tiêu học và điều kiện huấn luyện phù hợp. Dùng phân tích loại bỏ hoặc thay thế thành phần để kiểm tra đóng góp. So sánh dưới điều kiện tiếp xúc dữ liệu và ngân sách tương xứng khi chúng ảnh hưởng đến kết luận.
4. **Kiểm chứng ở cấp thành phần và cấp hệ.** Chọn phép thử có khả năng phân xử dự đoán, tập giữ lại khi thích hợp và bộ kiểm chứng độc lập theo hợp đồng. Phân biệt năng lực của oracle với năng lực học được từ đầu vào hợp lệ. Với claim về năng lực tích hợp, đo trên cùng phiên bản, cấu hình và checkpoint áp dụng cho claim đó.
5. **Tối ưu theo đánh đổi đo được.** So sánh chất lượng, độ ổn định, chi phí huấn luyện và suy luận. Tùy mục tiêu, theo dõi lượng tính toán, bộ nhớ đỉnh, lưu lượng dữ liệu, độ trễ và thông lượng. Đo lại năng lực sau tối ưu, báo cáo hồi quy và nêu rõ thiết kế nào nằm trên biên Pareto trong điều kiện đo. Chỉ suy rộng đến quy mô và môi trường có bằng chứng phù hợp.

Hồ sơ thiết kế cần đủ để một nhóm khác hiểu điều kiện áp dụng, lặp lại phép so sánh và biết khi nào nên chọn cấu hình khác.

## 4. Ranh giới với Reflection và TRIA

| Chương trình | Đối tượng nghiên cứu và kết quả hướng tới |
| --- | --- |
| **ICC** | Nguyên lý tính toán và học, primitive, khả năng hợp thành và phương pháp thiết kế. Kết quả hướng tới nhiều kiến trúc, với bằng chứng được giữ đúng miền và đúng cấp độ. Mô hình tham chiếu có thể dùng để phân xử giả thuyết của ICC. |
| **Reflection / Reflection R4** | Thiết kế, huấn luyện và nghiệm thu một hệ AI nhận thức tích hợp. Các yêu cầu về năng lực, chất lượng, bảo đảm hệ thống và sự phối hợp trên mô hình cuối thuộc phạm vi nghiệm thu của Reflection. |
| **TRIA** | Một hướng nghiên cứu hệ neural khác có câu hỏi và kiến trúc riêng. TRIA là ứng viên sử dụng hoặc kiểm tra khả năng chuyển giao của cơ chế ICC. Chương trình tiếp nhận tự xác định phạm vi thử và tiêu chí của hệ mình. |

Reflection có thể cung cấp bài toán cấp hệ để ICC nghiên cứu, chẳng hạn điều kiện để một cơ chế tự kiểm chứng đem lại lợi ích ròng. TRIA có thể đưa ra môi trường kiến trúc khác để khảo sát điều kiện chuyển giao. Kết quả tích hợp, hồi quy và phản ví dụ có thể quay lại ICC để tinh chỉnh nguyên lý hoặc giới hạn sử dụng. Mỗi lần tiếp nhận cần ghi rõ phần bằng chứng kế thừa và phần cần kiểm lại trong kiến trúc đích. Mọi tích hợp, phụ thuộc kỹ thuật và nghiệm thu liên dự án cần quyết định và bằng chứng riêng.

## 5. Từ bằng chứng đến tài sản tái sử dụng

1. **Ghi nhận kết quả nguồn.** Lưu claim, giả thiết, loại bằng chứng, đối chứng, dữ liệu và cấu hình liên quan, bất định, kết quả âm và định danh bất biến của hiện vật. Giữ khác biệt giữa chứng minh, thuộc tính của hiện thực, quan sát, kết quả nhân quả có đối chứng, kết quả nghiệm thu thực nghiệm và giả thuyết.
2. **Đúc kết tri thức.** Trích nguyên lý, quy tắc thiết kế, giới hạn và điều kiện thất bại có thể dùng lại. Giữ liên kết về bằng chứng gốc. Kết quả âm có thể trở thành phản ví dụ, phép thử hoặc hướng dẫn tránh thiết kế đã thất bại. Kết quả chưa phân xử giữ nguyên trạng thái bất định.
3. **Đặc tả ứng viên.** Khi có đủ cơ sở, viết hợp đồng khoa học, chỉ rõ giao diện và miền áp dụng. Xác định phép kiểm chứng, đối chứng, kỳ vọng chi phí và điều kiện cần đánh giá lại khi chuyển giao.
4. **Nghiệm thu đúng phạm vi.** Theo thẩm quyền hiện hành, kiểm tra hợp đồng, khả năng tái lập và các claim về học, hợp thành hoặc chi phí mà ứng viên công bố. Gắn phiên bản và phạm vi cho kết luận. Mỗi bảo đảm mới, khi mở rộng miền, backend hay quy mô, cần bằng chứng tương ứng.
5. **Đưa vào sử dụng và cập nhật.** Khi có cơ sở và phê duyệt phù hợp, đóng gói tri thức, phương pháp hoặc thành phần đủ điều kiện cùng hồ sơ nguồn, hướng dẫn dùng và giới hạn. Ghi nhận phản hồi từ hệ tiếp nhận. Mọi bản sửa, thu hẹp phạm vi hoặc ngừng khuyến nghị đều có lịch sử phiên bản và lý do.

Các bước trên mô tả cách bảo toàn thẩm quyền của bằng chứng khi chuyển hóa kết quả. Quyền thực thi và tiêu chí nghiệm thu tiếp tục do Scientific Charter v0.2 và protocol áp dụng cho từng nghiên cứu quy định.

## 6. Các tầng framework tương lai

Tầm nhìn framework là một môi trường nghiên cứu dùng được qua SDK và giao diện trực quan. Người dùng có thể xem bằng chứng, dựng cấu hình từ thành phần phù hợp, kiểm tra điều kiện hợp thành và theo dõi đánh đổi chất lượng–chi phí.

| Tầng | Vai trò dự kiến |
| --- | --- |
| Tương tác | **ICC Studio** là hướng UI để duyệt tri thức, lắp ghép cấu hình, xem điều kiện tương thích, thiết kế phép thử và đọc kết quả. **SDK** hỗ trợ mô tả, lưu phiên bản và tái tạo cấu hình bằng mã. |
| Thiết kế và phân tích | Biểu diễn cấu hình và hợp đồng, kiểm tra kiểu và ngữ nghĩa, mô tả quy trình học, phân tích tài nguyên và hỗ trợ đánh giá các lựa chọn. |
| Thành phần khoa học | Danh mục có phiên bản cho primitive, toán tử, tế bào có thể học, thuật toán và quy tắc hợp thành, cùng liên kết đến hợp đồng và bằng chứng. |
| Thực thi và nghiệm thu | Môi trường chạy trong phạm vi được cấp quyền, lưu cấu hình và dấu vết thực nghiệm, thực hiện đối chứng và tái lập phép đo. |
| Backend và tích hợp | Giao diện kết nối có thể xem xét cho thư viện huấn luyện, định dạng trao đổi mô hình, kho mô hình và nền tảng thực thi. Mỗi tích hợp cần nêu phạm vi tương thích và cách kiểm chứng. |

**ICC Scientific Knowledge Base** là nền tảng xuyên suốt. Từ một cấu hình trong Studio hay SDK, người dùng cần truy được đến claim, phương pháp, phiên bản thành phần, giới hạn và kết quả âm liên quan. Các tầng mô tả chức năng dự kiến. Việc chọn công nghệ, định dạng và nền tảng cụ thể sẽ được xem xét khi phạm vi và bằng chứng đủ rõ.

## 7. Quan hệ với roadmap và quản trị

Ánh xạ dưới đây minh họa loại tài sản có thể hình thành từ kết quả hợp lệ của roadmap hiện hữu. Điều kiện mở, phạm vi và tiêu chí đóng của từng phase tiếp tục lấy từ Scientific Charter v0.2 và quyết định có thẩm quyền.

| Phase hiện hữu | Tài sản dài hạn có thể hình thành |
| --- | --- |
| F0 — Foundations | Tri thức nền, hợp đồng tính toán, mô hình chi phí và phản ví dụ. |
| F1 — Primitive | Primitive tham chiếu cùng hồ sơ bằng chứng theo phạm vi. |
| F2 — Learnable cell | Khối có thể học và điều kiện đạt năng lực học được. |
| F3 — Composition | Quy tắc hợp thành và phép kiểm chứng năng lực qua chuỗi. |
| F4 — Temporal & transfer | Hợp đồng trạng thái, truy cập theo thời gian và điều kiện chuyển giao. |
| F5 — Model integration | Phương pháp thiết kế và hồ sơ kiểm chứng ở cấp mô hình. |
| F6 — Scaling | Phương pháp đo tài nguyên, đánh đổi chất lượng–chi phí và giới hạn mở rộng. |
| F7 — Extensions | Điều kiện tiếp nhận và bằng chứng cho cơ chế mở rộng. |

Phạm vi của V01 là tài liệu chiến lược. Nhánh chính thức tại mốc F0 và ứng viên PR02 là hai mốc tham chiếu độc lập. QA PR02 tiếp tục đánh giá ứng viên đặc tả hiện hữu. Mọi quyết định mở phase, sửa protocol, hiện thực framework, huấn luyện hoặc thực thi khoa học đều thuộc thẩm quyền phê duyệt hiện hành. Việc xem xét tính khả thi của framework trong tương lai cần dựa vào hợp đồng đã đủ rõ, bằng chứng tái lập và nhu cầu nghiên cứu cụ thể.

### Nguồn định vị và mốc khoa học

- [Trao đổi ICC chốt định vị chiến lược, Scientific LEGO và khẩu hiệu song ngữ](chatgpt-conversation://6b113b4e-8854-83ec-bb81-b22896eab76f)
- [Scientific Charter v0.2 và roadmap F0–F7 tại mốc F0 chính thức](https://github.com/minhtri22/icc/blob/190eaead46f0743ee61f6c1635b1368adb56b0af/docs/NEURAL_FOUNDATIONS_CHARTER_V02_TARGETED_SUCCESSOR_VI.md)
- [Biên bản nghiệm thu phân vai và điều kiện đóng F0](https://github.com/minhtri22/icc/blob/190eaead46f0743ee61f6c1635b1368adb56b0af/docs/ICC_F0_FINAL_DISTINCT_ACCEPTANCE_AND_CLOSEOUT_RECEIPT_V01_VI.md)
- [Ứng viên chính xác của đặc tả PR02 phục vụ QA](https://github.com/minhtri22/icc/blob/a79b370b6f9740a6a9b3f3cb1d1a345d98f3b2fd/docs/ICC_F1_CC03_REFERENCE_IMPLEMENTATION_ADMISSION_SPECIFICATION_V01_VI.md)
