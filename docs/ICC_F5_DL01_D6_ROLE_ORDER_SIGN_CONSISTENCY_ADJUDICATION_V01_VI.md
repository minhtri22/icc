# ICC F5 DL01 D6 — Phân xử tính nhất quán về dấu của thứ tự toán hạng

**Operation** `ICC_F5_DL01_D6_ROLE_ORDER_SIGN_CONSISTENCY_ADJUDICATION`  
**Phạm vi** CP100 → phân xử hồi cứu trên sáu checkpoint B1155 ở update 608, cùng Local TRAIN lịch sử. 2026-12-14 ICT.

Dấu trực tiếp của `u−v` khớp quan hệ toán hạng ở **767/1.536** endpoint có hai giá trị khác nhau. Khi hoán đổi vai trò, **45/768** cặp đổi dấu và **22/768** đúng chiều ở cả hai đầu. Ba model giữ một dấu trên cả 512 endpoint mỗi model. Với phép đổi duy nhất token toán tử, **1.869/2.304** cặp giữ dấu và **933/2.304** có dấu đúng ở cả hai đầu. Các số đếm gộp mô tả bộ dữ liệu cố định và không coi các so sánh dùng chung endpoint là quan sát thống kê độc lập.

## Canonical lineage ở CP100

Đọc toàn bộ 72 ID duy nhất từ blob `be07c7ccfba0f39460f91c6d7f48d02cf5a5ba56`, main `203c7db1dffa5eeef96f42d8cc501d3d71c336cc`. Xác minh blob 69 mục ở CP99 là tiền tố nguyên vẹn. [Lineage CP100](https://github.com/minhtri22/icc/blob/203c7db1dffa5eeef96f42d8cc501d3d71c336cc/lineage.md)

| Cụm | PASS_SCOPED | FAIL_SCOPED | UNRESOLVED |
|---|---:|---:|---:|
| LC01 | 5 | 1 | 1 |
| CP01 | 6 | 0 | 1 |
| TS01 | 7 | 0 | 1 |
| TR01 | 5 | 3 | 3 |
| MI01 | 0 | 7 | 2 |
| DL01-D0 | 3 | 2 | 1 |
| DL01-D1 | 2 | 2 | 1 |
| DL01-G2 | 1 | 1 | 3 |
| DL01-D4 | 0 | 2 | 0 |
| DL01-D5 | 4 | 0 | 1 |
| DL01-D6 | 7 | 0 | 0 |
| **Tổng CP100** | **40** | **18** | **14** |

LC01, CP01 và TS01 xác lập năng lực trong các contract riêng về cell, hợp thành tới độ sâu 3 và sử dụng lịch sử có cấu trúc. TR01 ghi nhận transfer phụ thuộc seed. MI01 và D0 xác định thất bại năng lực tích hợp và lỗi chính ở thứ hạng bit đầu. D1 và G2 thử các thay thế ở interface và downstream, còn D4 cho thấy Local-only chưa cứu được năng lực Local ở ngân sách khóa. D5–D6 định vị hạn chế quan sát được trong vai trò, routing, cell và biên đầu ra. Cơ chế gây thất bại trong quá trình học vẫn ở `DL01-D5-K05 UNRESOLVED`.

## Bằng chứng và đối chiếu chính xác

Đọc qua Remote-MCP Ordinary Native Core trên `machine-1`, task `tsk_8b4e3f8327f55faded5adb2b`, binding generation 1. Sáu tệp JSON nguồn lấy từ `diagnostics/ICC_F5_DL01_D6_BOUNDARY_TRACE_OPERATOR_V01/evidence` theo offset liên tục tới EOF, tổng 9.645.603 byte. Tự tính SHA-256 toàn tệp trên byte đọc được và đối chiếu từng mục trong terminal. Một phép tính thứ hai trên bản tệp đóng băng cùng digest xác nhận ma trận dấu, các số đếm swap và operator. Terminal, monitor và intent đều khớp seal. Seal weights và panel TRAIN ở update 608 khớp giữa từng trace, intent D6 và acquisition D4. [Phân xử CP100](https://github.com/minhtri22/icc/blob/419b98778a72072fb7541f713bc5869f3b9554c3/docs/ICC_F5_DL01_D6_NATIVE_ROLE_ROUTING_CAPACITY_ADJUDICATION_V01_VI.md)

| Trace JSON | Byte | SHA-256 |
|---|---:|---|
| L-113 | 1.605.035 | `c204f0f893519dcf444cc7e5eb4a78b511cd8646bb7c937733a84d1c1d845976` |
| L-227 | 1.616.506 | `6d49fb55a161c942ea4e9d7e3eaf5c76086d99dce34c3dd2ec7ccc9619abcfbb` |
| L-349 | 1.587.865 | `102e00a11bc40f987125ff4833849b8798895a2de72f27c5e9c63d63402f7f86` |
| M-113 | 1.598.168 | `36bacd5b7a5f2d4443c0cec6617ef90f364481c600118c9ea21063e81ad0ceeb` |
| M-227 | 1.617.893 | `d9ad8a6ddd191a0e4df0a8ecd8600587d40f922d42ac6920cc34b34a0e1c56e3` |
| M-349 | 1.620.136 | `ee45cd397f9e0b6846448073fdf57cbeb8f5d0c20d712099c268e800c15656f9` |

- Terminal D6 `b552c8332799ac56ab1a79ad4e9c26b252b3dd8bcf28d1d959285784bf688405`, monitor `89a730ecf6e6ba49fdfc632089074dd3d8aa61669123583c248d57c20c3a269c`, intent `bba6dd73fd0e9ddce704be82884a62e13aeef776dd57f4f5a5a0889afcc4d91e`.
- Roster `L.train.json` `e6bf3d2608a7fa28e0baf9b1fdaac62baf522220a06a6d5e4f04d497850ef20b`, acquisition `542c64b6fa21dfcc7b3e4dec7060934c3e7884af1631a377ddb06e8255316d0a`, D4 `result.json` `d3946e89d4f7a5a6699ad13d7b0aa6e6d0611e4b479dafea15dc665d1ec08096`.

## Năng lực sáu model

D4 là TEST đã đóng băng. Native Core trả lại terminal lịch sử 6709, trạng thái SUCCEEDED, exit 0, từ terminal cache của đúng proxy `rjob_f2aecd104735a32d2665aabda89b4445`. SHA-256 của kết quả khớp receipt D4. Cả sáu model đều `NOT_ESTABLISHED` về acquisition và trượt chuẩn competence theo contract D4. H-L và H-J đều FAIL_SCOPED. [Receipt TEST D4](https://github.com/minhtri22/icc/blob/51dc1cf199d2f5a240c9f9041379bd330b124fab/docs/ICC_F5_DL01_D4_ACTUAL_TEST_SCIENTIFIC_RECEIPT_V01.md)

| Model | D4 TEST strict | Nhóm strict đầy đủ | Đổi giá trị toán hạng | Đổi toán tử | Đổi vai trò |
|---|---:|---:|---:|---:|---:|
| L-113 | 706/1.024 | 0/128 | 4/640 | 500/960 | 10/320 |
| L-227 | 706/1.024 | 0/128 | 25/640 | 427/960 | 21/320 |
| L-349 | 704/1.024 | 0/128 | 0/640 | 512/960 | 0/320 |
| M-113 | 734/1.024 | 3/128 | 87/640 | 420/960 | 14/320 |
| M-227 | 722/1.024 | 3/128 | 56/640 | 403/960 | 16/320 |
| M-349 | 704/1.024 | 0/128 | 44/640 | 405/960 | 10/320 |

D6 tái kiểm tra đẳng thức routing và cận CP100 trên đủ 3.072 endpoint, cùng tích secant common và antisymmetric trên đủ 1.536 cặp. Các trung bình endpoint dưới đây dùng 128 endpoint oracle-changing trên mỗi model. Hai hệ số secant dùng 64 cặp oracle-changing mỗi model.

| Model | δ(S) | osc(x) | osc(ρ) | TV(l,r) | Mean abs(u−v) | abs(u−v)/osc(ρ) | Alignment theo TV | Mean abs K_s | Mean abs K_a |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| L-113 | 0,128647 | 0,033795 | 0,000841 | 0,942435 | 0,000139 | 0,154532 | 0,163796 | 0,112848 | 0,305580 |
| L-227 | 0,092346 | 0,167617 | 0,005138 | 0,504562 | 0,001046 | 0,202730 | 0,397302 | 0,284257 | 1,155551 |
| L-349 | 0,084952 | 0,138579 | 0,006931 | 0,434520 | 0,002564 | 0,371021 | 0,854549 | 0,273890 | 0,288540 |
| M-113 | 0,389289 | 0,160226 | 0,033950 | 0,023746 | 0,000588 | 0,017059 | 0,707265 | 0,192822 | 0,019126 |
| M-227 | 0,198415 | 0,296870 | 0,023324 | 0,119530 | 0,002333 | 0,095058 | 0,768791 | 1,792856 | 0,067928 |
| M-349 | 0,476946 | 0,423950 | 0,185769 | 0,833526 | 0,142732 | 0,785613 | 0,939577 | 1,333974 | 1,205612 |

Local-only có trần routing thấp hơn Joint. Trong 192/192 cặp oracle-changing của Local-only, hệ số antisymmetric lớn hơn hệ số common theo trị tuyệt đối. M-113 và M-227 khai thác ít khoảng routed values trên các đầu mút này. M-349 có khoảng phân biệt lớn nhất và vẫn giữ dấu âm trên toàn bộ 512 endpoint đã lưu.

## Tính nhất quán về dấu

Đọc lại 512 prompt theo thứ tự roster đã niêm phong. Kiểm tra token Local TRAIN, hai thứ tự tuần tự hóa, vai trò, truth bit và khóa ngữ nghĩa tại từng ordinal của cả sáu trace. Dùng `g = x_truth[lhs] − x_truth[rhs]` và `gap = f[0] − f[1] = u−v`. Dấu dương được xác định bởi `lhs > rhs` ở cả bốn toán tử. Số đếm chính dùng dấu nghiêm ngặt, với 0 nếu hiệu đúng bằng 0. Kiểm tra độ nhạy với vùng quanh 0 có bán kính 2×10⁻¹² cho cùng kết quả. Endpoint bằng nhau được ghi riêng làm đối chứng.

| Model | Đúng khi g = −1 | Đúng khi g = +1 | Tổng đúng khi g ≠ 0 | Khi g = 0, dấu − / 0 / + | Min abs(u−v) |
|---|---:|---:|---:|---:|---:|
| L-113 | 120/128 | 12/128 | 132/256 | 240 / 0 / 16 | 6.574807e-7 |
| L-227 | 66/128 | 57/128 | 123/256 | 137 / 0 / 119 | 4.297361e-6 |
| L-349 | 128/128 | 0/128 | 128/256 | 256 / 0 / 0 | 1.631094e-3 |
| M-113 | 0/128 | 128/128 | 128/256 | 0 / 0 / 256 | 1.762333e-4 |
| M-227 | 24/128 | 104/128 | 128/256 | 51 / 0 / 205 | 7.098737e-5 |
| M-349 | 128/128 | 0/128 | 128/256 | 256 / 0 / 0 | 1.550731e-3 |

## Hoán đổi vai trò

Mỗi prompt có đúng một đối tác chỉ đổi chỗ hai token vai trò ở cùng toán tử, cùng các truth bit và cùng serialization. Có 256 cặp mỗi model, 128 cặp toán hạng khác nhau và 128 cặp bằng nhau. 64 cặp khác nhau thuộc Q2/Q3 làm đổi đáp án oracle. Một cặp đúng cả hai chiều phải đổi dấu và khớp hướng truth ở cả hai đầu.

| Model | Đổi dấu, g ≠ 0 | Đúng cả hai đầu, g ≠ 0 | Đổi dấu, oracle đổi | Đúng dấu cả hai đầu, oracle đổi | Đúng bit đầu ra cả hai đầu, oracle đổi |
|---|---:|---:|---:|---:|---:|
| L-113 | 20/128 | 12/128 | 20/64 | 12/64 | 0/64 |
| L-227 | 9/128 | 2/128 | 0/64 | 0/64 | 0/64 |
| L-349 | 0/128 | 0/128 | 0/64 | 0/64 | 0/64 |
| M-113 | 0/128 | 0/128 | 0/64 | 0/64 | 0/64 |
| M-227 | 16/128 | 8/128 | 16/64 | 8/64 | 0/64 |
| M-349 | 0/128 | 0/128 | 0/64 | 0/64 | 0/64 |

Chi tiết theo toán tử, mỗi ô ghi số đổi dấu / số đúng cả hai đầu trên 32 cặp toán hạng khác nhau.

| Model | Q0 AND | Q1 XOR | Q2 implication | Q3 reverse implication |
|---|---:|---:|---:|---:|
| L-113 | 0 / 0 | 0 / 0 | 8 / 6 | 12 / 6 |
| L-227 | 0 / 0 | 9 / 2 | 0 / 0 | 0 / 0 |
| L-349 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| M-113 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| M-227 | 0 / 0 | 0 / 0 | 0 / 0 | 16 / 8 |
| M-349 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |

## Bảo toàn khi đổi toán tử

Ghép token prompt giống hệt ngoài token toán tử, giữ nguyên cả thứ tự vai trò và serialization. Mỗi model có 128 bộ bốn toán tử, gồm 64 bộ có toán hạng khác nhau. Sáu cặp toán tử không thứ tự trong mỗi bộ cho 384 so sánh trên toán hạng khác nhau và 384 đối chứng bằng nhau. Cột cuối gộp hai hướng vai trò vào một context và đòi cả tám dấu đúng.

| Model | Cặp giữ cùng dấu | Cặp đúng cả hai đầu | Cặp sai cả hai đầu | Bộ bốn cùng dấu | Bộ bốn đúng cả bốn | Context đúng cả hai hướng × bốn toán tử |
|---|---:|---:|---:|---:|---:|---:|
| L-113 | 340/384 | 176/384 | 164/384 | 52/64 | 26/64 | 0/32 |
| L-227 | 137/384 | 61/384 | 76/384 | 0/64 | 0/64 | 0/32 |
| L-349 | 384/384 | 192/384 | 192/384 | 64/64 | 32/64 | 0/32 |
| M-113 | 384/384 | 192/384 | 192/384 | 64/64 | 32/64 | 0/32 |
| M-227 | 240/384 | 120/384 | 120/384 | 16/64 | 8/64 | 0/32 |
| M-349 | 384/384 | 192/384 | 192/384 | 64/64 | 32/64 | 0/32 |

L-227 đổi dấu trong 247/384 cặp chỉ đổi toán tử, và cả 64 bộ bốn của model này đều có cả dấu âm lẫn dương. L-113 giữ dấu qua đủ bốn toán tử ở 52/64 bộ một hướng, nhưng chỉ 26 bộ giữ đúng dấu. M-227 đạt 16/64 bộ cùng dấu và 8/64 đúng dấu xuyên suốt.

Chi tiết theo cặp toán tử, mỗi ô ghi số giữ dấu / số giữ dấu đúng trên 64 so sánh.

| Model | Q0–Q1 | Q0–Q2 | Q0–Q3 | Q1–Q2 | Q1–Q3 | Q2–Q3 |
|---|---:|---:|---:|---:|---:|---:|
| L-113 | 64 / 32 | 56 / 30 | 52 / 26 | 56 / 30 | 52 / 26 | 60 / 32 |
| L-227 | 55 / 25 | 0 / 0 | 0 / 0 | 9 / 2 | 9 / 2 | 64 / 32 |
| L-349 | 64 / 32 | 64 / 32 | 64 / 32 | 64 / 32 | 64 / 32 | 64 / 32 |
| M-113 | 64 / 32 | 64 / 32 | 64 / 32 | 64 / 32 | 64 / 32 | 64 / 32 |
| M-227 | 64 / 32 | 64 / 32 | 16 / 8 | 64 / 32 | 16 / 8 | 16 / 8 |
| M-349 | 64 / 32 | 64 / 32 | 64 / 32 | 64 / 32 | 64 / 32 | 64 / 32 |

Đối chứng truth bằng nhau có 1.878/2.304 cặp đổi toán tử giữ cùng dấu khác 0. Ba model dấu cố định giữ 384/384 cặp toán hạng khác nhau cho mỗi model nhưng chỉ đúng 192/384 ở cả hai đầu. M-349 vì thế có routing contrast và khoảng tách toán hạng lớn, cùng dấu âm bền vững qua thay đổi vai trò lẫn toán tử trên roster này.

## Phân xử scoped và quyền thực thi

- **DL01-D6-K08 FAIL_SCOPED.** Mệnh đề dấu trực tiếp của khoảng cách toán hạng nhất quán với thứ tự truth thất bại trên cả sáu checkpoint. Dấu đúng ở cả hai đầu vẫn xuất hiện trong 20 cặp oracle-changing, và cả 20 cặp đó đều trượt điều kiện đúng bit ở hai đầu.
- **DL01-D6-K09 PASS_SCOPED.** Ba model có thiên lệch dấu cố định quan sát được trên đủ 512 endpoint; ba model còn lại đổi dấu ở một phần các cặp hoán đổi.
- **DL01-D6-K10 PASS_SCOPED.** Bảo toàn dấu qua toán tử xuất hiện cả khi dấu đúng lẫn khi dấu sai. 0/192 context giữ dấu đúng đồng thời ở hai hướng vai trò qua đủ bốn toán tử.

Phép phân xử kiểm tra dấu nội tại đã lưu. Khả năng mang thông tin ở độ lớn hoặc ở biểu diễn khác, và nguyên nhân trong quá trình học, vẫn chưa được phân xử. Đây là đối chiếu hồi cứu có kiểm chứng, chưa có distinct reviewer attestation. D4 TEST cung cấp bối cảnh năng lực. K08–K10 chỉ dùng D6 Local TRAIN. F5 OPEN. Số job Remote-MCP mới, model calls, training, probe, rules và thay đổi kiến trúc đều bằng 0. Research Adapter không được dùng.
