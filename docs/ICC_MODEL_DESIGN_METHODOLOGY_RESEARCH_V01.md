# ICC — Nghiên cứu phương pháp luận thiết kế mô hình V01

**Định danh** `ICC_MODEL_DESIGN_METHODOLOGY_RESEARCH_V01`  
**Vai trò** Scientific Researcher — Model Design Methodology  
**Ngày** 04.12.2026 · **Trạng thái** Đề xuất độc lập để Owner xem xét

## 1. Kết luận và phạm vi

Một thiết kế nên bắt đầu bằng hành vi cần đạt và bằng chứng có thể bác bỏ claim. Hợp đồng đó xác định mô hình cần phân biệt thông tin gì, thực hiện phép tính nào và để lại trạng thái gì cho các bước sau. Từ đây mới chọn cơ chế đủ dùng, thiết kế cách học và xác lập điều kiện để so sánh toàn hệ. Quy tắc **Minimum Sufficient Mechanism (MSM)** ưu tiên ứng viên đơn giản đã đáp ứng các nghĩa vụ liên quan. Một cơ chế phức tạp hơn có chỗ đứng khi lợi ích chức năng, khả năng học, độ bền, khả năng hợp thành hoặc chi phí có dự đoán phân biệt và bằng chứng phù hợp. Kết luận về tính tối thiểu luôn gắn với lớp ứng viên, hợp đồng và ngân sách đã xét. [I01] [I02] [I03]

Đề xuất tám bước bên dưới chuyển nguyên tắc capability-first → contract-first → MSM thành một hồ sơ ra quyết định dùng được cho nhiều họ kiến trúc. Cùng một hợp đồng có thể đưa đến công thức cố định, MLP, hệ hồi quy, bộ truy xuất hoặc một tổ hợp khác. Information, Computation và Continuation là nghĩa vụ chức năng. Learning là quá trình hình thành năng lực ở cấp hệ. Giữ riêng claim về khả năng biểu diễn, khả năng thực hiện qua đường suy luận thật với đầu vào hợp lệ (*native competence*), năng lực thực sự thu nhận qua học, tiếp diễn, lợi thế so sánh và tính mới. [I01] [I02] [I03]

Phạm vi lần này là đọc, tổng hợp và lập luận lý thuyết song song với Work PR03. Toàn bộ ví dụ là minh họa trên giấy. Hồ sơ này chỉ được lưu cục bộ để Owner xem xét. Quyền quyết định phase và thực thi tiếp tục theo Charter và Owner. Rex chưa được giao điều phối toàn dự án. Nếu Owner quyết định công bố lên GitHub, đích là nhánh chỉ chứa tài liệu được tách từ canonical F0 `190eaead46f0743ee61f6c1635b1368adb56b0af`, với phạm vi công bố giới hạn ở nhánh đó. [I01] [I02] [I03]

### Cơ sở ICC đã đối chiếu

| Nguồn tại mốc cố định | Phần kế thừa cho phương pháp | Phạm vi bằng chứng |
| --- | --- | --- |
| Strategic Charter V01, `abfe2198e6b77fef3d171b682079dcf7b874f947` | §2 Scientific LEGO, §3 thiết kế và tối ưu, §4 Reflection/TRIA, §§5–7 vòng đời bằng chứng và các tầng tương lai. | Tầm nhìn chiến lược, với thẩm quyền hiện hành theo Scientific Charter. [I01] |
| Scientific Charter v0.2 và roadmap §07, `190eaead46f0743ee61f6c1635b1368adb56b0af` | §§03–04 A01–A09, MSM, điều kiện đủ và ngân sách thông tin. §§05–09 claim, thiết kế đối chứng, quản trị và roadmap. | Owner duyệt đúng phiên bản theo README và biên nhận. Header/footer trạng thái ứng viên của tài liệu là lịch sử. [I02] [I03] [I04] |
| F0.1–F0.2 | CC01–05, LG/V, K01–18 và IF01–50. K03/K08/K11 minh họa va chạm, yêu cầu truy vấn khác nhau và giới hạn nhận diện. IF21–40 và IF48–50 cho tiếp diễn, chính sách và sai số. | Nền tảng scoped cấp tác giả, với chứng minh và phản ví dụ theo giả thiết. Nghiệm thu F0 cấp phase giữ nguyên mức bằng chứng nguồn. [I03] [I05] [I06] |
| F0.3–F0.4 | CM28–47 cho hợp thành, đối chứng toàn lớp và oracle thông thường. LF01–30 cho khả năng nhận diện và thu nhận. LF31–50 cho hợp thành, chuyển giao và retention. | Có construction, cận và phản ví dụ theo miền. Các claim LG02–06 về học và tổng quát hóa chưa được xác lập thực nghiệm trong F0.4. [I03] [I07] [I08] |
| F0.5 và review phân vai | DC01–50 cho work/span, traffic, trạng thái sống, precision, chi phí vòng đời và Pareto. | Nghiệm thu scoped phần lý thuyết chi phí. DC45–46 cần construction đạt cận hoặc sai số được chứng nhận để suy tính đủ. Chi phí vật lý và B-scale cần bằng chứng riêng. [I09] [I10] |
| C-KTR, F0-R và phần tiếp nhận CH-EM A/E/B | KT01–12, quyết định KEEP roadmap, chính sách chỉ nhận phần bổ sung theo nguồn cố định. A/E/B cung cấp ví dụ về exposure thưa, mẫu phụ thuộc và trần oracle hữu hạn. | Bảo toàn scope và bằng chứng âm từng nguồn. 444 mục đăng ký trong hồ sơ F0.7 gồm cả mục điều kiện, âm và lịch sử. 91 tham chiếu tài sản có mức trưởng thành khác nhau. [I03] [I11] [I12] [I13] |
| F0.6 và F0.7 | Precode CC03 V02 được nghiệm thu tĩnh 14/14 nghĩa vụ. F0.7 ghi Owner chấp thuận `ACCEPTED_PASS_SCOPED` và kế thừa verdict Reviewer B, với điều kiện settlement riêng. | F0 cung cấp cơ sở khoa học scoped để đặt câu hỏi CC03. Nghiên cứu này xác nhận đọc đúng commit trên GitHub, kế thừa review theo vai trò, và chưa xác minh lại custody Machine‑1 hoặc kết thúc tác vụ settlement. Thẩm quyền chạy, năng lực native đã học, chuyển giao và lợi thế vật lý cần bằng chứng riêng. [I03] [I14] [I15] [I16] |

## 2. Prior art theo loại bằng chứng

Dùng bốn nhãn cho từng phát biểu của báo cáo. **[Đ]** là định lý, đồng nhất thức hoặc phản ví dụ có lập luận dưới giả thiết nêu rõ. **[T]** là phương pháp hoặc kết quả được hỗ trợ thực nghiệm trong thiết lập nguồn. **[K]** là quy tắc thiết kế, phân tích hoặc quản trị đề xuất, kể cả quy tắc có tiền lệ trong ngành. **[G]** là giả thuyết cần bằng chứng phân biệt. Đây là cách đọc bản nghiên cứu. Khi tái sử dụng một claim ICC, giữ nguyên phân loại gốc của Charter, gồm thuộc tính suy từ hiện thực, quan sát mô tả, hiệu ứng nhân quả scoped và nghiệm thu theo protocol. Một hash xác định hiện vật. Một verdict xác định nghĩa vụ đã được phân xử. [I02] [I03]

