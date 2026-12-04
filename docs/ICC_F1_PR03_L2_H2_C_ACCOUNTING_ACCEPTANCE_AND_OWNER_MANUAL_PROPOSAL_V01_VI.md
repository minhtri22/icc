# ICC F1 PR03 — Chấp thuận phân loại ledger C và đề xuất OWNER_MANUAL có phạm vi

**Operation hiện hữu:** ICC_F1_PR03_L2_H2_C_DOCUMENTARY_CUSTODY_SETTLEMENT
**Vai trò:** Author — Targeted Custody Blocker Settlement.
**Disposition:** C_ACCOUNTING_POLICY_ACCEPTED_CUSTODY_EXECUTION_HOLD_OWNER_DECISION_REQUIRED.

## 1. Quyết định đã có hiệu lực

Owner chấp thuận tại hội thoại hiện tại ba nguyên tắc trong exact Addendum b547824a3b29d67f6d3a7cf68227cdc277c6d846, SHA-256 f409e048eb8a80cf4674a2591aa76f6ed546fc15efb254e1826ee37cf5e3b18f (tái tính MATCH): ưu tiên repository ICC tại D:\WORK\RESEARCH\ICC có xác minh và bảo toàn; phân tách ledger A/B; nếu binding Core không phù hợp, trình OWNER_MANUAL cụ thể, không tự chuyển loại project. Chỉ công bố chấp thuận các nguyên tắc này; chưa có quyền OWNER_MANUAL thực thi hoặc quyền thay đổi trần tài nguyên C. H2 receipt f832b022c4eba07ae9de9386749eb6b624bcab17 giữ nguyên. V03 63583e00e4263f4f495541cbed7349b2d8aa4dd5; manifest SHA-256 88c19d9b5431f0c71068014a79577701d0f27ac6f0268896eac44a493d64e0be.

## 2. Áp dụng ledger đã được duyệt

A: mọi active technical execution tại Machine-1, gồm thao tác Git/custody/readback thực hiện tại node, startup, dừng, cleanup. B: review, GitHub publication, metadata gateway và thời gian chờ không khởi chạy workload tại node. Nếu metadata request thực sự khởi chạy kỹ thuật ở node, phần đó thuộc A. Không chuyển technical evidence ra khỏi cap 32 MiB vì file nằm ở GitHub. Ghi một lần tại nguồn, không trùng số đếm.

Đối soát phạm vi kể từ H2 effective từ receipt C và Addendum: 3 metadata calls task_status/project_status/device_capacity_status, 0 job mới, 0 ghi Machine-1 được ghi nhận; các lời gọi thuộc B theo chức năng đọc trạng thái/heartbeat đã có, không phải bằng chứng đo active execution. Hai lượt phân xử tài liệu sau đó và lượt hiện tại không gọi Core. Không lặp lại H1/L1, không đọc lại capacity. B ghi thời gian quản trị chưa đo là UNKNOWN. Nội dung các hiện vật đọc lại trực tiếp GitHub: H2 receipt 7407 byte (mốc hiệu lực), C receipt 6689, Addendum 5824, tổng 19920 byte nếu tính cả receipt mốc. Hai tài liệu sau mốc 12513 byte. Đây là inventory kích thước bản cuối, chưa gồm tệp hiện tại, phiên bản tạm, transmission/log/metadata và không phải tổng cumulative persisted bytes. Phải cập nhật bản mới sau publication, không tự ghi phần thiếu thành 0. Không có bằng chứng đủ để khẳng định toàn bộ thời gian/byte A đã sử dụng hoặc số dư khả dụng. Historical ledger PARTIAL, remaining UNKNOWN, compliance NOT_ESTABLISHED. Prospective accounting policy ACCEPTED; prospective cumulative compliance NOT_ESTABLISHED; không reset 300 s.

## 3. Phương án C tối thiểu trình Owner

Evidence lịch sử PR02 OWNER_MANUAL xác lập Git checkout vật lý và bảo toàn tracked/untracked; Core hiện được đăng ký NON_GIT, chưa chứng minh được exact root mapping hay Git worktree admission. Contract API materialize chỉ dành cho bootstrap-only; không áp dụng khi chưa chứng minh điều kiện. Không kết luận mọi khả năng Core bất khả thi. Không mở rộng đường truy cập hoặc thay thế cơ chế chưa được duyệt.

Đề nghị Owner cho phép custody tài liệu do Owner trực tiếp thực hiện tại repository ICC đã chỉ định, với receipt ghi rõ OWNER_MANUAL (không phải Core runtime attestation). Không dùng công việc này để khởi chạy workload nghiên cứu hay thay thế admission Core đối với P/Q. Nếu có thể chứng minh binding Git hiện hữu bằng evidence có thẩm quyền thì vẫn ưu tiên Core; không tạo task cạnh tranh.

