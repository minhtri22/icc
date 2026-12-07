# ICC F1 PR03 L2 — Phụ lục làm rõ hợp đồng H2 có trọng tâm V01

**Operation:** `ICC_F1_PR03_L2_H2_TARGETED_CONTRACT_CLARIFICATION`
**Vai trò:** Author — Qualification Contract Authority & Entry Ordering Settlement.
**Disposition:** `AUTHOR_CLARIFICATION_COMPLETE_PENDING_FOCUSED_ACCEPTANCE`

## 1. Phạm vi và mốc bất biến

Kế thừa H2 Proposal V01 tại commit `aa9b5ff7005ed5a1e2426fa7dbbf76801762a970`, SHA-256 `34eeae2116f90cf0c7ceb83914ae439ebc76c346dbd8627c4dc5072ba015ca68` (đã tái tính khớp). Tiếp nhận báo cáo Reviewer B do Owner bàn giao: `ICC_F1_PR03_L2_H2_ACCEPTABLE_IN_PRINCIPLE_TARGETED_CONTRACT_CLARIFICATION_REQUIRED`, mục IV và VIII. Chỉ xử lý H2-R01/R02. Bảo toàn H2-01, H2-02, H2-03, H2-06 theo phạm vi nghiệm thu trước (4/4). Không tự nghiệm thu độc lập. Không mở lại H1, L1, không sửa H2 gốc.

Exact source V03: `63583e00e4263f4f495541cbed7349b2d8aa4dd5`; Manifest V03 SHA-256 `88c19d9b5431f0c71068014a79577701d0f27ac6f0268896eac44a493d64e0be`. Đối chiếu trực tiếp trường driver, preflight, budget, terminal và ngan_sach_hop_nhat_de_xuat.admission_rule trong manifest bất biến.

## 2. H2-R01 — Precedence và tuân thủ lịch sử

Điều khoản đề xuất, chỉ có hiệu lực nếu được distinct acceptance và Owner phê duyệt exact H2 + phụ lục này bằng receipt riêng:

**Phạm vi ưu tiên duy nhất:** Đối với điều kiện ngân sách của future L2 admission, thay thế yêu cầu chứng minh remaining outer budget lịch sử đủ (trong Manifest V03, ngan_sach_hop_nhat_de_xuat.admission_rule) bằng yêu cầu chứng minh ledger prospective đầy đủ, còn đủ chi phí đã khóa cho C/P/Q và reserve tương ứng. Áp dụng tương tự cho các tham chiếu dẫn xuất tới chính điều kiện ngân sách lịch sử này. Không thay thế các điều kiện khác. Nếu chưa có Owner receipt hiệu lực hoặc có xung đột khác chưa được phân xử, HOLD theo hợp đồng cũ; không tự mở rộng precedence.

H2 là sửa đổi hợp đồng prospective, không phải phép chuyển ngân sách cũ. Historical ledger tiếp tục PARTIAL, consumed/remaining UNKNOWN, cumulative compliance NOT_ESTABLISHED; giữ nguyên mọi bằng chứng đã có, không xóa nghĩa vụ ghi nhận lịch sử, không hồi tố quyền hay kết luận PASS lịch sử. Khi có bằng chứng mới chỉ bổ sung ledger lịch sử bằng provenance, không tự thay đổi authority. Không tuyên bố toàn bộ PR03 tuân thủ trần 300 s ban đầu.

Giữ nguyên ceiling đề xuất tối đa 300 s prospective (120 s chuẩn bị ngoài inner, 120 s inner, 60 s outer reserve), chưa được cấp và chưa chứng minh khả thi. Inner 18+86+16 s, các trần memory/thread/output/launch/retry, scientific scope, independent oracle, numerical envelope, driver/manifest V03 bất biến. Ghi một lần tại nguồn, chiếu vào cả các trần áp dụng; không cấp lại budget. Phải định lượng plan C/P, tổng chi phí, cap và reserve trước từng grant tương ứng.

Chỉ khi Owner đã phê duyệt hợp đồng prospective và mọi nghĩa vụ L2 được kiểm chứng, distinct reviewer chấp nhận đầy đủ kết quả thì có thể ghi:
- HISTORICAL_RESOURCE_COMPLIANCE = NOT_ESTABLISHED (trừ khi bằng chứng lịch sử mới thực sự chứng minh khác).
- PROSPECTIVE_RESOURCE_COMPLIANCE = PASS_SCOPED.
- L2_QUALIFICATION = PASS_SCOPED, giới hạn trong exact V03 và hợp đồng prospective được duyệt.
Hai dòng sau hiện chưa đạt; không có hiệu lực tự mở L3.

## 3. H2-R02 — Thứ tự tiền kiểm và Q có điều kiện

Không yêu cầu bằng chứng entry của worker chưa tồn tại trước khi cho phép khởi chạy worker đó. Phân biệt rõ quyền chuẩn bị, quyền khởi chạy có điều kiện và quyền thực hiện fixture body. Các trạng thái dưới đây là phân định hợp đồng, không phải API hay cơ chế đã được xác lập.