Tổng quan có chọn lọc theo câu hỏi MD01–MD08, dùng công trình gốc, trang tác giả hoặc trang nhà xuất bản. Các quy tắc áp dụng vào ICC ở cột cuối là suy luận của nghiên cứu này.

| Chủ đề | Kết quả ở nguồn | Hàm ý thiết kế và giới hạn chuyển giao |
| --- | --- | --- |
| Thiết kế theo yêu cầu | Van Lamsweerde trình bày cách khai triển mục tiêu thành yêu cầu và dùng một nghiên cứu tình huống. Marr phân tích mức tính toán, mức biểu diễn/thuật toán và mức hiện thực vật lý. [P01] [P02] | **[K]** Chốt hành vi, oracle và ranh giới tài nguyên trước topology. Ba mức phân tích của Marr và ba nghĩa vụ I/C/Continuation trả lời các câu hỏi khác nhau. |
| Đủ thông tin cho quyết định | Blackwell so sánh các thí nghiệm thống kê qua lớp bài toán quyết định. Trong thiết lập hữu hạn kinh điển, một kênh quan sát có thể thu được qua biến đổi ngẫu nhiên hậu xử lý của kênh kia tương ứng với thứ tự về độ hữu ích trong toàn bộ lớp quyết định xét. [P03] | **[Đ]** Thứ tự này có giả thiết về thí nghiệm và lớp quyết định. Với ICC, trước tiên khóa họ query, context và thông tin phụ hợp lệ. Hợp đồng exact tất định dùng điều kiện đồng nhất target trên từng lớp quan sát như §4. |
| Đủ cho tiếp diễn | Shalizi và Crutchfield nhóm quá khứ theo phân phối tương lai có điều kiện và chứng minh tính tối thiểu của causal states cho quy trình dự báo trong thiết lập của họ. [P04] | **[Đ]** trong bài toán dự báo nguồn. **[K]** Với ICC, xác định tương đương theo hành vi tương lai hợp lệ và chân trời. Hành động can thiệp, quyền chọn action, reset và truy vấn exact cần điều kiện riêng. |
| Chọn primitive và MSM | Deep Sets cho cấu trúc tổng hợp bất biến hoán vị. Định lý 2 nêu trường hợp vũ trụ đếm được và thảo luận riêng miền không đếm được với tập kích thước cố định. Các tác giả cũng thử trên nhiều tác vụ. DLinear cho thấy đối chứng tuyến tính đơn giản cạnh tranh mạnh trong các so sánh dự báo dài hạn của bài. [P05] [P06] | **[Đ]** Phát biểu biểu diễn giữ nguyên miền và giả thiết. **[T]** Kết quả dự báo giữ thiết lập nguồn. **[K]** Khai thác bất biến được bảo đảm bởi hợp đồng và đưa lớp thông thường đủ sức vào so sánh. MSM tổng quát trong báo cáo là quy tắc lựa chọn có giới hạn, chưa có định lý tối ưu toàn cục. |
| Hợp thành | Parnas so sánh cách phân rã phần mềm theo quyết định thiết kế cần che giấu với cách phân rã theo trình tự xử lý. [P07] | **[K]** Tách các giả thiết và bảo đảm tại giao diện. So sánh phương án tách với phương án hợp nhất khi ranh giới gây mất thông tin, tạo chi phí hoặc làm khó học. Kết quả phần mềm nguồn chưa định lượng khả năng học của neural composition. |
| Learning engineering và credit assignment | Werbos trình bày backpropagation through time theo quy tắc dây chuyền. Bengio, Simard và Frasconi phân tích khó khăn của gradient với phụ thuộc dài trong các thiết lập hồi quy của họ. RUDDER chứng minh tính chất phân phối lại reward dưới giả thiết của bài và báo cáo cải thiện trên một số tác vụ delayed reward. Lake và Baroni cho bằng chứng thực nghiệm về huấn luyện meta-learning hướng compositionality. [P08] [P09] [P10] [P11] | **[Đ]** Tính được gradient của đồ thị hợp lệ là một bảo đảm toán học. **[T]** Reward redistribution và meta-learning có kết quả theo miền nguồn. **[K]** Ghi đường assignment và kiểm khả năng nhận diện từ exposure. Mọi lợi ích khi thêm loss trung gian, curriculum hay quy tắc gán credit vào một contract ICC là **[G]** cho đến khi phân xử. |
| Tài nguyên và biên Pareto | Roofline mô hình hóa trần hiệu năng theo peak compute, bandwidth và operational intensity. MLPerf Inference minh họa đối chiếu hệ khác kiến trúc bằng kịch bản, mục tiêu chất lượng và điều kiện so sánh. Dodge và cộng sự cho thấy xếp hạng có thể đổi khi đổi ngân sách tìm hyperparameter. Hoffmann và cộng sự đo đánh đổi tham số–token trong thiết lập language modeling Transformer của họ. [P12] [P13] [P14] [P15] | **[K]** Khóa workload và chất lượng, tính cả chi phí tìm kiếm và vòng đời, dùng trần Roofline để định hướng giả thuyết nút thắt. **[T]** Các kết quả so sánh và scaling có phạm vi theo model, dữ liệu, hardware và cách đếm. Chỉ đưa số đo đúng điều kiện vào biên Pareto thực nghiệm của ICC. |
| Chẩn đoán và kiểm chứng độc lập | CheckList tìm lỗi theo hành vi bằng phép thử năng lực, bất biến và kỳ vọng hướng. Adebayo và cộng sự dùng randomization để phát hiện một số saliency map ít nhạy với mô hình hoặc dữ liệu. Dwork và cộng sự phân tích rủi ro thích nghi với holdout và chứng minh bảo đảm cho cơ chế cụ thể. Henderson và cộng sự minh họa độ biến thiên giữa các thiết lập deep RL. [P16] [P17] [P18] [P19] | **[T]** Các chẩn đoán có sức phân biệt trong thiết lập nguồn. **[Đ]** Bảo đảm holdout của Dwork có điều kiện riêng. **[K]** Tách bộ xác minh khỏi đường sinh kết quả, giữ sealed evidence và đo bất định theo đơn vị độc lập thực sự. Giữ nguyên chính sách TEST của ICC. |

## 3. Vòng lặp thiết kế và quyết định

**Capability contract → information/computation specification → candidate/competitive baseline → composition & learning plan → resource budget → qualification → failure localization → optimization & requalification.** Đây là tám công việc phân tích. Áp dụng mức chi tiết vừa đủ để phân xử claim. Trong nghiên cứu hiện tại, toàn bộ công việc dừng ở hợp đồng, lập luận và hồ sơ giấy. [I01] [I02] [I12]

