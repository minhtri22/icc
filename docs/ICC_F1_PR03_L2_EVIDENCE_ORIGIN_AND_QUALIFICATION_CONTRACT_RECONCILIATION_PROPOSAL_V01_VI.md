# ICC F1 PR03 — Nguồn gốc bằng chứng và đề xuất hợp đồng qualification L2

**Operation:** `ICC_F1_PR03_L2_EVIDENCE_ORIGIN_AND_QUALIFICATION_CONTRACT_RECONCILIATION`  
**Vai trò:** Tác giả — đối soát nguồn gốc bằng chứng và thẩm quyền.  
**Disposition:** `AUTHOR_CONTRACT_PROPOSAL_COMPLETE_L2_HOLD_PENDING_OWNER`  
Không đình chỉ L2; không cấp quyền thực thi. Đây là đề xuất bổ sung hợp đồng, chưa phải hợp đồng có hiệu lực.

## 1. Thẩm quyền và mốc bất biến

- Parent receipt: `docs/ICC_F1_PR03_L2_RESIDUAL_ADMISSION_FEASIBILITY_ADJUDICATION_RECEIPT_V01_VI.md`, commit `13a508950f8c8263376e37d3102ca266603160c2`, SHA-256 `372a8160f7a9b642651891458cff57f325bc498e014e198ac2d042e6f1889f1a` (đã tái tính khớp).
- Source V03: `63583e00e4263f4f495541cbed7349b2d8aa4dd5`; manifest V03 SHA-256 `88c19d9b5431f0c71068014a79577701d0f27ac6f0268896eac44a493d64e0be`.
- Formal L1 receipt SHA-256 `e13a6fb0757a5bc2e19465ae0b59df616fef421cb6c20ed1cfb91d4c80cc0768`. Giữ L1 PASS SCOPED, không review lại.
- Căn cứ đối chiếu: PR02 specification mục 2–7, PR02 Formal Acceptance mục 2–3 (B06, NB01–NB03), Technical Binding V01 mục Candidate runtime binding / Evidence, adjudication and enforcement, manifest V03 các trường preflight, budget, ngan_sach_hop_nhat_de_xuat, terminal; hai receipt settlement/feasibility đã công bố. Đọc lại các văn bản nguồn qua GitHub. Không giả định có dữ liệu mới trên Machine-1.

## 2. Sổ nguồn gốc bằng chứng AP03–AP10

| ID | Nơi sinh / thời điểm | Trạng thái và khả năng khôi phục | Công việc tối thiểu nếu chưa có |
|---|---|---|---|
| AP03 | Git/Core, custodian tài liệu; sau đồng bộ, trước tiền kiểm | GitHub V03 đã có; local V03 chưa xác lập. Task cũ RECOVERABLE, không có base_commit/branch/worktree; đọc manifest thất bại. Không kết luận thất lạc hay xác định HEAD local. | Một lần đồng bộ bảo toàn dữ liệu và readback exact source/config/manifest, receipt; binding hợp lệ, không ghi đè thay đổi hiện hữu. |
| AP04 | Nhật ký từng hoạt động/worker và bộ kiểm đếm tại thời điểm phát sinh, gồm thất bại/cleanup/publication nếu thuộc scope | Opening 6064/WP01 6066 có terminal và 26.920 byte tài liệu, một số đo thân WP01 ~0,016 s; gateway receipts không phải số đo tài nguyên worker. Nhật ký Work 01/preflight V01 và mọi chi phí áp dụng chưa được thu đủ. Chưa chứng minh thất lạc vĩnh viễn hay đã từng ghi đủ. | Thu hồi một lượt các hồ sơ gốc hiện hữu từ Work 01 và các lần thực thi; ánh xạ từng khoản theo phạm vi/định danh. Không chạy lại Opening để giả lập số liệu quá khứ. |
| AP05 | Bộ đối soát ledger; sau AP04, trước mọi lượt sử dụng ngân sách cũ | UNKNOWN; không có chặn trên đầy đủ cho chi phí đã phát sinh. | Tính phần còn lại từ số đo hoặc cận bảo thủ chứng minh được; nếu thiếu giữ UNKNOWN, trình điều khoản bổ sung có thẩm quyền. |
| AP06 | Cơ chế isolation/supervisor hiện hữu; trước công việc fixture, kiểm tra quyền hiệu lực tại đúng worker | Thiết kế quyền đã có; biên nhận cách ly thực tế chưa xác lập. Không chứng minh biên nhận đã từng được tạo rồi mất. | Xác nhận policy và quyền hiệu lực bằng cơ chế hiện hữu trên tài nguyên giả lập, không dữ liệu khoa học; giữ nguyên các nghĩa vụ role isolation của PR04. |
| AP07 | Bộ cưỡng chế OS/supervisor; cấu hình và chứng minh giới hạn trước khởi chạy, ghi bằng chứng hiệu lực/quan sát khi worker hoạt động | Chưa có chứng minh trần RSS đủ phạm vi; Job Object commit-limit và lấy mẫu không tự chứng minh RSS. | Thu nhận cấu hình/biên nhận và lập luận cận trên bảo thủ hợp lệ từ cơ chế hiện có; nếu không đủ, HOLD, không xây hạ tầng hoặc hạ chuẩn. |
| AP08 | Bộ kiểm đếm/cưỡng chế thread, đồng hồ đơn điệu, giới hạn output và supervisor cleanup; trước launch, trong chạy, cuối lượt | Logic Budget và F05 giả lập đã có ở source; không có đầy đủ bằng chứng cưỡng chế thật. F05 không thay thế chứng minh hard cap. | Ràng buộc cơ chế/cận trên trước hoạt động; ghi actual counters, stop và terminal receipt đúng thời điểm. Không đòi terminal record trước khi công việc xảy ra. |
| AP09 | Runtime loader, quan sát viên độc lập, FP environment; metadata trước launch, effective binding tại entry trước arithmetic | Hash runtime trên đĩa có; thư viện được nạp, FP hiệu lực và thread policy chưa xác lập. | Đối chiếu runtime/source thực sự được dùng và FP64 RNE/FTZ/DAZ/FMA theo Technical Binding. Không chạy scientific forward; F01 kiểm chứng số học riêng sau admission. |
| AP10 | Owner và independent reviewer; sau khi đủ điều kiện tiền kiểm, trước dispatch F01–F05 | NOT_GRANTED; không phải bằng chứng bị mất. | Phê duyệt exact manifest V03, contract/ledger, preflight receipt và 5 fixture cases; không mở PR04–06. |

