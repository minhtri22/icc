# ICC F5 DL01 D5 — Functional Gradient Alignment Assay V01

**Phạm vi:** DESIGN + MINIMAL IMPLEMENTATION ONLY. Parent CP84, canonical base d26ac4434ed6e3c89d3e8d3b7309eb54352b38ad. Không phải Owner runtime grant. Không TRAIN/TEST mới, không optimizer, không thay đổi model. Không merge main trước nghiệm thu.

## 1. Câu hỏi khoa học
Gradient của completion CE trên cùng Local TRAIN roster có đồng hướng với mục tiêu phân biệt chức năng tại frozen checkpoints hay không? Nếu có hoặc không, đóng góp của binary, EOS competition và EOS termination nằm ở khối nào? Phân xử cục bộ theo không gian tham số Euclidean, không suy luận trực tiếp về hướng Adam lịch sử, động lực nhiều bước hoặc nguyên nhân duy nhất.

Kế thừa D4 H-L/H-J FAIL_SCOPED; D5 read-only analysis cho thấy 94,07% (Local-only) và 92,51% (Joint, trên Local panels) của mức giảm CE đến từ hai thành phần liên quan EOS; đó không phải phân rã gradient. Các số liệu này là kết quả phân tích mô tả trong cuộc hội thoại, chưa phải scientific lineage mới. D5 cơ chế nội tại vẫn UNRESOLVED.

## 2. Roster và phạm vi
- Exact Local TRAIN file SHA-256 e6bf3d2608a7fa28e0baf9b1fdaac62baf522220a06a6d5e4f04d497850ef20b, acquisition SHA-256 542c64b6fa21dfcc7b3e4dec7060934c3e7884af1631a377ddb06e8255316d0a.
- 512 rows, 128 mỗi toán tử; 320 selected operand flips, 480 oracle-changing operator contrasts, 64 oracle-changing role-order swaps; 512 unselected-bit flips và 256 serialization invariance controls. Unique unordered semantic pairs; functional pairs định hướng label 1 -> label 0.
- Role-order swaps chỉ là role-order sensitivity: TRAIN không chứa đổi riêng một vai trò theo định nghĩa L_role D4 TEST. Không bù bằng TEST. Invariance chỉ báo cáo gap, không thêm gradient mục tiêu.
- 18 weights/panels tại update 0,304,608; 3 paired initial duplicates phải khớp cả hash và bytes/panels. Chỉ 15 unique checkpoints. Cả L và M dùng cùng Local TRAIN roster; gradient trên checkpoint M không đại diện mixed-task gradient lịch sử.

## 3. Objective/cotangent
Mỗi Local row có hai completion targets. L=(B+G+E)/2. B là binary CE trên hai bit logits, G=softplus(z_EOS-logsumexp(z_0,z_1)) ở target đầu, E là three-class EOS CE ở target thứ hai. Cotangent L phải bằng (cot_B+cot_G+cot_E)/2 và bằng trực tiếp (softmax-onehot)/(2N).

Functional margin m=z_1-z_0 tại target đầu. Pair i có label 1, j label 0: F=mean(softplus(-(m_i-m_j))). Riêng operator dùng m_i-mean(m|q_i) toàn roster; adjoint phải truyền qua centering, không detach. Chỉ ba F riêng, không thêm aggregate F hoặc loss vào training. Báo cáo separation, raw separation, both-end binary correctness và invariance gap; pair separation không đồng nghĩa hai đáp án đúng. Centering loại hướng operator-only constant, không chứng minh độc quyền phụ thuộc nhân quả.

## 4. Implementation
Adapter Python độc lập dưới docs. Tái sử dụng model.advance, model.head và model.head_back (gọi cell_back bên trong). Tách đúng recurrent adjoint loop hiện hữu thành hàm nhận arbitrary logit cotangent; không sửa mi01/model.py, không tạo framework. Dùng 8 chunks x 64 rows, cache một lần; cotangent được chuẩn hóa toàn 512 rows trước khi chia chunks. Head/backward thứ tự khớp native teacher. Gradient F không dùng EOS logit trực tiếp; khối EOS có norm F=0 theo cấu trúc, cosine UNDEFINED.
 