| Mốc | Điều kiện bắt buộc | Quyền tối đa |
|---|---|---|
| C | H2 effective, exact sync plan, workspace binding và cap bảo vệ được duyệt riêng | Đồng bộ và readback custody; không chạy fixture |
| P trước launch | C PASS; prospective ledger đủ; kế hoạch/cap, supervisor hiện hữu, isolation policy và cận cưỡng chế bảo vệ chính startup/entry đã được chứng minh; oracle/envelope/source/driver pin bất biến | Tiền kiểm tài liệu và chuẩn bị theo grant riêng; không chạy fixture |
| Q grant có điều kiện | Owner duyệt exact C/P evidence, source/manifest/addendum, scope/cap, danh sách F01–F05 theo thứ tự, cơ chế entry gate fail-closed đã được chứng minh và reviewed | Cho phép từng lần khởi chạy được kiểm soát, nhưng chưa cho chạy fixture body nếu entry prerequisites chưa đạt |
| P tại worker entry | Đúng danh tính, source/runtime thực tế được nạp, FP binding, chính sách isolation và giới hạn hiệu lực cùng worker; cận bảo vệ suốt hoạt động; ledger/reserve còn đủ; evidence xác thực và gắn với grant/case/launch | Chỉ cho fixture body đã được grant Q nếu toàn bộ predicate bắt buộc đạt |
| Q trong/sau body | Mọi giới hạn tiếp tục hiệu lực, actual counters, output, stop, terminal receipt và independent readback | Chỉ case được phép; dừng khi thiếu điều kiện; không tự chuyển sang case sau nếu chưa settlement |
| S | L2 distinct acceptance và PR03 closeout; PR04/05/06 có authority riêng | Không thuộc quyền H2 |

Q có điều kiện là quyết định Owner trước launch, không phải grant hồi tố. Việc entry predicate đạt chỉ kích hoạt phần quyền đã khóa trong grant đó; không phát sinh quyền mới. Bằng chứng terminal chưa thể tồn tại trước launch, nhưng cơ chế cưỡng chế và cận bảo vệ phải được xác lập trước launch, kể cả trong startup/entry. Không chạy thử không được bảo vệ để chứng minh rằng có bảo vệ. Mỗi case phải kiểm tra lại binding và counter trước launch và tại entry; receipt của worker trước không tự chuyển giao hiệu lực sang worker sau.

### Giới hạn triển khai và fail-closed

Driver V03 hiện tại import run_case và gọi run_case trong cùng lượt worker, không có checkpoint entry được chứng minh là độc lập với việc chạy body. Không giả định driver hoặc supervisor hiện hữu cung cấp cơ chế chặn/cho phép tại entry. Trước mọi quyền launch, cần một kế hoạch kỹ thuật có bằng chứng xác lập khả năng cưỡng chế thứ tự trên bằng cơ chế hiện hữu được phép, giữ nguyên driver và source V03. Chỉ mô tả điều kiện hợp đồng ở đây, không thiết kế cơ chế mới, không sửa driver, không thử nghiệm. Nếu không chứng minh được entry gate thực sự ngăn fixture body trước khi predicate đạt, L2 HOLD, không launch.

Giữ tối đa 5 worker launches, 5 case invocations, tuần tự, 1 concurrent worker, 1 thread toàn cây, 0 retry; hai lượt nội bộ F01 đã khóa không phải worker bổ sung. Mọi lần worker thực sự được khởi chạy tính vào launch cap, kể cả entry bị từ chối hoặc body chưa chạy. Không hoàn trả lượt đã dùng, không thay thế/retry để đủ 5 ca. Nếu entry thất bại thì không chạy body, ghi nhận launch/cost/fault/terminal, dừng batch theo manifest; các ca chưa thực hiện giữ UNRESOLVED, không tuyên bố L2 PASS. Nếu xảy ra vi phạm giới hạn hay thiếu bằng chứng bắt buộc, giữ nguyên xử lý INVALID theo hợp đồng; không gán preventive stop hợp lệ nếu không chứng minh được. Tách số launch, số body invoked và số ca hoàn thành.

Tổng preflight thuộc inner, gồm các khoản tiền kiểm entry cần tính, không vượt 18 s cộng dồn; không cấp lại cho từng case. Không thêm worker probe riêng, không dùng trần chuẩn bị 120 s để che launch hoặc chi phí thuộc inner. Giữ 86 s cho fixture bodies (60/6/8/6/6), 16 s inner terminal/cleanup và 60 s outer reserve; áp dụng đồng thời mọi giới hạn byte/live output, RSS, threads, network calls và zero science. Mọi chi phí thất bại/cleanup vẫn tính. Thiếu cận hoặc không đủ reserve: không khởi chạy. Không nới cap vì điều kiện entry khó thực hiện.

## 4. Bảo toàn và điều kiện kết thúc

H2-01 historical disposition, H2-02 ledger separation, H2-03 ceiling feasibility boundary, H2-06 scientific preservation: PRESERVED theo verdict Reviewer B. H2-R01/R02 đã làm rõ ở cấp Author; cần focused distinct acceptance trước Owner adjudication. Không có bằng chứng mới về actual isolation, hard resource enforcement, runtime FP binding, Machine-1 custody hoặc tính khả thi của ceiling. AP03–AP10 giữ nguyên.

H2_CONTRACT_EFFECTIVE = FALSE; H2_BUDGET_AUTHORIZED = FALSE; C/P/Q/S AUTHORITY = NOT_GRANTED; L1 FORMALLY ACCEPTED — L2 OPEN HOLD — L3 LOCKED. F01–F05 dispatched 0/5 theo hồ sơ kế thừa. SYNTHETIC_FIXTURE_EXECUTION_AUTHORIZED = FALSE; SCIENTIFIC_EXECUTION_AUTHORIZED = FALSE; TEST LOCKED. Không Work, không thay source/manifest, không tạo V04, không task/lease/job mới, không gọi Machine-1, không đồng bộ ghi, không preflight, không fixture/model forward/training.

Bước tiếp theo duy nhất: focused distinct review H2-R01/R02 trên exact phụ lục này; không lặp lại 4 nghĩa vụ đã PASS. Sau focused acceptance, Owner mới phân xử hiệu lực H2 prospective; chưa cấp bất kỳ grant thực thi nào trong review.

**Reuse first — Adapt second — Build only what is missing.**
**ICC — Science of Building Intelligence.**