Kết quả F01–F05 là bằng chứng L2 chưa sinh (0/5), không phải điều kiện đầu vào phải có trước khi chạy. Kết quả terminal của L2 cũng chỉ có thể sinh sau hoạt động hợp lệ. Không xóa nghĩa vụ kiểm chứng nào.

## 3. Phân xử thứ tự và dependency deadlock

Manifest V03 có 18 s preflight trong 120 s, yêu cầu Owner approval, đủ ledger và chứng minh giới hạn hiệu lực trước fixture. PR02 phân biệt technical qualification với scientific admission và yêu cầu cơ chế đủ khả năng cưỡng chế trước hoạt động. Không tìm thấy điều khoản nói bắt buộc có kết quả F01–F05 trước khi được chạy F01–F05. Vì vậy không kết luận thiết kế khoa học tự mâu thuẫn.

Có nguy cơ khóa vòng tròn ở cấp vận hành nếu cùng một grant được hiểu là vừa cho phép tạo receipt tiền kiểm vừa đòi receipt ấy làm điều kiện cấp grant. Cần phân biệt chứng cứ cấu hình/cận bảo thủ phải có trước hoạt động, chứng cứ hiệu lực thu tại entry, và chứng cứ kết quả/terminal chỉ sinh trong hoặc sau lượt. Cấp quyền tiền kiểm không cho phép hoạt động chưa có trần bảo vệ riêng; không dùng tiền kiểm để bỏ qua enforcement. Ngoài ra ngân sách lịch sử UNKNOWN là blocker độc lập, không thể giải bằng cách đổi tên grant.

## 4. Đề xuất hợp đồng trình Owner — bốn phạm vi thẩm quyền

| Phạm vi | Điều kiện vào | Hoạt động giới hạn | Điều kiện ra |
|---|---|---|---|
| C — Documentary custody | Owner duyệt exact sync plan, quyền workspace, binding hợp lệ và cap riêng có căn cứ hoặc phần ngân sách cũ xác nhận đủ | Đồng bộ exact V03, đọc lại pin; một lần có kiểm soát, không retry tự động, không fixture | Receipt exact commit, bytes/hash, preservation, chi phí và provenance |
| P — Bounded preflight | C PASS; authority/ledger đã phân xử; cơ chế/cận bảo thủ đủ bảo vệ chính tiền kiểm, scope/cap và reserve khóa trước | Thu bằng chứng hiệu lực AP06–09 trên môi trường dự kiến dùng, không gọi F01–F05; không science | Preflight receipt có identity, policy, bound, runtime/FP, timestamp, accounting, limitation; độc lập kiểm tra; thiếu thì HOLD |
| Q — Synthetic qualification L2 | C/P đạt phạm vi cần thiết, AP04/05 đã được Owner xử lý hợp lệ, exact V03 manifest, independent oracle/envelope đã khóa, Owner grant Q riêng | F01–F05 đúng thứ tự, không thêm case/retry, rebind worker ở mỗi launch, dừng trước khi thiếu reserve hoặc khi vi phạm | Raw results, independent readback, scoped TQ01–10, terminal accounting; PASS chỉ khi đủ nghĩa vụ |
| S — Scientific admission/execution L3 | L2 distinct acceptance và PR03 closeout; PR04 được mở riêng, đủ actual roster/custody/roles/runtime/enforcement | PR04 admission, PR05 acquisition và PR06 TEST theo từng grant riêng | Scientific evidence theo exact V02, không đổi scope |

