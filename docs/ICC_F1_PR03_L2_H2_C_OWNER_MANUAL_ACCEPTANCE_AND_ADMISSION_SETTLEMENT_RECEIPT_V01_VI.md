# ICC F1 PR03 — Biên nhận chấp thuận OWNER_MANUAL và điều kiện tiếp nhận C

**Operation hiện hữu:** ICC_F1_PR03_L2_H2_C_DOCUMENTARY_CUSTODY_SETTLEMENT
**Vai trò:** Author — Bounded Documentary Custody.
**Disposition:** C_OWNER_MANUAL_CONDITIONAL_ACCEPTANCE_EFFECTIVE_EXECUTION_HOLD_EVIDENCE_REQUIRED.

## 1. Quyết định Owner

Owner chấp thuận exact Proposal tại 9fdfd8f66047122ee8d890d5192732ee60389c90, SHA-256 8b776e81ebe280306db354c498077dea56a4b4250341a92d97de9a32134d7428 (tái tính MATCH), mục 3–4: phương án OWNER_MANUAL tại D:\WORK\RESEARCH\ICC và ngoại lệ C-only phân biệt tiến trình Git/tài liệu với worker ICC. C chỉ ghi số đo thread/RSS khả dụng, không tuyên bố hard-cap compliance của tiến trình tài liệu khi chưa có chứng cứ. Mọi hard enforcement của P/Q giữ nguyên. Allocation C tối đa 90 s, gồm 15 s kết thúc trong preparation, và 1 MiB technical evidence mới, không retry, không fixture/science. Đây là quyền có điều kiện: phải chứng minh phần dư, cận thời gian/ghi, khả năng dừng, identity và preservation trước hoạt động tương ứng. Không mặc nhiên cho phép sử dụng toàn bộ allocation. Không cần Owner phê duyệt lại cùng điều khoản; không mở rộng phạm vi.

H2 effective theo f832b022c4eba07ae9de9386749eb6b624bcab17; V03 63583e00e4263f4f495541cbed7349b2d8aa4dd5, manifest SHA-256 88c19d9b5431f0c71068014a79577701d0f27ac6f0268896eac44a493d64e0be. Historical consumed/remaining UNKNOWN, cumulative compliance NOT_ESTABLISHED. Không hồi tố hoặc reset.

## 2. Bằng chứng gateway mới, không có node command

Một lần task_dispatch_diagnostic chỉ đọc task tsk_94e53238c245a9076f934f19, project prj_e41d10043c0e87d137ff9dcb, device dev_dd73ebfa742f468f2d212bade88c175b. Snapshot 1796407960638 (2026-12-04T18:12:40.638Z), command_trace_truncated=false, read_only=true, node_command_dispatched=false. Task RECOVERABLE, generation 1, cleanup_pending=false. Hai routed job cũ đều SUCCEEDED, terminal evidence verified. Command cuối trong trace: cmd_f4d42beab2cf242faca0874341257fb4 TASK_LIST_DIR, finished_at_ms 1796403354349 (2026-12-04T16:55:54.349Z), trước timestamp commit H2 2026-12-04T17:48:13Z; publication H2 diễn ra sau tạo commit. Không có command mới trong trace sau mốc đó. Đây là phạm vi gateway task trace, không xác nhận mọi hoạt động vật lý hoặc manual tại node; không chứng minh đồng bộ tuyệt đối đồng hồ hay tổng chi phí. Không lặp lại heartbeat/capacity/H1/L1. Không gọi node, không claim/lease/job mới.

## 3. Ledger prospective theo phân loại đã duyệt

Ledger A: không có job/command mới trên task này sau mốc H2 theo trace và các hoạt động của Author đã ghi nhận; ngoài task hoặc OWNER_MANUAL chưa có inventory/attestation bao phủ đầy đủ. Không gán aggregate active wall=0 hoặc remaining prep=120. Ledger B: ba metadata reads trước đây, một gateway diagnostic lần này, các lần đọc/công bố GitHub, review; không tính gateway wait/review vào active Machine-1 wall. Evidence bytes vẫn hạch toán đúng scope. Inventory bản cuối trước receipt này: H2 mốc 7407 byte; C receipt 6689; blocker addendum 5824; manual proposal 9680; tổng 29600 byte gồm mốc, 22193 byte sau mốc. Không phải tổng cumulative writes; receipt này bổ sung sau publication. Không suy ra đủ 1 MiB hoặc 32 MiB từ inventory không đầy đủ. Không dùng clock gateway làm số đo node.

## 4. Điều kiện còn thiếu và điểm dừng thực tế

C-B01: OWNER_MANUAL được chấp thuận có điều kiện; không cần chuyển project NON_GIT hoặc task mới. Current checkout/HEAD, exact V03 và preservation chưa được xác minh. C-B02: phân loại ledger và C-only exception đã có hiệu lực, nhưng remaining prospective wall/bytes và cận thực thi/dừng còn thiếu. Không chạy node để tạo bằng chứng cho điều kiện phải có trước khi chạy.

Tác giả trong ChatGPT không phải Owner trực tiếp tại máy. Không giả nhận quyền OWNER_MANUAL, không dùng executor khác để thay thế thao tác chưa đủ điều kiện. Để tiếp tục, chỉ cần tiếp nhận bằng chứng hiện hữu từ Owner, nếu có: (a) xác nhận có/không và danh mục mọi hoạt động kỹ thuật ICC ngoài task kể từ mốc H2, với thời gian/byte hoặc cận có căn cứ; (b) khả năng hiện hữu giới hạn thao tác C trong 90 s gồm 15 s kết thúc, 1 MiB evidence, và bảo toàn checkout; (c) nếu đã tồn tại, receipt identity/commit và 10/10 hash V03, inventory trước/sau, provenance. Không yêu cầu Owner thực hiện thao tác mới khi điều kiện chưa đủ. Nếu đã có exact snapshot và receipt hợp lệ, tiếp nhận mà không đồng bộ lại. Nếu chưa có, ưu tiên read-only xác minh theo quyền C đã duyệt sau khi đủ admission, chỉ ghi khi cần và đủ cận. Không tiếp tục vòng phê duyệt cùng nội dung; không nghiên cứu thêm hạ tầng. Nếu bằng chứng không tồn tại, giữ HOLD và chỉ trình Owner đúng thay đổi hợp đồng cần thiết, không tự giả định phần dư.

H2 CONTRACT EFFECTIVE; C OWNER_MANUAL CONDITIONAL AUTHORITY ACCEPTED; C EXECUTION_ADMISSION NOT_ESTABLISHED; AP03 NOT_ESTABLISHED. L1 FORMALLY ACCEPTED — L2 OPEN HOLD — L3 LOCKED. Không Work, không V04, không sửa source/manifest, không chuyển loại project, không đồng bộ, không preflight, không fixture, model forward hoặc training. SCIENTIFIC_EXECUTION_AUTHORIZED = FALSE. TEST LOCKED.

Reuse first — Adapt second — Build only what is missing.