Phạm vi kế hoạch một lượt, chưa thực thi:
1. Đối chiếu đường dẫn vật lý, repository identity, remote, HEAD/ref, main pin, tracked/untracked inventory và hash của hiện vật cần giữ; dừng nếu workspace có thay đổi không giải thích được hoặc không đúng đích. Không dùng lại số lượng file lịch sử làm điều kiện hiện tại.
2. Ưu tiên chỉ đọc nếu đã có exact V03 snapshot. Nếu chưa có, chỉ sử dụng thao tác Git chuẩn đã được Owner cấp quyền với lineage xác nhận và cận tài nguyên đủ. Bảo toàn checkout/nhánh đang hoạt động, không reset/clean/stash tự động, không force, không overwrite dữ liệu chưa cam kết, không lùi HEAD mới hơn; nếu cần tạo snapshot tách biệt, trình đúng vị trí và chi phí trước ghi. Không tự clone/materialize hoặc chuyển loại project.
3. Readback exact source commit và 9 source/config + manifest (10/10 size/hash), đối chiếu preservation before/after của mọi hiện vật hiện hữu; 87403 + 16364 = 103767 byte nội dung tối thiểu, không phải cận tổng Git objects, backup và ghi tích lũy. Ghi receipt với identity, path, commit, từng hash, before/after inventory, provenance, raw counters, terminal/stop, lỗi và unresolved. Không giả tạo Core attestation. Core readback bổ sung chỉ khi đúng binding và đủ điều kiện, không bắt buộc claim lease chỉ để hợp thức hóa receipt.
4. C PASS chỉ trong phạm vi documentary custody khi có exact receipt và đầy đủ điều kiện đã duyệt; P/Q vẫn cần binding và cơ chế bảo vệ riêng. C không chứng minh entry gate hay scientific isolation.

## 4. Điều khoản C cần Owner phân xử riêng

Hợp đồng hiện tại yêu cầu cận bảo vệ trước mọi thao tác C, nhưng chưa có chứng cứ cơ chế hiện hữu đảm bảo một luồng và 1 GiB RSS cho toàn cây thao tác Git/tài liệu, cũng chưa có cận tổng ghi và dừng. Kích thước 103767 byte không chứng minh điều đó. Không giải bằng một lượt Git không được bảo vệ. Do vậy C-B02 chưa đủ điều kiện thực hiện.

**Đề xuất thay đổi có phạm vi duy nhất:** đối với OWNER_MANUAL documentary custody, không khởi chạy worker ICC, phân biệt tiến trình quản trị Git/readback của Owner với worker kỹ thuật. Trần một luồng và 1 GiB RSS của worker outer tiếp tục áp dụng nguyên vẹn cho mọi worker kỹ thuật; nếu Owner muốn áp dụng hợp đồng này cho thao tác Git thông thường theo giới hạn khác, phải chấp thuận rõ ngoại lệ C-only: ghi nhận số đo khả dụng của tiến trình tài liệu, không tuyên bố hard thread/RSS compliance của tiến trình Git khi chưa chứng minh. Không được xem thao tác này là đạt tiêu chuẩn worker, dùng cho P/Q hoặc đưa tính toán khoa học vào C. Nếu Owner không chấp thuận ngoại lệ, giữ yêu cầu cũ và HOLD đến khi có cận. Đây là đề xuất sửa hợp đồng quản trị, không phải diễn giải rằng ngoại lệ đã có hiệu lực.

Giữ 300 s outer, 120 s preparation, 120 s inner, 60 s outer reserve và 32 MiB technical evidence. Toàn bộ active execution của C (kể cả OWNER_MANUAL, lỗi, startup, readback và cleanup) vẫn tính vào preparation, không chuyển sang B. Không cấp số dư giả định. Trình mức allocation C tối đa 90 s gồm 15 s kết thúc C trong preparation, để ít nhất 30 s trần preparation chưa phân bổ (không phải số dư thực tế); tối đa 1 MiB technical evidence mới cho lượt C, tính vào 32 MiB, 0 fixture launches, 0 retry. Đây là ceiling đề xuất nhằm giới hạn một lượt, không phải cận khả thi đã đo; nếu số dư nhỏ hơn thì cap phải nhỏ hơn. Trước grant cần evidence về phần dư, cận ghi kể cả log/tạm nếu thuộc evidence, khả năng dừng thực tế trong allocation và preservation. Không mặc định timeout hoặc một script là đủ; nếu không chứng minh được thì không chạy. Mọi C-only ngoại lệ phải được Owner duyệt riêng, không áp dụng hồi tố, không giảm bất kỳ hard enforcement nào của P/Q, không tăng ngân sách, không thêm launch.

## 5. Trạng thái và điểm dừng

C-B01: phương án OWNER_MANUAL cụ thể trình Owner; exact local identity/checkout và mapping chưa được xác lập. C-B02: nguyên tắc ledger A/B ACCEPTED; điều khoản bảo vệ riêng C chưa được duyệt, actual bound và remaining prospective chưa xác lập. Không thực hiện đồng bộ, không gọi Core, không claim lease, không task/operation mới, không đổi source/manifest, không V04. Không Work, không P, không fixture/model forward/training.

H2 CONTRACT EFFECTIVE. C OPEN HOLD — L1 FORMALLY ACCEPTED — L2 OPEN HOLD — L3 LOCKED. P/Q/S NOT_GRANTED. SCIENTIFIC_EXECUTION_AUTHORIZED = FALSE. TEST LOCKED.

Đề nghị Owner phân xử chính xác ngoại lệ C-only và phạm vi OWNER_MANUAL nêu tại mục 3–4; không tạo thêm vòng nghiên cứu hợp đồng nếu không có quyết định hoặc bằng chứng mới. Nếu không chấp thuận, giữ nguyên hợp đồng và dừng tại blocker có căn cứ.

Reuse first — Adapt second — Build only what is missing.