Bốn phạm vi này là phân định thẩm quyền trong chuỗi hiện hữu, không phải bốn phase mới. Hiện C/P/Q/S đều chưa được cấp quyền qua proposal này. Không tách grant theo cách làm suy yếu điều kiện trước dispatch. Nếu P cần một process chạy thăm dò, phải khóa số lần launch, thời gian, output, cleanup và cơ chế bảo vệ riêng trước khi cấp quyền; không mặc định có thêm launch ngoài cap V03. Preflight chỉ chứng minh đúng phạm vi được phép, không chứng minh mọi runtime workload. Q phải xác nhận lại mọi binding hiệu lực tại entry, không tin receipt cũ nếu điều kiện thay đổi.

## 5. Ngân sách và phương án khôi phục

Hợp đồng hiện hành: outer 300 s, 60 s terminal reserve, 1 thread, 1 GiB RSS, 32 MiB evidence; inner 120 s (18 preflight + 86 F01–05 + 16 cleanup), 1 thread, 256 MiB RSS, 2 MiB output, tối đa 5 worker launches/case invocations, 0 retry, không science. Outer/inner lồng nhau; chi phí ghi một lần và chiếu vào cả phạm vi liên quan. Không tự tăng bất kỳ cap nào. 18 s tiền kiểm là phần của 120 s, không phải ngân sách bổ sung; nếu dùng rồi không được cấp lại. 5 worker launches không bao gồm quyền ngầm tạo worker thứ sáu. Nếu cần cách tính mới cho tiền kiểm, phải Owner chấp thuận rõ trước.

Nếu giữ hợp đồng cũ, điều kiện cần về thời gian trước toàn bộ inner batch theo đề xuất reserve riêng là chi phí outer đã tính + chi phí chuẩn bị ngoài inner + 120 + 60 không vượt 300. Vì vậy tổng chi phí ngoài batch trước khi bắt đầu phải không vượt 120 s; đây chỉ là điều kiện cần, không phải số đo phần dư. Còn phải đáp ứng các cap khác, không tính trùng thời gian/counter, không tiêu dự trữ để làm việc thường.

**Hướng ưu tiên H1:** Thu hồi một lượt hồ sơ lịch sử từ Work 01 (terminal/preflight/export log và ledger có sẵn); nếu đủ thì chốt AP04/05 theo hợp đồng cũ. Chỉ xin quyền C/P khi có cận bảo vệ và ngân sách còn đủ. Không lặp lại các hồ sơ đã đối chiếu.

**Hướng dự phòng H2:** Nếu H1 không thể xác lập phần còn lại, Owner cần phân xử điều khoản bổ sung *prospective* cho công việc chưa thực hiện. Giữ ledger quá khứ UNKNOWN; không tuyên bố hoàn thành giới hạn cumulative 300 s cũ, không reset hoặc chuyển dư giả định. Đề xuất giữ nguyên các trần inner V03 cho 5 fixture và 18 s preflight trong cùng envelope; xác định riêng phạm vi và cap cho custody và nếu cần probe bổ sung, dựa trên kế hoạch/cận chứng minh được. Không có căn cứ số học để tự ấn định các cap bổ sung. Mọi thay đổi về phạm vi hạch toán/outer ceiling/extra preflight cần distinct review và Owner approval riêng, chỉ có hiệu lực tương lai. Nếu không thể chứng minh các cơ chế đủ điều kiện thì giữ HOLD. H2 không giảm isolation, hard enforcement, oracle independence, số ca, bitwise envelope, source pin, TEST boundary hoặc các nghĩa vụ PR04.

## 6. Bước tiếp theo duy nhất đề xuất

Owner phân xử hợp đồng bổ sung về thứ tự authority C/P/Q/S ở mức thiết kế; cho phép thực hiện một lượt thu hồi bằng chứng lịch sử H1 trong phạm vi đọc đã được phép, chưa cấp quyền đồng bộ/tiền kiểm/fixture hoặc ngân sách mới. Trình kết quả ledger có nguồn và exact plan/cap C/P cho distinct review; nếu H1 thiếu thì trình riêng H2, không tự thay thế hợp đồng. Không mở phase mới hoặc tái review L1.

L1 FORMALLY ACCEPTED; L2 OPEN HOLD (không đình chỉ); L3 LOCKED. `REMAINING_OUTER_BUDGET = UNKNOWN`; `SYNTHETIC_FIXTURE_EXECUTION_AUTHORIZED = FALSE`; `SCIENTIFIC_EXECUTION_AUTHORIZED = FALSE`; TEST LOCKED. Không tạo V04, không sửa source/manifest, không dispatch fixture, không roster, seed tensors, model forward, training, không mở PR04–06/F2. Không có thao tác Machine-1 hoặc task/lease/job mới trong lần lập proposal này.

**Reuse first — Adapt second — Build only what is missing.**

ICC — Science of Building Intelligence.