6 sweeps/checkpoint: B,G,E,F_operand,F_operator,F_role_order. L tái lập tuyến tính, không sweep thứ 7. Return raw vectors, loss values, pair metrics, cosine, dot, norm, RMS và component dots trên global và 6 nhóm tham số disjoint: embedding160, recurrent400, projection272, routing16, cell290, EOS17 (tổng1155). Dot toàn model bằng tổng block dots. D=dot(gL,gF), local infinitesimal change under -eta*gL là -eta*D. Cosine undefined khi một norm <=1e-12; |A|<=0.1 là vùng mô tả near-orthogonal, không phải scientific competence threshold. Raw values bảo toàn; không pooled rescue, không IID claims, không chọn checkpoint.

## 5. QA tối thiểu trước scientific admission
- Exact source pins mi01/model.py bc2b8f7002b7965c42b679a2a7432dfb20b670d1fb28ca3a27c0c3a83fb6ac23 và mi01/verifier.py cc810b7e0c45b5cc67ee1ec357fb642f57ba839f2876ab000d64dfe654601259.
- Prepare đọc cả 18 weight/panel seals, xác minh roster/oracle, paired initial identity, 15 unique hashes; không gọi model.
- Tolerance FP64 historical teacher logits/cotangent/dot parity: atol=rtol=2e-12; lưu max absolute logit error. Frozen weight bytes trước/sau phải exact.
- Fixture phi khoa học: tất cả 6 logit cotangents bằng finite difference; prior-only control và centering adjoint; native teacher logit/CE/gradient parity; directional derivatives theo 6 blocks với fixture synthetic. Không thực hiện trên scientific weights/roster. Fixture source staged, chưa chạy.
- Không thay thế kiểm tra parameter-gradient parity bằng logit-cotangent identity; qualification fixture phải kiểm tra cả hai.
- Lỗi kỹ thuật, thiếu evidence hoặc sai pin không trở thành FAIL khoa học.

## 6. Scientific accounting đề xuất
15 unique checkpoints; 7.680 sequence rows, 161.280 forward recurrent transitions, 15.360 forward heads, 90 full-roster backward sweeps (720 batch backward calls), 967.680 backward recurrent transitions, 92.160 backward heads. 0 optimizer, 0 new parameters, 0 TEST, 0 retries. Logical counts không bao gồm qualification fixture phi khoa học. Không chạy lại D4 hoặc bất kỳ scientific acquisition nào. Runtime physical cap và exact one-shot runner/admission chưa được chốt; adapter không có CLI hoặc tự động dispatch. Không sử dụng Research Adapter.

## 7. Diễn giải
D dương hỗ trợ tiêu chí F tại điểm xét; D âm đối kháng; gần 0 hoặc undefined cần đọc cùng norm và component dots. B đồng hướng còn G+E đối kháng là bằng chứng local gradient contribution, không tự động chứng minh EOS gây ra thất bại. Norm nhỏ ở block chỉ là độ nhạy tham số tại điểm đó, không tự động chứng minh mất thông tin. Nếu các seed/step không nhất quán, ghi UNRESOLVED về kết luận nhất quán. Không dùng cosine làm verdict competence hoặc suy ra Adam update thực tế. Không ghi lineage dựa trên design hoặc lỗi kỹ thuật.

## 8. Trạng thái
DESIGN + IMPLEMENTATION CANDIDATE; fixture source only; scientific dispatch LOCKED. Canonical 60 lineage records preserved. CP84 không thay đổi. Cần technical qualification tối thiểu trước khi đề xuất runtime admission; không mở thêm nhánh kiến trúc hoặc thực nghiệm khác.
