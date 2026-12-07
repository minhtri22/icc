# ICC F1 PR03 — Thu hồi bằng chứng H1 và đề xuất điều khoản H2

**Operation:** `ICC_F1_PR03_L2_QUALIFICATION_CONTRACT_RECONCILIATION_AND_HISTORICAL_EVIDENCE_RECOVERY`
**Vai trò:** Tác giả — thu hồi hồ sơ lịch sử và phân xử thẩm quyền qualification.
**Disposition:** `H1_RECOVERY_PARTIAL_H2_PROPOSED_L2_OPEN_HOLD`

## 1. Mốc và quyền

Owner chấp thuận phân định C/P/Q/S ở cấp thiết kế, cho phép thu hồi H1 và đề xuất H2 nếu thiếu bằng chứng. Không cấp quyền đồng bộ ghi, tiền kiểm, dispatch hoặc khoa học.
- Parent proposal: commit 54bb446e995d467c97d4a53be4ab4e585d9bc5ec, SHA-256 `05775baf9d36e0ffc4bc011feaee0de871bf911033010d3c2775cb2ca6962ab1`, Git blob ed501dde06483023b461d6a4db4550cd77ab4260 đã đối chiếu.
- Exact V03: `63583e00e4263f4f495541cbed7349b2d8aa4dd5`, manifest SHA-256 `88c19d9b5431f0c71068014a79577701d0f27ac6f0268896eac44a493d64e0be`.
- L1 receipt SHA-256 `e13a6fb0757a5bc2e19465ae0b59df616fef421cb6c20ed1cfb91d4c80cc0768`. Bảo toàn L1, không review lại.

## 2. Kết quả H1

Đã tìm kiếm lịch sử hội thoại và thư viện tài liệu, đọc toàn bộ hai báo cáo gốc đã được Owner cung cấp:
- ICC_F1_PR03_PHAN_XU_CUONG_CHE_TOI_THIEU_V01.md, 14.683 byte, mục 1–3. Gắn candidate 94a99a6c và manifest 35d5d63f. Có quan sát tiền kiểm V01: Job Object chỉ có KILL_ON_JOB_CLOSE, working-set flags 0xA với trần cứng tối đa tắt; đối chiếu nguồn/runtime trên đĩa. Báo cáo nêu chưa đủ chứng minh actual isolation, RSS bound, thread/time/output và cleanup cho cùng worker. Không có ledger thời lượng/tài nguyên toàn operation; các cận đầu ra F01/F03 chỉ thuộc source V01, không tự chuyển sang V03.
- ICC_F1_PR03_BAO_CAO_KHAC_PHUC_V02_VI.md, mục 1–5, candidate 04095d47, manifest 22838038. Ghi kiểm tra cú pháp tám mô-đun, công bố bảy tệp thay đổi, không ghi nhận GitHub Actions run cho lần đẩy, không task/lease/job Core mới. Mục 3 xác nhận thiếu sổ thời gian hoạt động, số luồng, RSS, tổng byte và các chi phí áp dụng; remaining outer UNKNOWN. Đây là báo cáo tác giả, không phải log đo tài nguyên gốc.
Không lặp lại Opening/WP01 readback 6064/6066; kế thừa hai receipt và giới hạn đã xác lập. Không dùng số byte file hoặc số lần dispatch để suy đoán chi phí tổng. Không truy cập trực tiếp được log nội bộ Work 01 ngoài hồ sơ đã cung cấp; tìm kiếm không thu được raw resource ledger, log đủ số đo hoặc preflight receipt hoàn chỉnh. Không kết luận chúng đã bị xóa hoặc chưa từng được tạo. Không có bằng chứng đủ để xác lập cận trên bao phủ toàn bộ lịch sử.

| Nghĩa vụ | Disposition |
|---|---|
| AP03 | HOLD — chưa đồng bộ/đọc lại V03 trên Machine-1 |
| AP04 | PARTIAL — report thu hồi; thiếu raw duration/peaks/counters/cleanup của tiền kiểm, các lượt implementation/publication nếu thuộc scope |
| AP05 | UNKNOWN — không xác lập phần dư hoặc chứng minh cumulative outer compliance |
| AP06–AP08 | NOT_ESTABLISHED — quan sát V01 có giá trị chẩn đoán, không phải chứng minh cưỡng chế cho V03 |
| AP09 | PARTIAL_METADATA_ONLY — chưa có loaded-runtime/FP hiệu lực |
| AP10 | NOT_GRANTED — Owner chưa cấp admission |