| Bước | Công việc và deliverable | Quy tắc quyết định |
| --- | --- | --- |
| **1. Hợp đồng năng lực** | M1 ghi người dùng của output, họ tác vụ, miền, hành vi hợp lệ, yêu cầu bắt buộc, ngưỡng theo từng nghĩa vụ, comparator cần thiết và câu bác bỏ. | Claim chưa có target, miền, ngưỡng hoặc cách phân xử thì giữ ở mức giả thuyết. Tách yêu cầu chất lượng tuyệt đối, ưu thế so sánh và claim về cơ chế. |
| **2. Đặc tả thông tin và tính toán** | M2 ghi nguồn, observation, toán hạng, quyền truy cập nhân quả, biến đổi, invariants, precision và nghĩa vụ tiếp diễn áp dụng. Kèm construction, cận, phản ví dụ hoặc lý do `UNRESOLVED`. | Gặp va chạm làm target exact mâu thuẫn thì sửa observation hợp lệ hoặc đưa yêu cầu về đúng miền. Tăng capacity ở downstream vẫn giữ nguyên va chạm. Chỉ chọn trạng thái sau khi đã nêu câu hỏi tương lai cần trả lời. |
| **3. Ứng viên và đối chứng cạnh tranh** | M3 ghi cơ chế thông thường mạnh theo contract, ứng viên cấu trúc nếu có, đối chứng bác bỏ và oracle tham chiếu. Mỗi ứng viên có lý do, hợp đồng thành phần, dự đoán phân biệt và phí bổ sung. | Ưu tiên dùng lại bằng chứng hoặc thành phần đúng scope, sau đó cân nhắc adapter, rồi mới đặc tả thành phần mới nếu thiếu. Khi baseline đủ năng lực, giữ nó làm lựa chọn hợp lệ. Phần bổ sung cần claim riêng về lợi ích có thể đo hoặc chứng minh. |
| **4. Hợp thành và kế hoạch học** | M4 ghi giao diện, trạng thái và reset, luồng toán hạng, bất biến, gradient/credit, supervision, độ bao phủ ngữ nghĩa, kế hoạch giữ khả năng đã có và so sánh với cách học thông thường. | Kiểm mỗi điểm nối theo kiểu, ngữ nghĩa, miền thực tế do upstream sinh ra, và thời điểm cập nhật. Nếu nhiều quy tắc cùng giải thích supervision nhưng khác ở query yêu cầu, bổ sung bằng chứng nhận diện hợp lệ hoặc thu hẹp claim. |
| **5. Ngân sách tài nguyên** | M5 ghi chi phí lý thuyết, workload, điều kiện đo và giới hạn cứng. Phân bổ cho phát triển/tìm kiếm, huấn luyện, inference và duy trì nếu chúng ảnh hưởng kết luận. | Khóa so sánh trước khi có kết quả. Ưu tiên loại bằng cận khi vượt giới hạn cứng dưới giả thiết đúng. Phần còn thiếu bằng chứng khả thi ghi là ước lượng hoặc chưa xác định. |
| **6. Kiểm chứng và nghiệm thu theo phạm vi** | M6 ghi loại claim, protocol có thẩm quyền, nguồn bất biến, phép xác minh độc lập, cấu hình, tách dữ liệu, ngưỡng, đối chứng, độ bất định và verdict theo từng claim. | Năng lực có oracle, native đúng và native thu nhận được cần các trục kết luận riêng. Claim tích hợp dùng cùng phiên bản, cấu hình và checkpoint trên các nghĩa vụ đồng thời. Kết quả chỉ có hiệu lực trong protocol và quyền đã cấp. |
| **7. Định vị thất bại** | M7 ghi hiện tượng, giả thuyết cạnh tranh, nhân chứng hay phép phân xử định trước, tác động tới claim và bước cần quay lại. | Kiểm tính hợp lệ của bằng chứng trước khi quy kết. Khi có nhiều nguyên nhân phù hợp quan sát, ghi `UNRESOLVED` với phép phân xử còn thiếu. |
| **8. Tối ưu và kiểm chứng lại** | M8 ghi thay đổi, giả thuyết lợi ích, vector chất lượng–chi phí, phạm vi tác động, bằng chứng kế thừa và phần phải kiểm chứng lại. | Chỉ so Pareto giữa điểm đáp ứng ràng buộc chất lượng, tài nguyên và điều kiện tương ứng. Khi đổi nghĩa vụ hoặc quyền truy cập, tạo phiên bản hợp đồng. Khi đổi hiện thực, phân xử hồi quy các nghĩa vụ bị ảnh hưởng trước khi giữ thay đổi. |

Luồng quay lại phụ thuộc nguyên nhân. Thiếu thông tin quay về M1–M2. Lớp tính toán quá hẹp quay về M3. Mất toán hạng, thiếu supervision, khó tối ưu hoặc quên năng lực quay về M4. Trần chi phí quay về M3–M5. Cách xác minh chung lỗi với đường sinh kết quả quay về M6. Hồi quy từ tối ưu quay về hợp đồng liên quan, rồi mới cập nhật hồ sơ M8. [I02] [I06] [I07] [I08] [I09] [I11]

## 4. Điều kiện đủ và quy tắc chọn cơ chế

**Information. [Đ]** Với nguồn `s`, quan sát `z = φ(s)` và cùng thông tin phụ, context hợp lệ, tồn tại bộ đọc tất định exact cho mỗi query nếu và chỉ nếu mọi cặp nguồn có cùng `z` có cùng target ở query đó. Chiều cần suy từ cùng đầu vào của bộ đọc. Chiều đủ lấy target chung của mỗi lớp quan sát. Với sai số theo metric và dung sai `ε`, hai target cùng lớp cách nhau hơn `2ε` bác bỏ khả năng dùng chung một dự đoán đạt ngưỡng. Điều kiện đủ chung là giao các quả cầu dung sai của toàn bộ lớp có điểm chung thuộc miền output hợp lệ. Không thấy va chạm trên mẫu hữu hạn chỉ hỗ trợ phát biểu trên mẫu. [I02] [I06]

**Computation. [K]** Sau khi điều kiện thông tin có cơ sở, ghi quan hệ hoặc phép biến đổi cần tính, vị trí toán hạng và cách kiểm đối với từng loại lỗi. Chứng minh construction có thể đặt cận trên cho khả năng biểu diễn. Counterexample theo lớp ứng viên có thể loại một lớp cụ thể. Cả hai đều cần chỉ rõ comparator toàn hệ và interfaces. Tương đương đại số, tương đương hành vi, tương đương tập hàm trong lớp giới hạn, tương đương khả năng học và tương đương chi phí là các kết luận có nghĩa vụ riêng. [I05] [I07] [I11]

**Continuation. [Đ]** Định nghĩa hai nguồn tương đương hành vi tương lai khi chúng có cùng action hợp lệ và cùng chuỗi target theo các continuation hợp lệ đến chân trời `H`, kể cả bước hiện tại. Policy thích nghi dùng thông tin được hợp đồng cho phép và cùng thông tin ngoại sinh khi đối chiếu. Trạng thái đủ exact phải phân biệt mọi cặp thuộc hai lớp tương đương khác nhau. Để `φ` cảm sinh một transition rút gọn tự vận hành, mỗi lớp của `φ` còn cần cùng tập action và chuyển vào cùng lớp sau mỗi action/context chung. Hai điều kiện phục vụ hai claim riêng. Với miền đóng và một policy nhất quán trên lớp, có thể lặp transition này theo quy nạp. `H` hữu hạn có thể cần kiểu trạng thái theo số bước còn lại. [I02] [I06] [I07]

