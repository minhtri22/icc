# ICC — Chương trình kiến trúc mở hướng B-scale V01 (ĐỀ XUẤT)

Ngày 2026-12-19 (ICT). Vai trò: Author tiếp nhận dự án theo chỉ đạo Owner: đưa ra cách thay đổi, cho phép thay đổi cả kiến trúc, để đạt mục tiêu B-scale, và **không khóa kiến trúc cho tới khi đạt đủ 9 tiên đề A01–A09**.
Parent: `origin/main` aa25968; kết quả F5 mới nhất trên nhánh `research/f5-nsi01-design-v01` @030c0b9 (127 lineage IDs).
**Trạng thái: PROPOSED — CHỜ OWNER DUYỆT.** Tài liệu này không sửa Charter v0.2, lineage, receipt hoặc tiêu chí F0–F7. Nó không mở F6, không cấp quyền implementation/TRAIN/TEST và không khóa kiến trúc. Các con số ngân sách bên dưới là đề xuất, chỉ có hiệu lực khi Owner duyệt trong prereg của từng đợt.

## 1. Chẩn đoán: vì sao cần đổi hướng

| # | Phát hiện từ evidence đã kết toán | Hệ quả thiết kế |
|---|---|---|
| D1 | Lõi đúng, giao diện sai. B306 đạt exact trên input typed (LC01, CP01, TS01, NSI01-K01). Mọi phép thử native từ token thô đều FAIL (MI01-K01…K07, NSI01-K02/K03, K47). Chỉ thay đồng thời value+role+operator mới khôi phục được (K18, K27). | Đầu tư chính phải vào **hình thành binding** từ token, không phải lõi tính toán. |
| D2 | Bất định danh tính nằm ở hợp đồng dữ liệu. Miền tí hon với token danh tính cố định (384–386 dòng TRAIN, 4 vai trò, 4 toán tử) để lại version space rộng: hai nghiệm cùng exact TRAIN lệch 362/768 trên held-out (K41). Thêm dòng separating thủ công chỉ loại được một họ shortcut và vẫn FAIL thực nghiệm (K44–K47). | Giải bất định bằng **phân phối dữ liệu**: sinh thủ tục, ngẫu nhiên hóa ký hiệu theo episode, trục độ khó. Không chèn từng dòng separating. |
| D3 | Kiến trúc bottom-up hiện tại không mở rộng được. B306 gắn cứng 4 payload và 4 toán tử Boolean. `E_id` của KF-RB01 tra bảng theo token, nên không thể tổng quát hóa sang danh tính chưa thấy. F3/F4 chỉ chạy với schedule/control cấp từ ngoài. | Giữ **nguyên lý** đã chứng minh (routing chọn toán hạng → quy tắc dùng chung, continuation tường minh, RESET), nhưng hiện thực bằng thành phần tham số hóa theo nội dung, mở rộng được. |
| D4 | Quy trình chậm. Mỗi giả thuyết một thực nghiệm one-shot, không có DEV, và chuỗi chẩn đoán hồi cứu dài trên cùng các checkpoint nhỏ (khoảng 85 mục từ MI01 tới nay). Charter §06 cho phép DEV để chọn mô hình, nhưng ICC chưa dùng. | Thêm tầng Exploration có DEV và ngân sách theo đợt. Thêm quy tắc dừng chẩn đoán. Confirmation giữ nghiêm ngặt như cũ. |
| D5 | Chưa có đường tới B-scale: chưa có đường cong scale, chưa có ứng viên huấn luyện song song được, chưa có nguồn dữ liệu đủ lớn, chưa so với baseline thông thường ở cùng compute. | Đặt **thang scale có cổng** ngay từ đầu, với baseline thông thường ở mọi nấc. |

## 2. Luận điểm chiến lược

1. Cell Boolean nhỏ không đưa ICC tới B-scale. Giá trị ICC có thể tạo ra là **một họ kiến trúc thỏa 9 tiên đề ở chi phí cạnh tranh**. Ba nhóm cần nhấn mạnh:
   - A04: selectivity và isolation.
   - A05: future-computation sufficiency, tổng quát hóa theo độ sâu, độ dài và độ trễ.
   - A02/A07: trạng thái vừa đủ và tiết kiệm.
2. Đây là các vùng mà prior art ghi nhận mô hình thông thường còn yếu: state tracking, length/depth generalization, systematic compositionality. Prior art cần đối chiếu ở mức cơ chế (không phải benchmark matched và không phải claim novelty):
   - Merrill, Petty, Sabharwal 2024, *The Illusion of State in State-Space Models*.
   - Delétang et al. 2023, *Neural Networks and the Chomsky Hierarchy*.
   - Lake & Baroni 2023, *Human-like systematic generalization through a meta-learning neural network*.