## 3. Đề xuất H2 — điều khoản prospective, không hồi tố

Giữ lịch sử nguyên trạng: outer 300 s cũ, reserve 60 s, consumption/remaining UNKNOWN, cumulative compliance NOT_ESTABLISHED. Không reset, xóa hoặc giả định ngân sách cũ chưa tiêu thụ. Không suy ra vi phạm thực tế từ thiếu dữ liệu. Nếu Owner quyết định thay đổi hợp đồng, công nhận rõ nghĩa vụ chứng minh cumulative 300 s lịch sử không thể được nghiệm thu dựa trên hồ sơ hiện có; chỉ có thể nghiệm thu phạm vi tương lai theo addendum được duyệt riêng. H2 không biến thiếu bằng chứng vận hành thành PASS.

**Đề xuất ceiling để Owner và reviewer phân xử, chưa có hiệu lực, chưa chứng minh tính khả thi:** một phong bì tiếp tục hữu hạn cho phần chưa thực hiện, không vượt cấu trúc 300 s của original opening: tối đa 120 s chuẩn bị ngoài inner (bao gồm C, các khoản phục vụ P được duyệt ngoài inner nếu cần và chi phí áp dụng); giữ nguyên 120 s inner (18 s P + 86 s F01–F05 + 16 s kết thúc); giữ riêng 60 s outer reserve. Đây là trần prospective đề xuất, không phải phần còn lại của ngân sách cũ. Giữ trần outer 1 luồng worker, 1 GiB RSS, 32 MiB evidence; inner 1 luồng, 256 MiB RSS, 2 MiB, 5 worker launches/cases, zero retries. Không cấp thêm launch ngầm. Không coi 120 s chuẩn bị là thời gian đã đo hoặc cấp riêng tự động. Trước khi phê duyệt triển khai, phải có plan chính xác cho C, P và cận chi phí/cơ chế bảo vệ, giới hạn output/cleanup và launch accounting; nếu không chứng minh được thì không cấp quyền. Chi phí từng hoạt động ghi một lần vào ledger prospective, chiếu vào tất cả phạm vi áp dụng. Báo cáo riêng chi phí lịch sử UNKNOWN. Không có quyền tự gia hạn hoặc tái cấp.

C: chỉ đồng bộ exact V03 và receipt bằng cơ chế được phép, bảo toàn workspace, có binding hợp lệ và giới hạn riêng được xác nhận; không chạy fixture.
P: chứng cứ trước hoạt động gồm cơ chế bảo vệ đủ hiệu lực và grant; bằng chứng entry gắn đúng worker; 18 s preflight nằm trong inner; không phát sinh lần launch thứ sáu. Nếu probe riêng cần thiết thì phải đặc tả và phân xử riêng, chưa được phép. Không chấp nhận sampling-only hoặc cấu hình không chứng minh được chặn trên; không đòi terminal proof trước khi hoạt động tương ứng kết thúc.
Q: chỉ thực hiện khi C/P và ledger prospective được nghiệm thu, Owner cấp exact Q grant; giữ đủ F01–F05, oracle độc lập, numerical envelope, zero retries, actual enforcement, terminal evidence, independent L2 acceptance.
S: giữ nguyên PR04 admission, PR05 acquisition, PR06 TEST riêng; không thay đổi science, V02, Charter, roadmap hoặc source/manifest.

## 4. Quyết định tiếp theo

Đề nghị một distinct review của H2: đánh giá tính hợp lệ của phân tách historical UNKNOWN / prospective qualification, scope/caps, launch accounting, thứ tự C/P/Q/S và bảo toàn mọi nghĩa vụ. Sau đó Owner mới phân xử có chấp thuận điều khoản bổ sung hay không. Không lặp lại tìm kiếm lịch sử nếu không có nguồn mới. Nếu có raw log phù hợp về sau, bổ sung vào ledger lịch sử mà không hồi tố authority.

L1 FORMALLY ACCEPTED — L2 OPEN HOLD — L3 LOCKED. Không V04, không đổi source/manifest, không task/lease/job mới, không Work, không đồng bộ ghi Machine-1, không preflight mới, không dispatch F01–F05 (0/5 kế thừa), không roster, tensor seed thật, model forward hoặc training. `SYNTHETIC_FIXTURE_EXECUTION_AUTHORIZED = FALSE`; `SCIENTIFIC_EXECUTION_AUTHORIZED = FALSE`; TEST LOCKED; PR04–PR06/F2 chưa mở.

**Reuse first — Adapt second — Build only what is missing.**
ICC — Science of Building Intelligence.