**Ngân sách thông tin và sai số. [Đ]** Nếu `N` lớp phải phân biệt và state tất định độ rộng cố định là nguồn duy nhất sau khi cố định thông tin phụ, cần ít nhất `ceil(log₂ N)` bit. Ghi rõ cận payload logic, construction đạt được nếu có, chi phí metadata và chi phí truy cập. Với composition xấp xỉ, dưới cùng lịch action, sai số cục bộ `ε`, transition Lipschitz `L` trên miền gồm cả hai quỹ đạo, thì `e_H ≤ L^H e_0 + ε Σ_{k=0}^{H−1} L^k`. Claim về policy có thể cần phân xử riêng nếu sai số làm đổi action. Claim về đúng quyết định cần margin nghiêm ngặt so với cận lỗi thích hợp và quy tắc xử lý tie. [I02] [I06] [I09] [I10]

**MSM và đối chứng. [K]** Lấy họ cơ chế thông thường có thông tin hợp lệ, đủ sức biểu diễn và được điều chỉnh trong ngân sách công bằng. Ví dụ có thể là ánh xạ tuyến tính có đặc trưng tương tác được khai báo, MLP, công thức tích lũy hoặc hệ truy xuất. Giữ quyền input, dữ liệu và budget tìm kiếm tương xứng với claim. Báo phần khác biệt ở exposure, preset, precision, checkpoint, cache, tốc độ và công sức tinh chỉnh. Với claim về thu nhận hoặc ích lợi cơ chế, xét độc lập các đối chứng thích hợp như khởi tạo/frozen, giản lược, thay thế toàn module, hoặc cải thiện baseline công bằng. Oracle có thể hữu ích để định vị trần thông tin/biểu diễn, với quyền truy cập được gắn nhãn riêng. Thêm tương tác, memory, routing hay cơ chế khác khi có mục tiêu chức năng rõ và dự đoán khác biệt. [I02] [I07] [I08] [I11] [P06] [P14]

## 5. Kỹ thuật học, kiểm chứng và tối ưu

### 5.1 Kế hoạch học và hợp thành

1. Ghi phần có sẵn, phần được cung cấp qua biểu diễn/supervision, phần cần thu nhận và phần phải sử dụng qua đường native. Với hợp thành `B(A(x))`, xác định miền của B trên đầu ra thực tế của A, những đại lượng A phải bảo toàn, quyền truy cập ở mỗi bước và sai số truyền qua. Ghi thứ tự đọc/ghi, reset và vòng đời trạng thái khi chúng có ảnh hưởng. [I02] [I07] [I08]
2. Tách hợp đồng suy luận với hợp đồng học. Ghi objective, cách bố trí exposure, những quan hệ hoặc tổ hợp quan trọng mà supervision phải phân biệt, lớp hàm và thiên kiến quy nạp. Lập sơ đồ đường truyền credit từ lỗi cuối tới tham số/trạng thái có thể thay đổi hành vi. Ghi điểm đứt do điều kiện số, saturation, định tuyến rời rạc, đoạn bị cắt gradient hoặc mục tiêu cạnh tranh. Mọi tín hiệu trung gian phải ghi provenance, quyền dùng và bias có thể tạo shortcut. [I08] [P08] [P09] [P10]
3. Trong protocol được duyệt về sau, tách kiểm tra khả năng tồn tại nghiệm, fit hợp lệ trong miền đã thấy, thu nhận native so với khởi tạo/frozen, rồi tổng quát hóa theo role/composition/horizon. Một loss chung giảm có thể che nghĩa vụ thành phần giảm. Đo riêng từng nghĩa vụ. Với chuyển giao, so nguồn liên quan với scratch và nguồn không liên quan khi cần phân biệt, dưới exposure và ngân sách tương ứng. Ghi cả chi phí nguồn, chi phí mục tiêu và retention trên các nghĩa vụ cũ. [I05] [I08] [I11] [P11]

### 5.2 Kiểm chứng và định vị thất bại

Chỉ định verifier từ đặc tả trước khi chấm. Mức độc lập cần phù hợp claim. Ví dụ, tính đúng ngữ nghĩa có thể kiểm bằng công thức độc lập hoặc nhân chứng có thể kiểm lại, và tính đúng số học bằng quy tắc tie, precision, overflow và cận lỗi đã khóa. Ghi phần dùng chung với đường sinh kết quả cùng khả năng chung lỗi. Với tiếp diễn, verifier cần đọc đầu ra bước sau và kiểm semantics trạng thái/reset. Với quy kết cơ chế, thêm đối chứng hoặc can thiệp có dự đoán trái nhau, rồi ghi giới hạn khi can thiệp làm đổi phân bố hoặc phá các thành phần khác. Trace và probe là bằng chứng bổ trợ ở cấp claim tương ứng. [I02] [I05] [I11] [P16] [P17]

| Quan sát | Phân xử thích hợp khi đã có quyền | Trở về |
| --- | --- | --- |
| Cùng observation, context, quyền truy cập và target xung đột | Nhân chứng va chạm exact hoặc bất khả thi theo khoảng sai số. Rà lại side information và điều kiện đo. | M1–M2, thiếu thông tin hoặc hợp đồng sai. |
| Oracle tham chiếu đủ nhưng lớp giới hạn thiếu | Nhân chứng tách lớp hoặc cận sai số dựa trên lớp toàn module, kể cả head và đường tắt hợp lệ. | M3, khả năng biểu diễn. |
| Có nghiệm nhưng native học thất bại | So kiểm tra nhận diện với fit trong miền, học so với khởi tạo, exposure theo ngữ nghĩa, điều kiện số và đường truyền credit. | M4, phân biệt tín hiệu, tối ưu và tính hợp lệ. |
| Đúng đơn lẻ nhưng sai qua chuỗi hoặc sau chuyển giao | Kiểm miền cảm sinh, biến còn cần ở downstream, reset/leakage, lỗi theo chân trời và retention từng nghĩa vụ. | M2/M4, giao diện, continuation hoặc transfer. |
| Điểm trung bình tốt nhưng nhóm, margin hoặc kiểm chứng fail | Rà nhóm tối thiểu và trường hợp đối nghịch, verifier, chính sách tổng hợp, đơn vị bất định và quyền dùng dữ liệu. | M1/M6, kết luận đúng mức phân giải. |
| Đúng năng lực nhưng vượt tài nguyên | Tách cost của thuật toán, lịch thực thi, traffic, state/activation, verification, retries và runtime. | M3–M5/M8, chọn thay đổi cần kiểm chứng lại. |

Ghi cả điều kiện làm mất giá trị bằng chứng như rò rỉ, không khớp phiên bản và đường xác minh có lỗi. Dùng verdict theo protocol đã khóa. Tách kết quả âm khoa học hợp lệ khỏi `INVALID`, `UNRESOLVED` và trường hợp dừng ngân sách. Khóa dữ liệu đánh giá và thông tin phản hồi để tránh điều chỉnh sau quan sát. Nếu có thí nghiệm được cấp riêng về sau, định nghĩa đơn vị độc lập và các mẫu được ghép cặp. Mẫu chung prefix hoặc nhiều trình bày của cùng đối tượng có thể tương quan. Báo kết quả theo nhóm và từng seed trong phạm vi thiết kế, cùng bất định phù hợp. [I02] [I03] [I13] [I14] [P18] [P19]

### 5.3 Ngân sách và Pareto