3. **Conventional equivalence là kết quả hợp lệ** (A06, A09). Nếu Transformer hoặc SSM thông thường đạt một tiên đề ở mọi nấc, ICC dùng nó làm nền cho tiên đề đó. Thành phần ICC chỉ được thêm khi có lợi ích Pareto đo được. ICC không cần phát minh primitive mới để thành công.
4. Đóng góp có thể chuyển giao gồm ba phần: bộ kiểm chứng tiên đề, phương pháp thiết kế, và các thành phần có bằng chứng lợi ích. Đây đúng là hướng "Scientific LEGO" trong Strategic Vision V01.

## 3. Nguyên tắc khóa kiến trúc

| Mức | Ý nghĩa | Điều kiện lên mức |
|---|---|---|
| L0 — Mở | Portfolio ứng viên; mọi thành phần chỉ là ứng viên. | Mặc định hiện tại. |
| L1 — Shortlist | ≤2 họ kiến trúc còn lại. | Đạt ACS (§4) ở nấc S0 trên ICC-Bench L1–L3; có baseline thông thường matched. |
| L2 — Khóa họ để scale | Một họ được chọn cho F6. | Đạt **toàn bộ 9 tiên đề** ở S1, tái lập ở 3 seed và trên TEST niêm phong mới. Ablation cho thấy từng thành phần cần thiết (A09). Nằm trên biên Pareto so với C0/C1 ở compute tương đương. |
| L3 — Cấu hình B-scale | Kích thước, dữ liệu, hạ tầng cụ thể. | ACS tái lập ở S2; đường cong chất lượng/compute ổn định hoặc cải thiện qua ≥3 kích thước; Owner duyệt ngân sách. |

Ở mỗi nấc, một tiên đề bị FAIL thì họ kiến trúc quay về mức trước. Kiến trúc chỉ được khóa sau khi đã đạt cả 9 tiên đề, đúng như chỉ đạo của Owner.

## 4. ACS — Axiom Conformance Suite

Mỗi tiên đề được chuyển thành phép đo áp dụng được cho mọi ứng viên ở mọi nấc. Ngưỡng cụ thể khóa trong prereg của từng đợt, trước khi xem kết quả.

| Tiên đề | Phép đo bắt buộc | Điều kiện loại | Đối chứng |
|---|---|---|---|
| A01 Causal information | Kiểm toán đường dữ liệu native: không gold, TEST, oracle hay case ID. Nhiễu token tương lai không được đổi đầu ra. Đánh giá free-running bằng chính output của model. | Bất kỳ rò rỉ nào → INVALID. | Mask/permutation control. |
| A02 Query-defined sufficiency | Cặp tối thiểu future-query: hai lịch sử cần output khác nhau phải cho trạng thái khác nhau. Can thiệp thay trạng thái giữa hai lịch sử. | Collision trên cặp bắt buộc phân biệt → FAIL. | Cận `ceil(log2 N)`. |
| A03 Learnability | Acquisition từ init chỉ bằng objective native. Held-out theo trục cấu trúc: danh tính chưa thấy, tổ hợp toán tử–vai trò chưa thấy, độ sâu/độ dài lớn hơn. ≥3 seed. DEV chọn cấu hình, TEST xác nhận một lần. | Bất kỳ seed nào dưới ngưỡng → FAIL scoped. | Random/frozen; C0. |
| A04 Selectivity/isolation | Bất biến với giá trị không liên quan, với serialization và distractor. Giữ payload bảo vệ qua các bước. Đo nhiễu chéo khi học đa nhiệm (regression guard). | Tỷ lệ lật output khi oracle bất biến vượt ngưỡng → FAIL. | Cùng model trên miền typed. |
| A05 Future computation/composition | Ngoại suy độ sâu, độ dài, độ trễ vượt miền TRAIN. Continuation qua output của chính model. Ngữ nghĩa RESET. Lỗi tích lũy theo horizon. | Sụt quá ngưỡng ngoài miền train → FAIL. | Schedule-supplied F3/F4 làm cận trên. |
| A06 Cost/falsifiability | Prereg; comparator thông thường matched; ledger: params, FLOPs, tokens, wall time, bộ nhớ đỉnh. | Thiếu một mục → không xét kết quả. | C0/C1. |
| A07 Information budget | Kích thước trạng thái so với cận thông tin; đường cong chất lượng theo kích thước trạng thái. | Trạng thái lớn nhưng không có lợi ích → không đạt Pareto. | Cận lý thuyết; C1. |
| A08 Independent verification | Oracle/verifier độc lập với generator và model; kiểm tra trace trung gian quan sát được. | Verifier dùng chung đường tạo dữ liệu → INVALID. | Re-score độc lập. |
| A09 MSM | Ablation từng thành phần; so Pareto với C0/C1. | Thành phần không cần thiết bị loại khỏi ứng viên. | Ứng viên rút gọn. |

