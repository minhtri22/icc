# ICC F1 PR03 — Phụ lục phân xử hai blocker Documentary Custody C

**Operation hiện hữu:** ICC_F1_PR03_L2_H2_C_DOCUMENTARY_CUSTODY_SETTLEMENT
**Vai trò:** Author — Targeted Custody Blocker Settlement.
**Disposition:** C_OPEN_HOLD_TARGETED_AUTHORITY_ACCOUNTING_DECISION_REQUIRED.

Kế thừa exact C Receipt tại a76be09e6a2ff9494c175bb462a9135f37c8a380, SHA-256 71fc063d97d5c8ee156ef74dfa87614d37bc0b2f6bcb88ea4f41184e570da5c4 (tái tính MATCH). H2 effective theo receipt f832b022, SHA-256 8c7d98ca8479dc16342eb44393405fa7898b930c150a4a82483a412458a09677. V03 63583e00e4263f4f495541cbed7349b2d8aa4dd5; manifest 88c19d9b5431f0c71068014a79577701d0f27ac6f0268896eac44a493d64e0be.

## 1. C-B01: phân biệt repository và registration

Hồ sơ Owner PR02 Pasted text(20261204-141647).txt, FINAL SETTLEMENT RECEIPT, xác nhận Git checkout vật lý D:\WORK\RESEARCH\ICC, nhánh icc-f1-primitive-research, HEAD a79b370b6f9740a6a9b3f3cb1d1a345d98f3b2fd tại thời điểm đó; main 190eaead46f0743ee61f6c1635b1368adb56b0af; tracked 47/47, untracked 2/2 được bảo toàn, OWNER_MANUAL. Handoff Reflection E4 Pasted text(20261204-153958).txt mục IV và VII xác nhận task PR03 tsk_94e53238c245a9076f934f19, project prj_e41d10043c0e87d137ff9dcb, Machine-1 và 52/52 workspace files trong WP01. Đây là evidence lịch sử, không phải readback hiện hành.

Core registration NON_GIT và repository vật lý có Git không loại trừ nhau. Chưa chứng minh ánh xạ root hiện hành hoặc local HEAD. API project_materialize_git_on_device chỉ dành cho bootstrap-only NON_GIT; không có bằng chứng ICC thỏa điều kiện, không gọi. Không đổi project, không task mới, không lease/job/ghi Machine-1. C-B01 PARTIAL: tái sử dụng checkout hiện hữu là phương án ưu tiên; xác minh root thực tế và current inventory trước mọi thay đổi. Tiền lệ OWNER_MANUAL là phương án trình Owner cho phép riêng nếu Core không cung cấp đúng binding, không tự sử dụng đường thay thế; phân biệt Owner custody receipt với Core byte readback, không giả lập node receipt. Không yêu cầu Owner lặp lại PR02.

## 2. C-B02: xác định phạm vi trước khi hạch toán

Handoff mục V gọi trần 300 s là aggregate technical execution wall time và 32 MiB persisted technical evidence. H2 giữ phạm vi công việc kỹ thuật, yêu cầu hạch toán tất cả chi phí áp dụng, không mặc định publication miễn. Đề xuất Owner khóa rõ:
- Ledger A: active Machine-1 technical execution (kể cả custody command, startup, readback thực hiện trên node, failure/cleanup). Monotonic elapsed ở đúng boundary, worker-tree thread/RSS/counters, persisted bytes và reserve. Không dùng gateway latency làm active wall.
- Ledger B: documentary/control-plane operations không khởi chạy workload tại node (review, GitHub receipt publication, đọc metadata gateway thuần túy). Ghi danh mục, bytes tài liệu, thời gian nếu đo được, trạng thái UNKNOWN nếu thiếu; đề xuất không tính chat/review/gateway wait vào active Machine-1 wall. Không loại khoản thực sự chạy trên node; technical artifacts thuộc 32 MiB vẫn tính dù sinh ở nơi khác nếu thuộc scope. Phân loại rõ từng khoản, không tự miễn hay hồi tố PASS.
- Giữ các số đo/cận chưa biết là UNKNOWN. Hạch toán chi phí kể từ H2 effective; không khởi tạo lại ledger. Dữ kiện C receipt ghi 3 metadata calls, 0 launched jobs, 0 writes Machine-1; lượt này không gọi Core. GitHub C receipt 6689 byte là kích thước một hiện vật, không phải tổng persisted writes. Publication addendum này cũng thuộc inventory. Không suy ra remaining prep =120 hoặc remaining outer =300.

C cap chưa thay đổi: tổng prep <=120 s, bảo toàn inner 120 s + outer reserve 60 s, outer 1 worker thread, 1 GiB RSS, 32 MiB technical evidence, zero fixture launch/science/retry. Nội dung tối thiểu 9 source/config 87403 byte + manifest 16364 =103767 byte, không phải cận cho Git objects, backup, logs hay temporary writes. Chưa xác lập cận bảo vệ tổng chi phí hoặc remaining prospective đủ. Nguồn đo/cận phải gắn với đúng hoạt động custody, có evidence trước grant; không lấy configured timeout, snapshot idle hay kích thước source thay cho hard cap. Nếu C cần hợp đồng tài nguyên riêng cho thao tác tài liệu, trình điều chỉnh có phạm vi và review riêng; không giảm chuẩn P/Q/S. C-B02 DESIGN_PROPOSAL_ONLY.

## 3. Một quyết định Owner cần thiết

Trong cùng operation, phân xử đồng thời: (i) công nhận checkout ICC hiện hữu là đích C có điều kiện, xác minh ánh xạ/bảo toàn trước ghi; cho phép trình phương án OWNER_MANUAL nếu Core không hỗ trợ binding hiện tại, không tự chuyển loại; (ii) chấp thuận nguyên tắc phân tách ledger A/B trên cơ sở technical execution và technical evidence, không hồi tố PASS và không cấp lại ngân sách. Sau đó chỉ tiếp tục C nếu có cận đo/bảo vệ đủ theo hợp đồng; nếu không, trình thay đổi cụ thể cho C, không mở P. Không lặp lại kiểm tra heartbeat/H1/L1. Không Work, không V04, không sửa source/manifest, không đồng bộ, không preflight, không dispatch, không forward/training.

H2 CONTRACT EFFECTIVE; C OPEN HOLD; L1 FORMALLY ACCEPTED; L2 OPEN HOLD; L3 LOCKED. Historical compliance NOT_ESTABLISHED; prospective actual consumption/remaining UNKNOWN; AP03 NOT_ESTABLISHED; P/Q/S NOT_GRANTED. SCIENTIFIC_EXECUTION_AUTHORIZED = FALSE; TEST LOCKED.