Khóa một workload có chân trời, batch/concurrency, tỷ lệ đọc/ghi, phân bố độ dài, precision, phần cứng/runtime và mục tiêu chất lượng. Hạch toán theo claim các lượng work/FLOPs và span, traffic/communication, tham số, persistent state, peak live/activation/optimizer memory, độ trễ và thông lượng, năng lượng nếu cần, exposure và số bước cập nhật, tìm kiếm, tổng chi phí huấn luyện và suy luận. Ghi chất lượng trước và sau tối ưu, kể cả nhóm quan trọng, ổn định, retention và hành vi qua chân trời. Tách cận dưới, chi phí construction, ước lượng và số đo. So sánh lý thuyết giữ quy ước đếm đồng nhất. So sánh vật lý cần điều kiện chạy tương ứng và tính chi phí chung cần thiết cho cơ chế. [I02] [I09] [I10] [P12] [P13] [P14]

Theo định nghĩa Pareto, với vector các đại lượng cần giảm nhỏ sau khi đổi dấu thước đo chất lượng phù hợp, `A` trội `B` khi mọi tọa độ của `A` không lớn hơn `B` và có ít nhất một tọa độ nhỏ hơn. Chỉ xét các điểm khả thi theo mọi giới hạn cứng. Biên phụ thuộc tập ứng viên, workload và ràng buộc. **[Đ]** Với ba vector chi phí minh họa `(1,4)`, `(3,3)`, `(4,1)`, cả ba đều không bị trội, nhưng `(3,3)` không tối ưu bất kỳ tổng trọng số không âm khác zero nào trên cả ba điểm. So với hai điểm kia cần đồng thời `2w₁ ≤ w₂` và `2w₂ ≤ w₁`, điều chỉ xảy ra khi hai trọng số bằng zero. Nếu cả hai chi phí đều có trần 3, `(3,3)` là lựa chọn khả thi duy nhất. **[K]** Dùng trần ngân sách và mức chất lượng tương ứng để so sánh. Với số đo nhiễu, ghi độ chênh có ý nghĩa, quy tắc bất định theo protocol và giữ `UNRESOLVED` nếu chưa đủ sức phân biệt. Owner chọn đánh đổi khi còn nhiều điểm đủ điều kiện. [I09] [I10] [P14]

Kiểm chứng lại theo phạm vi thay đổi. Đổi dtype/quantization ảnh hưởng hợp đồng số học và độ bền. Đổi cache hoặc state ảnh hưởng causal/reset/continuation. Đổi lịch ảnh hưởng thứ tự tính dấu phẩy động, chi phí và có thể ảnh hưởng output. Đổi objective hoặc exposure ảnh hưởng bằng chứng thu nhận và retention. Nếu có lập luận tương đương đủ mạnh thì ghi phiên bản, giả thiết và nghĩa vụ được kế thừa. Các claim còn lại cần bằng chứng đúng phiên bản trước khi nâng mức nghiệm thu. [I02] [I06] [I08] [I09] [I10]

## 6. Mẫu hồ sơ dùng lại

Các mẫu dưới đây gộp được vào hồ sơ hiện có. Dùng ID của claim và nguồn chính thức để dẫn về dữ liệu gốc. Với trường cần thiết nhưng chưa biết, ghi `UNRESOLVED`, lý do và nghĩa vụ còn thiếu. Với trường không áp dụng, ghi điều kiện khiến trường đó không phát sinh. [I01] [I02] [I12]

| Mẫu | Trường tối thiểu để điền |
| --- | --- |
| **M1 — Capability contract** | `Claim ID / phiên bản` · `người dùng output` · `miền và tình huống loại trừ` · `input/output, sai số, ngưỡng và nhóm bắt buộc` · `distribution shift dự kiến` · `falsifier và mức bằng chứng yêu cầu` · `owner/phạm vi quyền`. |
| **M2 — Information/computation contract** | `nguồn Ω → observation φ → target/query Q` · `legal context, side information, precision` · `transition, action availability, policy, horizon, reset/terminal nếu áp dụng` · `invariant/protected quantity` · `collision/cận/construction và giả thiết` · `trách nhiệm kiểm chứng`. |
| **M3 — Hợp đồng primitive và phiếu so sánh** | `ứng viên/phiên bản, tài sản tái dùng hay adapter` · `vai trò chức năng và kiểu/ngữ nghĩa giao diện` · `giả thiết đầu vào, bảo đảm đầu ra, trạng thái và lỗi khi vượt miền` · `đối chứng thông thường, đối chứng chẩn đoán, oracle` · `dự đoán phân biệt, phạm vi bằng chứng, phụ phí và giới hạn đã biết`. |
| **M4 — Hợp thành và learning plan** | `đồ thị data/state và điểm nối assume→guarantee` · `vai trò cố định/học, objective và đường credit` · `exposure, hỗ trợ nhận diện, quyền dùng supervision` · `bất định, so sánh khởi tạo/frozen và controls` · `điều kiện generalization, reset và retention` · `tác động đối với hợp đồng sau khi ghép`. |
| **M5 — Resource contract** | `workload, môi trường, precision, đơn vị đo` · `trần cứng từng tài nguyên và điều kiện dừng` · `cận / construction / ước lượng / số đo` · `chi phí tìm kiếm, học, suy luận, kiểm chứng, bảo trì theo phạm vi` · `chất lượng tối thiểu và so sánh Pareto`. |
| **M6 — Phiếu claim–evidence và qualification** | `claim, loại, giả thiết, scope` · `pin hiện vật/checkpoint, quyền dữ liệu và protocol` · `oracle, native, learned, continuation, cost theo claim` · `verifier, phần dùng chung và đối chứng phân biệt` · `đơn vị phân tích, ngưỡng và bất định` · `verdict, Reviewer và quyết định Owner nếu áp dụng`. |
| **M7 — Phiếu định vị thất bại** | `hiện tượng, phạm vi, điều kiện tái xuất hiện` · `tính hợp lệ của bằng chứng` · `nguyên nhân cạnh tranh và nhân chứng phân biệt` · `kết quả âm hoặc unresolved` · `tác động tới claim và mục cần xem lại`. |
| **M8 — Phiếu thay đổi và requalification** | `phiên bản trước/sau và nguyên nhân thay đổi` · `lợi ích dự đoán, chi phí và điểm so sánh` · `hợp đồng/checkpoint/miền bị ảnh hưởng` · `căn cứ kế thừa, phép kiểm hồi quy và kết quả` · `quyết định giữ, quay lại hay để unresolved`. |

Hồ sơ tối thiểu cho một claim lý thuyết có thể gồm hợp đồng, chứng minh hoặc phản ví dụ và giới hạn. Hồ sơ cho claim thu nhận, hiệu năng vật lý hoặc tích hợp cần thêm evidence theo loại claim. Ví dụ, claim về tính đúng chức năng của một primitive có thể dùng lập luận exact, trong khi claim về throughput cần workload và điều kiện đo đã khóa. Mẫu nào lặp thông tin đã có thì dẫn về hiện vật đã cố định. [I02] [I12] [I15]

## 7. Hai ví dụ trên giấy

Ví dụ dưới đây dùng ký hiệu và nhân chứng đại số để diễn giải mẫu hồ sơ. Chúng không phải precode, fixture, roster, thiết kế split hay đề nghị thực thi. Tất cả kết luận là phân tích có điều kiện hoặc dự đoán.

### 7.1 Phép tính có điều kiện trên hai bit