## 5. ICC-Bench — dữ liệu sinh thủ tục, có trục độ khó

Mục tiêu: thay các miền cố định tí hon bằng một ngôn ngữ tổng hợp có thể sinh vô hạn. Ngẫu nhiên hóa ký hiệu theo episode làm shortcut ghi nhớ token mâu thuẫn với chính TRAIN, nên bất định kiểu K41 được giải bằng thiết kế dữ liệu.

| Mức | Nội dung | Trục held-out |
|---|---|---|
| L1 Binding | K thực thể; token danh tính rút ngẫu nhiên mỗi episode từ một vocab V, trong đó một phần danh tính chỉ xuất hiện ở TEST; giá trị Boolean hoặc đa trị; truy vấn `(op, i, j)`. | Danh tính chưa thấy; K lớn hơn; cặp toán tử–vai trò chưa thấy; serialization; distractor. |
| L2 Composition | Chuỗi truy vấn phụ thuộc, P = kết quả của bước trước. | Train depth ≤3, test 4–8. |
| L3 Temporal / state tracking | Lịch sử, KEEP/RESET, độ trễ d; hợp thành hoán vị (S3/S5) và parity. | Độ trễ, độ dài chuỗi, số bước lớn hơn train. |
| L4 Toán tử trong ngữ cảnh | Toán tử được định nghĩa bằng ví dụ trong prompt, rồi được áp dụng. | Toán tử chưa thấy (transfer/meta-learning). |
| L5 Cầu nối ngôn ngữ | Cùng nội dung diễn đạt bằng câu tự nhiên đa template; thêm một corpus nhỏ có giấy phép rõ (track ngôn ngữ riêng). | Template chưa thấy; dữ liệu ngoài synthetic. |

Split dữ liệu:
- TRAIN sinh từ seed.
- DEV dùng để chọn cấu hình.
- TEST-confirm sinh từ seed niêm phong (commitment) và chỉ release một lần cho mỗi claim.

Oracle độc lập với generator. Các bộ CP192/LC01 cũ chỉ còn vai trò chẩn đoán và kiểm tra hồi quy.

## 6. Portfolio ứng viên (mức L0, không khóa)

| ID | Ứng viên | Vai trò |
|---|---|---|
| C0 | Decoder Transformer nhỏ (1–4 lớp) | Baseline thông thường, chuẩn để scale. |
| C1 | Recurrent/SSM: GRU và một SSM chọn lọc | Baseline tuyến tính theo thời gian; kiểm tra state tracking. |
| C2 | **ICC-Bind**, tổng quát hóa KF-RB01: (i) địa chỉ theo nội dung (khóa = biểu diễn token danh tính trong ngữ cảnh, không tra bảng theo token); (ii) record state theo slot, độc lập truy vấn; (iii) truy cập có thứ tự bằng attention dùng chung cho ghi/đọc; (iv) lõi routing → quy tắc dùng chung, tổng quát hóa B306 sang số toán hạng và toán tử tùy ý; (v) continuation tường minh với WRITE/RESET học được. | Hiện thực nguyên lý ICC ở dạng mở rộng được. |
| C3 | Hybrid: C0 hoặc C1 + mô-đun ICC (P2): compute head có routing, state slot bảo vệ, lặp theo độ sâu cho composition. | Kiểm tra lợi ích gia tăng trên nền thông thường. |
| KF-RB01 | Ứng viên hiện có, gói CP192 đã PREPARED | Phép thử rẻ cuối cùng của track cũ (≤1.800 s) nếu Owner grant. Không nằm trên đường găng vì không tổng quát hóa sang danh tính chưa thấy. |

So sánh luôn báo cáo đủ params, FLOPs, tokens và wall time. Ứng viên nào thắng ở compute không matched thì không được tính là có lợi thế.

## 7. Thang scale và cổng, ánh xạ vào F5–F7

| Nấc | Quy mô | Môi trường | Nội dung | Cổng ra |
|---|---|---|---|---|
| S0 | ≤1e5 tham số | CPU, phút–giờ | ICC-Bench L1–L3, exploration + confirmation | L1 Shortlist |
| S1 | 1e6–1e7 | CPU / 1 GPU | ACS đầy đủ L1–L4; đường cong ≥3 kích thước × ≥2 mức compute | L2: khóa họ; điều kiện F5 exit (cùng track ngôn ngữ L5 ở mức baseline) |
| S2 | ~1e8 | GPU | ACS + ngôn ngữ ngoài synthetic, đa nhiệm, regression | F6 nấc 1; L3 |
| S3 | ≥1e9 | Multi-GPU | B-scale; chỉ từ nấc này mới đầu tư hạ tầng phân tán (AGENTS.md §6) | F6 B-scale; F7 cho mở rộng |