**M1–M2.** Cần output exact một bit, với `a,b,c` là bit hợp lệ. Nếu `c=0`, output là XOR của `a,b`. Nếu `c=1`, output là AND. Stateless, dung sai 0. **[Đ]** Với cùng `(a,b)=(1,0)`, hai context đòi output 1 và 0. Observation chỉ chứa `(a,b)` gây va chạm. Đưa `c` vào observation giải quyết trở ngại này trong contract, khi quyền inference cho phép đọc `c`. Với `c=0`, XOR không phân tách được bằng một ngưỡng affine trên hai bit thô. Hai điểm dương và hai điểm âm có cùng trung điểm, nên một hyperplane không thể tách chúng với quyết định exact nhất quán. Đây là cận của lớp đã nêu. [I05] [I06] [I07]

**M3–M5.** Oracle giấy lấy trực tiếp định nghĩa XOR/AND. Một construction thông thường dùng phép nhân trên bit và biểu thức `(1−c)(a+b−2ab)+cab`. Lớp ứng viên học có thể là ánh xạ trên đặc trưng tương tác khai báo hoặc MLP nhỏ trên ba bit hợp lệ. Đối chứng bỏ context kiểm trở ngại thông tin. Đối chứng thông thường giữ cùng quyền vào, rồi ghi riêng tri thức tiên nghiệm đã đưa vào đặc trưng. Nếu claim là học quy luật từ supervision, việc thiếu thông tin phân biệt XOR với OR tại đầu vào `(1,1)` giữ cả hai giả thuyết khả dĩ trong miền `c=0`. **[G]** Tương tác được cấu trúc sẵn có thể giảm effort học dưới một hợp đồng exposure nhất định. Chi phí kiểm tra về sau gồm cả formation của các đặc trưng. [I05] [I07] [I08]

**M6–M8.** Verifier trên giấy tách hai điều kiện logic theo `c`, kiểm output và ràng buộc binary. Với claim thu nhận, logic tham chiếu xác minh đáp án, còn bằng chứng thu nhận cần protocol riêng. Nếu lớp đủ biểu diễn mà thiết kế học thiếu tín hiệu phân biệt, quay về M4. Nếu mô hình mới giữ hành vi nhưng giảm số phép tính theo cách đếm, ghi lợi ích là phân tích, rồi giữ claim chi phí runtime ở trạng thái chưa đo. [I05] [I08] [I09] [I11]

### 7.2 Cùng đáp án hiện tại, khác truy vấn tương lai

**M1–M2.** Nguồn là hai bit `x₁,x₂` đi vào tuần tự và hết quyền đọc sau khi tiếp nhận. Tại thời điểm xem xét, người dùng hỏi parity. Ở bước sau, người dùng có thể chỉ định bất kỳ một chỉ số và yêu cầu đọc đúng bit đó. Chỉ số đến sau khi state đã được tạo. Reset bắt đầu phiên mới. **[Đ]** State parity là đủ cho query hiện tại, nhưng `01` và `10` có cùng parity và khác output ở truy vấn chỉ số 1. Mọi cặp trong bốn lịch sử đều phân biệt được bằng ít nhất một query chỉ số. Với state tất định độ rộng cố định và không side information mang payload nguồn, cần tối thiểu hai bit payload sau lần ghi thứ hai. Giữ hai bit đạt cận payload trong thiết lập này. Điều khiển thứ tự, metadata, reset và truy cập có thể phát sinh chi phí riêng. [I05] [I06] [I07] [I09]

**M3–M5.** Hai cơ chế tham chiếu thông thường là bộ tích lũy XOR cho contract parity và giữ trực tiếp hai bit cho contract mở rộng. Một ứng viên xấp xỉ chỉ có thể được xem xét nếu Owner thay đổi hợp đồng, chẳng hạn cho phép sai số xác suất theo distribution cụ thể. Tách interface ghi và đọc theo payload, thời điểm, quyền truy cập và invalid/reset semantics. Nếu hệ phải học, thêm hợp đồng cho cách thu nhận update và selection. Construction exact cố định xác lập tính khả thi của chức năng theo giả thiết. Claim learned vẫn cần bằng chứng riêng. [I02] [I07] [I08]

**M6–M8.** Verifier độc lập dùng quan hệ giữa lịch sử hợp lệ và đáp án để kiểm parity, delayed read và reset. Thất bại delayed read ở state parity được giải thích bằng nhân chứng va chạm, nên quay về M2. Nếu đổi lưu trực tiếp sang một mã hai bit khả nghịch, lập luận tương đương cần bao gồm phép giải mã, vị trí và reset theo mọi bước liên quan. Ghi tác động chi phí đọc/ghi và phần chưa biết về runtime. [I05] [I06] [I09] [I11]

## 8. Ánh xạ vào roadmap hiện hành

Charter §07 xác định sequence, điều kiện mở và tiêu chí đóng. Bảng dưới chỉ nêu hồ sơ nào có thể hỗ trợ loại câu hỏi đã có ở từng phase. Một hồ sơ có thể hữu ích ở nhiều phase. Scope sớm phụ thuộc câu hỏi được duyệt trong phase đang mở và quyền thực thi tương ứng. [I02] [I03] [I12] [I16]

| Phase Charter | Hồ sơ phương pháp luận có thể dùng | Ranh giới của mapping |
| --- | --- | --- |
| **F0 — Foundations** | M1–M3, M5–M6 ở mức thiết kế, cận và phản ví dụ. Kế thừa CC, K, IF, CM, LF, DC và precode exact. | Sẵn sàng đặt câu hỏi có thể bác bỏ theo phạm vi đã nghiệm thu. [I03] [I05] [I14] |
| **F1 — Primitive** | M2–M3 và M5–M7 cho candidate/reference, lawful observation, competence/equivalence/advantage theo đúng claim. | CC03 V02 là câu hỏi hẹp đã được F0 chấp thuận tĩnh. PR03 có phạm vi riêng. Hồ sơ này dùng CC03 làm dẫn chiếu về cách đặc tả, với hai ví dụ khác để minh họa. [I03] [I14] [I15] |
| **F2 — Learnable cell** | M4–M7 cho native acquisition, đối chứng thu nhận, held-out, ngân sách và ổn định. | Chỉ kế thừa các phần F1 đúng phạm vi. Khi scope yêu cầu, learned competence cần kết quả tái lập từ đầu vào hợp lệ. [I02] [I08] [I16] |
| **F3 — Composition** | M2, M4, M6–M8 cho hợp đồng nối, joint behavior, protected payload, hợp thành mới và độ sâu. | Bằng chứng toàn chuỗi giữ nguyên cấu hình và nghĩa vụ downstream. [I02] [I07] [I08] |
| **F4 — Temporal & transfer** | M1–M8 theo nhu cầu state, delayed query, reset, source→target, retention và chi phí trạng thái. | Contract xác định khi nào cần state. Chuyển giao cần đối chứng riêng và bằng chứng trên đích. [I02] [I06] [I08] [I16] |
| **F5 — Model integration** | M4–M8 cho các claim cấp mô hình, mục tiêu ngôn ngữ native, generation, logic/reasoning, ổn định và hồi quy đa năng lực. | Verifier đúng claim và bằng chứng đồng thời trên hệ tích hợp. [I01] [I02] [I16] |
| **F6 — Scaling** | M5–M8 cho đường chất lượng–chi phí theo quy mô, thực thi, precision, giao tiếp và ổn định. | Mỗi bước mở rộng cần bằng chứng và quyền phù hợp. Công thức lý thuyết chỉ hỗ trợ dự đoán. [I02] [I09] [I10] |
| **F7 — Extensions** | M1–M3 và M5–M8 cho giả thuyết tăng thêm, đối chứng, Pareto và kiểm chứng lại. | Lợi ích có điều kiện và hồi quy đã phân xử là cơ sở giữ phần mở rộng. [I02] [I12] [I16] |

### ICC, Reflection và TRIA

| Chương trình | Đơn vị đóng góp và phạm vi nghiệm thu |
| --- | --- |
| **ICC** | Nguyên lý, primitive, hợp đồng hợp thành và phương pháp thiết kế. Hợp đồng và bằng chứng gắn với claim có thể mang sang họ kiến trúc khác khi giả thiết tương thích. Mô hình tham chiếu phục vụ phân xử cơ chế. |
| **Reflection / Reflection R4** | Một hệ AI nhận thức tích hợp. Giá trị của một cơ chế ICC đối với Reflection được phân xử trên cấu hình hệ đích, bằng yêu cầu tích hợp, chất lượng, bảo đảm hệ thống và hồi quy của Reflection. Reflection cũng có thể cung cấp bài toán và phản ví dụ cho ICC. |
| **TRIA** | Một hướng hệ neural với câu hỏi và kiến trúc riêng. TRIA có thể là môi trường đối chiếu giới hạn chuyển giao. Nhóm tiếp nhận xác định phạm vi áp dụng và protocol nghiệm thu trên kiến trúc của mình. |

Mỗi lần chuyển giao ghi claim và pin nguồn, điều kiện khác đi ở kiến trúc đích, nghĩa vụ có thể kế thừa và bằng chứng còn thiếu. Việc tiếp nhận kỹ thuật và công bố kết luận liên dự án cần quyết định riêng theo thẩm quyền. [I01] [I11] [I12] [I16]

## 9. Giới hạn và câu hỏi mở

Tổng quan prior art là khảo cứu có chọn lọc. Mức bao phủ đủ để hình thành đề xuất và chỉ ra các điều kiện áp dụng, còn tuyên bố ưu tiên học thuật hoặc tính mới cần rà soát chuyên biệt. Bằng chứng ICC được đọc qua tài liệu pinned, hồ sơ accepted và giới hạn nguyên gốc. Tình trạng settlement Machine‑1 và terminal ở mốc F0.7 chưa được kiểm chứng độc lập trong nghiên cứu này. Đề xuất chưa có số đo native/learned, khả năng chuyển giao đa kiến trúc, độ hiệu quả vật lý hoặc validation của cả quy trình. Các ví dụ chỉ chứng minh các mệnh đề hẹp dưới giả thiết đã nêu. Đặc biệt, việc ICC ghi nhận kết quả âm A/E/B với exposure thưa và các trần oracle theo đường truy xuất giới hạn chỉ hỗ trợ diễn giải trong phạm vi đã nghiệm thu. [I03] [I10] [I13] [I16]

| Câu hỏi nghiên cứu mở | Điều cần phân biệt trong nghiên cứu tương lai, nếu có thẩm quyền |
| --- | --- |
| **Đủ thông tin xấp xỉ đến đâu khi policy thích nghi? [G]** | Cần điều kiện đủ kiểm được cho cả sai số output và thay đổi action, hoặc phản ví dụ chỉ giới hạn của cận cùng lịch. Liên quan U3 và IF48–50. [I06] [I16] |
| **Khi nào đủ thông tin trở thành khả năng truy cập và sử dụng native? [G]** | Tách capacity, readout qua oracle, thu nhận từ input hợp lệ và sử dụng nhân quả ở downstream. Cần lớp comparator và phép phân xử riêng. Liên quan U1 và U-KT01/02. [I11] [I14] [I16] |
| **Cấu trúc chia sẻ hay tín hiệu credit nào đem lại lợi ích thực? [G]** | Phân biệt lợi ích thu nhận với prior đưa sẵn vào feature, exposure hoặc ngân sách tìm kiếm. Xét tổng quát hóa structure và khả năng chuyển giao cùng retention. Liên quan U2, U-KT02/04 và H-S. [I08] [I11] [I16] |
| **Khi nào ranh giới hợp thành đủ để dự đoán đúng toàn hệ? [G]** | Xác định điều kiện đủ cho substitution, bảo toàn payload và cả miền do upstream sinh ra. Phân biệt hạn chế biểu diễn, trạng thái reachable và nhiễu từ tối ưu chung. Liên quan U3 và U-KT03/04. [I07] [I08] [I11] [I16] |
| **Lợi ích Pareto có bền theo workload và chi phí vòng đời? [G]** | Phân biệt hiệu quả theo cách đếm với traffic, độ trễ, chi phí duy trì tốc độ học và chất lượng khi mở rộng. Liên quan U4 và H-E. [I09] [I10] [I16] |
| **Mức độc lập nào đủ cho từng loại claim? [G]** | Tìm cách xác minh tính đúng, quy kết cơ chế và hiệu lực của phép phân xử dưới các kiểu chung lỗi khác nhau, với công sức phù hợp claim. Liên quan U5/U6 và A08. [I02] [I11] [I14] [I16] |

## 10. Nguồn trích dẫn

### Hồ sơ ICC đã cố định

- [I01] · Strategic Charter V01, commit chính xác theo yêu cầu.
- [I02] · Scientific Charter v0.2 §§01–09, roadmap tại §07, bản có nguyên trạng header lịch sử.
- [I03] · Biên nhận distinct acceptance F0.7, `ACCEPTED_PASS_SCOPED`, điều kiện settlement và giới hạn thẩm quyền.
- [I04] · README tại canonical F0, có xác nhận Owner duyệt đúng phiên bản Charter.
- [I05] · F0.1, Foundational Computation Contract Register.
- [I06] · F0.2, Information Foundations.
- [I07] · F0.3, Computational Mechanisms.
- [I08] · F0.4, Learning & Composition Feasibility.
- [I09] · F0.5, Dataflow, Cost & Scaling.
- [I10] · F0.5, Distinct Scientific Closeout Review.
- [I11] · C-KTR, tổng hợp khoa học và chuyển giao liên dự án KT01–KT12.
- [I12] · F0-R, Formal Closeout Receipt, KEEP Charter/roadmap và nguyên tắc tiếp nhận phần bổ sung.
- [I13] · Biên nhận khoa học CH-EM V0.3.1 A/E/B, bằng chứng âm và điều kiện chuyển giao.
- [I14] · CC03 Scientific Precode V02.
- [I15] · F0.6, Formal Acceptance & Closeout Receipt, nghiệm thu đặc tả tĩnh.
- [I16] · F0.7, Final Closeout Dossier, §§2–3 độ trưởng thành bằng chứng, §5 câu hỏi mở, §§6–8 bàn giao và reservations.

### Công trình học thuật