Thứ tự phase F0–F7 giữ nguyên. S0–S1 là công việc trong F5. F5 exit (Charter §07) cần: một họ kiến trúc đạt ACS ở S1, track ngôn ngữ có kết quả phân xử, và regression đa nhiệm được phân xử. Không ngoại suy thành công B-scale từ S0/S1.

## 8. Thay đổi quy trình (bổ sung, không thay AGENTS.md)

1. **Hai tầng.**
   - Exploration: dùng DEV; chạy sweep nhiều ứng viên/cấu hình trong một ngân sách đợt khóa trước; không bao giờ claim PASS.
   - Confirmation: prereg; TEST niêm phong; 3 seed trở lên; verifier độc lập; Author self-QA; verdict PASS/FAIL/UNRESOLVED/INVALID.
2. **Ngân sách theo đợt.** Owner duyệt một trần ngân sách cho cả đợt exploration thay vì grant one-shot cho từng giả thuyết. Confirmation vẫn grant riêng.
3. **Quy tắc dừng chẩn đoán.** Tối đa hai phân tích hồi cứu cho một thất bại. Sau đó bắt buộc chọn một trong ba: đổi thiết kế có giả thuyết rõ, đổi dữ liệu, hoặc đóng scoped.
4. **Công cụ.** Exploration dùng PyTorch CPU (autograd, attention). Confirmation giữ FP64 và re-score bằng verifier NumPy độc lập. Mục này cần Owner quyết.
5. **Tri thức.** Kết quả confirmation ghi vào lineage như trước. Exploration ghi báo cáo đợt, không đưa vào lineage dưới dạng PASS. Hạ tầng và governance không vào lineage.

## 9. Đợt đầu tiên đề xuất — E1: Binding dưới ngẫu nhiên hóa ký hiệu

- **Câu hỏi.** Ứng viên nào hình thành được binding identity→value và truy cập vai trò có thứ tự, tổng quát hóa sang danh tính chưa thấy, K lớn hơn và tổ hợp chưa thấy, chỉ bằng objective next-token native?
- **Dự đoán có thể bác bỏ.**
  - H-E1a: C0 đạt L1 ở S0.
  - H-E1b: C2 đạt L1 với ít tham số/compute hơn C0 ở cùng chất lượng.
  - H-E1c: C1 (GRU) không đạt tổng quát hóa danh tính chưa thấy.
- **Ứng viên.** C0, C1, C2 (C3 nếu ngân sách cho phép). Mỗi ứng viên ≤1e5 tham số, 3 seed cho confirmation.
- **Ngân sách đề xuất (chờ duyệt).** Exploration ≤8 CPU-giờ cho cả đợt. Confirmation ≤2 CPU-giờ, 1 lần release TEST, 0 retry. RSS ≤4 GiB.
- **Cách phân xử.**
  - C0 đạt toàn bộ ACS L1 → binding không cần cơ chế riêng (conventional equivalence). Trọng tâm ICC chuyển sang L2/L3, nơi dự đoán thông thường yếu hơn.
  - Chỉ C2 đạt → có bằng chứng cho ICC-Bind. Chạy ablation từng thành phần (A09).
  - Tất cả FAIL → dùng đường cong theo lượng dữ liệu và kích thước (trong ngân sách đợt) để tách capacity khỏi identifiability trước khi kết luận. Không tự tăng ngân sách.

## 10. Giữ nguyên và không làm

- Không sửa Charter v0.2, lineage, receipt; F0–F4 giữ nguyên; kết quả âm của F1/F5 được bảo toàn.
- B306/A562, quy tắc hợp thành CP01 và hợp đồng TS01 giữ làm tài sản tham chiếu và kiểm tra hồi quy.
- Không mở F6, không làm hạ tầng trước S2/S3, không tuyên bố B-scale từ mô hình nhỏ, không chọn kiến trúc theo sở thích.

## 11. Quyết định Owner cần đưa ra

1. Duyệt chương trình: tầng Exploration/DEV, ACS làm tiêu chí khóa kiến trúc (L0–L3), thang S0–S3 ánh xạ vào F5–F7. Nếu duyệt, nội dung sẽ được ghi thành roadmap V02.
2. Grant hoặc bỏ gói KF-RB01 CP192 diagnostic đã chuẩn bị.
3. Cho phép PyTorch CPU cho exploration.
4. Ngân sách và phạm vi đợt E1.
5. Merge nhánh `research/f5-nsi01-design-v01` vào main sau Author self-QA.

**PROPOSED — NO EXECUTION AUTHORITY — ARCHITECTURE OPEN (L0) — 9 AXIOMS REQUIRED BEFORE LOCK.**