- [P01] · Axel van Lamsweerde (2001). *Goal-Oriented Requirements Engineering: A Guided Tour*. Fifth IEEE International Symposium on Requirements Engineering.
- [P02] · David Marr (1982, tái bản MIT Press 2010). *Vision: A Computational Investigation into the Human Representation and Processing of Visual Information*.
- [P03] · David Blackwell (1953). *Equivalent Comparisons of Experiments*. Annals of Mathematical Statistics 24(2), 265–272.
- [P04] · Cosma R. Shalizi và James P. Crutchfield (2001). *Computational Mechanics: Pattern and Prediction, Structure and Simplicity*. Journal of Statistical Physics 104.
- [P05] · Manzil Zaheer và cộng sự (2017). *Deep Sets*. NeurIPS. Định lý 2 và Phụ lục A trong bản tác giả.
- [P06] · Ailing Zeng, Muxi Chen, Lei Zhang và Qiang Xu (2023). *Are Transformers Effective for Time Series Forecasting?* AAAI.
- [P07] · David L. Parnas (1972). *On the Criteria To Be Used in Decomposing Systems into Modules*. Communications of the ACM 15(12).
- [P08] · Paul J. Werbos (1990). *Backpropagation Through Time: What It Does and How to Do It*. Proceedings of the IEEE 78(10), 1550–1560.
- [P09] · Yoshua Bengio, Patrice Simard và Paolo Frasconi (1994). *Learning Long-Term Dependencies with Gradient Descent Is Difficult*. IEEE Transactions on Neural Networks 5(2), 157–166.
- [P10] · José A. Arjona-Medina và cộng sự (2019). *RUDDER: Return Decomposition for Delayed Rewards*. NeurIPS.
- [P11] · Brenden M. Lake và Marco Baroni (2023). *Human-like Systematic Generalization Through a Meta-Learning Neural Network*. Nature 623, 115–121.
- [P12] · Samuel Williams, Andrew Waterman và David Patterson (2009). *Roofline: An Insightful Visual Performance Model for Multicore Architectures*. Communications of the ACM 52(4).
- [P13] · Vijay Janapa Reddi và cộng sự (2020). *MLPerf Inference Benchmark*. ISCA.
- [P14] · Jesse Dodge và cộng sự (2019). *Show Your Work: Improved Reporting of Experimental Results*. EMNLP-IJCNLP.
- [P15] · Jordan Hoffmann và cộng sự (2022). *Training Compute-Optimal Large Language Models*. NeurIPS.
- [P16] · Marco Tulio Ribeiro, Tongshuang Wu, Carlos Guestrin và Sameer Singh (2020). *Beyond Accuracy: Behavioral Testing of NLP Models with CheckList*. ACL.
- [P17] · Julius Adebayo và cộng sự (2018). *Sanity Checks for Saliency Maps*. NeurIPS.
- [P18] · Cynthia Dwork và cộng sự (2015). *Generalization in Adaptive Data Analysis and Holdout Reuse*. NeurIPS.
- [P19] · Peter Henderson và cộng sự (2018). *Deep Reinforcement Learning That Matters*. AAAI.

[I01]: https://github.com/minhtri22/icc/blob/abfe2198e6b77fef3d171b682079dcf7b874f947/docs/ICC_STRATEGIC_VISION_AND_FRAMEWORK_EVOLUTION_CHARTER_V01.md
[I02]: https://github.com/minhtri22/icc/blob/190eaead46f0743ee61f6c1635b1368adb56b0af/docs/NEURAL_FOUNDATIONS_CHARTER_V02_TARGETED_SUCCESSOR_VI.md
[I03]: https://github.com/minhtri22/icc/blob/190eaead46f0743ee61f6c1635b1368adb56b0af/docs/ICC_F0_FINAL_DISTINCT_ACCEPTANCE_AND_CLOSEOUT_RECEIPT_V01_VI.md
[I04]: https://github.com/minhtri22/icc/blob/190eaead46f0743ee61f6c1635b1368adb56b0af/README.md
[I05]: https://github.com/minhtri22/icc/blob/190eaead46f0743ee61f6c1635b1368adb56b0af/docs/F0.1.md
[I06]: https://github.com/minhtri22/icc/blob/190eaead46f0743ee61f6c1635b1368adb56b0af/docs/F0.2.md
[I07]: https://github.com/minhtri22/icc/blob/190eaead46f0743ee61f6c1635b1368adb56b0af/docs/F0.3.md
[I08]: https://github.com/minhtri22/icc/blob/190eaead46f0743ee61f6c1635b1368adb56b0af/docs/F0.4.md
[I09]: https://github.com/minhtri22/icc/blob/190eaead46f0743ee61f6c1635b1368adb56b0af/docs/F0.5.md
[I10]: https://github.com/minhtri22/icc/blob/190eaead46f0743ee61f6c1635b1368adb56b0af/docs/reviews/ICC_F0_5_DISTINCT_SCIENTIFIC_CLOSEOUT_REVIEW.json
[I11]: https://github.com/minhtri22/icc/blob/190eaead46f0743ee61f6c1635b1368adb56b0af/docs/ICC_C_KTR_SCIENTIFIC_SYNTHESIS_AND_KNOWLEDGE_REGISTER_V01_VI.md
[I12]: https://github.com/minhtri22/icc/blob/190eaead46f0743ee61f6c1635b1368adb56b0af/docs/ICC_F0_R_FORMAL_CLOSEOUT_RECEIPT_V01_VI.md
[I13]: https://github.com/minhtri22/icc/blob/190eaead46f0743ee61f6c1635b1368adb56b0af/docs/ICC_CH_EM_V031_AEB_RECIPIENT_INTAKE_RECEIPT_V01_VI.md
[I14]: https://github.com/minhtri22/icc/blob/190eaead46f0743ee61f6c1635b1368adb56b0af/docs/ICC_F0_6_CC03_SCIENTIFIC_PRECODE_V02_VI.md
[I15]: https://github.com/minhtri22/icc/blob/190eaead46f0743ee61f6c1635b1368adb56b0af/docs/ICC_F0_6_CC03_PRECODE_FORMAL_ACCEPTANCE_AND_CLOSEOUT_RECEIPT_V01_VI.md
[I16]: https://github.com/minhtri22/icc/blob/190eaead46f0743ee61f6c1635b1368adb56b0af/docs/ICC_F0_FINAL_CLOSEOUT_DOSSIER_V01_VI.md
[P01]: https://doi.org/10.1109/ISRE.2001.948567
[P02]: https://mitpress.mit.edu/9780262514620/vision/
[P03]: https://doi.org/10.1214/aoms/1177729032
[P04]: https://arxiv.org/abs/cond-mat/9907176
[P05]: https://arxiv.org/html/1703.06114
[P06]: https://arxiv.org/abs/2205.13504
[P07]: https://doi.org/10.1145/361598.361623
[P08]: https://doi.org/10.1109/5.58337
[P09]: https://doi.org/10.1109/72.279181
[P10]: https://arxiv.org/abs/1806.07857
[P11]: https://doi.org/10.1038/s41586-023-06668-3
[P12]: https://doi.org/10.1145/1498765.1498785
[P13]: https://arxiv.org/abs/1911.02549
[P14]: https://aclanthology.org/D19-1224/
[P15]: https://arxiv.org/abs/2203.15556
[P16]: https://aclanthology.org/2020.acl-main.442/
[P17]: https://arxiv.org/abs/1810.03292
[P18]: https://arxiv.org/abs/1506.02629
[P19]: https://arxiv.org/abs/1709.06560

## 11. Bước tiếp theo duy nhất

Owner xem xét bản V01 và quyết định có chấp thuận nó làm tài liệu tham khảo phương pháp luận của ICC hay không.
