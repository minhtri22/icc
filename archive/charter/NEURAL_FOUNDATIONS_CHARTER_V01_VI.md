# HIẾN CHƯƠNG NGHIÊN CỨU KIẾN TRÚC NEURAL MỚI

**Research Charter v0.1 | 02.12.2026**  
**Trạng thái:** Bản đề xuất trình Owner phê duyệt  
**Tên chương trình tạm:** Information–Computation–Continuation (ICC)  
**Phạm vi:** Chương trình độc lập; không đồng nhất với Reflection E3.

## 01. Tầm nhìn và sứ mệnh

Xây dựng một họ kiến trúc neural có nền tảng toán học rõ ràng, khả năng học thực sự, chuyển giao tri thức, thực hiện logic và suy luận sâu có kiểm chứng; có con đường mở rộng tới quy mô hàng tỷ tham số (B-scale) với chất lượng và chi phí cạnh tranh.

**Nguyên tắc khai sinh: chứng minh nền tảng trước, mở rộng hệ thống sau.** Không xây một mạng lớn gồm nhiều cơ chế chưa được phân xử rồi quay lại giải thích vì sao nó hoạt động. Mỗi bước phải tạo ra một tri thức có thể bảo toàn, bác bỏ hoặc tái lập.

Ba trục định danh của chương trình là **Information – Computation – Continuation**: hệ có toán hạng cần thiết, thực hiện được phép tính cần thiết và để lại trạng thái đủ cho phép tính tiếp theo. Learning là cơ chế hình thành năng lực; selectivity, causality và efficiency là ràng buộc xuyên suốt. Không mặc định các trục là những module vật lý riêng.

### Cam kết chiến lược
- Khởi đầu với những phép thử nhỏ, ưu tiên CPU khi đủ khả năng phân xử. Quy mô nhỏ là công cụ khám phá cơ chế, không phải giới hạn sản phẩm cuối.
- Mỗi lần mở rộng phải có câu hỏi khoa học và lợi ích dự kiến rõ ràng. Không tăng tham số để che giấu thất bại cơ chế.
- Năng lực reasoning phải được chứng minh bằng kết quả, ràng buộc logic và phép kiểm tra độc lập; không đồng nhất với lời giải thích dài hoặc chain-of-thought có vẻ hợp lý.
- Chấp nhận cơ chế quen thuộc nếu nó là lời giải tốt nhất; không lấy tính mới hình học hoặc tên gọi mới làm tiêu chuẩn thành công.

### Điều chưa được quyết định
Chưa khóa tên chính thức, primitive, loại memory, số layer, width, tokenizer, loss cụ thể hoặc mô hình mục tiêu B-scale. Không có tuyên bố hệ mới vượt Reflection E2, Transformer hay SSM. Charter không cấp quyền viết model, training hoặc mở E3.

## 02. Nền tảng khoa học và những bài học bắt buộc

Nguồn bài học là Reflection E2 Layer Science R1–R8 đã đóng scoped, Unified Six-layer Computational Model v1.2 và DRG K01–K10 (advisory). Các kết quả chỉ có thẩm quyền trong phạm vi evidence tương ứng; không chuyển thành bằng chứng rằng ICC đã hoạt động.

| Bài học đã rút ra | Quy tắc thiết kế hệ mới |
|---|---|
| L1 có giá trị nền tảng cao dù native projection nhỏ. | Không đánh giá computation chỉ bằng readout tức thời. |
| Signal và bias có thể tăng cùng lúc; 95/330 component-condition comparisons có signal value và worst-margin value trái dấu. | Đo cả signal, competing preference, margin và correctness khi contract phù hợp. |
| L6 MLP có signal–bias trade-off trên TMP; không phải universal bias corrector. | Không suy cơ chế nội tại từ total intervention effect; không hardcode bias suppression. |
| State Gate có trade-off theo context; Bypass Only không tốt trên mọi condition. | Không chọn route hoặc allocation chỉ từ một family. |
| DRG: norm preservation, conditioning và payload retention không đủ chứng minh information preservation/isolation. | Tách geometric properties khỏi functional properties; bắt buộc đối chứng âm. |
| DRG: local gain không bảo đảm continuation; dùng chung kernel không tạo bằng chứng độc lập. | Kiểm chứng composition và chi phí toàn chuỗi; phân biệt mức tương đương. |

Giữ nguyên các unknowns: first semantic formation, semantic preservation, selective isolation, exact mediation, continuation sufficiency và generalization. DRG Track A chưa xác minh đủ evidence; IR-R10 là FALSIFIED_SCOPED. RLR/SILM vẫn HOLD. Không tái sử dụng operator bị bác bỏ chỉ vì đổi tên.

**Phân loại tri thức:** theorem/identity (chứng minh toán học dưới giả thiết), source-derived property (thuộc implementation đã xác định), descriptive observation (mô tả), scoped causal effect (can thiệp có đối chứng), empirical qualification (theo protocol), hypothesis (chưa chứng minh). Mỗi claim phải ghi loại, domain, evidence và giới hạn; không nâng cấp loại bằng suy diễn.

## 03. Ba trục nền tảng và các tiên đề

| Trục | Hợp đồng tối thiểu | Điều kiện bác bỏ điển hình |
|---|---|---|
| I — Information | Toán hạng truy cập hợp lệ, đủ cho tác vụ xác định; phân biệt formation, preservation, accessibility và isolation. | Hai trạng thái quan sát giống nhau nhưng đòi hỏi kết quả khác nhau trong cùng contract. |
| C — Computation | Phép tính có khả năng học trên các toán hạng; xử lý vai trò, quan hệ, context và composition. | Có đủ toán hạng nhưng không vượt đối chứng matched-budget; thất bại trên quan hệ hoặc tổ hợp chưa thấy. |
| C — Continuation | Đầu ra đủ cho readout và/hoặc transition kế tiếp theo contract; không mất trạng thái cần bảo toàn. | Local gain đi cùng failure downstream, nhiễu payload hoặc sai temporal/reset semantics. |

### Tiên đề nghiên cứu
- **A01 — Causal information:** mọi toán hạng phải đến từ input, trạng thái quá khứ hoặc computation hợp lệ; không dùng gold, future token, counterpart oracle hoặc test label trong inference.
- **A02 — Task sufficiency:** sufficiency chỉ có nghĩa đối với hàm mục tiêu và miền hợp lệ. Nếu φ(S₁)=φ(S₂) nhưng f(S₁)≠f(S₂), không deterministic decoder nào chỉ dùng φ có thể đúng trên cả hai trạng thái.
- **A03 — Learnability:** primitive phải học từ supervision/objective hợp lệ, không chỉ giải bài khi toán hạng đã được chuẩn bị sẵn; phải đo optimization và generalization riêng.
- **A04 — Selectivity:** transformation hữu ích không mặc nhiên giữ protected information. Phải xác định readout/contract được bảo vệ và đo cross-interference; không mặc định projector là lời giải.
- **A05 — Composition:** một phép tính đúng cục bộ không đủ; cần khả năng truyền và sử dụng kết quả ở phép tính sau. Tách readout sufficiency khỏi transition closure.
- **A06 — Cost and falsifiability:** mỗi claim phải có phản ví dụ có thể bác bỏ, baseline phù hợp và hạch toán đầy đủ. Không dùng ngưỡng tùy ý để chứng nhận chân lý; ngưỡng thực nghiệm chỉ phục vụ quyết định trong phạm vi đã định.

Các tiên đề này khóa phương pháp và chức năng, không khóa toán tử hay chứng minh tính khả thi của kiến trúc cụ thể.

## 04. Hợp đồng cell và phân tầng ưu tiên

Một cell trừu tượng có input x, state s của quá khứ nếu cần, toán hạng a,b,q và kết quả c. Các hàm sau chỉ định nghĩa interface, không bắt buộc tách thành bốn module:

```
(a,b,q) = Aθ(x,s)       # formation / access
c       = Fθ(a,b,q)     # relational computation
x'      = Uθ(x,c)       # depth integration
s'      = Tθ(s,x,c)     # temporal continuation, nếu cần
```

Readout y = Hθ(x') được đánh giá qua native inference; learning cập nhật θ theo objective hợp lệ. Có thể khởi đầu với cell không có persistent temporal state. Selective integration và continuation là thuộc tính của U/T, không phải lời cam kết sẵn có.

**Hợp đồng continuation:** với trạng thái đầy đủ S và phép rút gọn φ, tồn tại reduced transition trên miền đã định khi và chỉ khi φ(T_c(S)) nhất quán trên mọi observation fiber của φ, với mỗi context c hợp lệ. Điều này yêu cầu tính đóng của miền; không suy ra từ việc không tìm thấy collision trong tập mẫu hữu hạn.

| Ưu tiên | Thành phần chức năng / phương tiện |
|---|---|
| P0 — Bắt buộc từ đầu | Formation/access, learnable computation, integration, continuation contract, native readout, causal ordering, learning và cost accounting. |
| P1 — Hạ tầng tối thiểu | Embedding khi cần, normalization, residual, initialization, optimizer, loss và recurrence tối giản nếu bài toán đòi hỏi. Giữ ổn định khi thử primitive. |
| P2 — Hoãn lựa chọn | Reflection, attention, MLP riêng, gate phức tạp, multi-head, memory bổ sung, inter-layer memory, feedback, MoE, adaptive depth và tool use. |

P2 có thể trở thành thiết yếu nếu evidence chứng minh cần thiết. Chỉ thêm hoặc thay thế khi có failure được định vị, cơ chế dự đoán, đối chứng thay thế đơn giản và ngân sách phù hợp. Không bắt buộc một cell phải có cả A, F, U, T riêng biệt.

## 05. Hợp đồng năng lực dài hạn

Năng lực phải được chứng minh riêng trước khi hợp nhất. Các phép thử dưới đây là lớp nhiệm vụ định hướng; dataset, baseline, cỡ mẫu, threshold và ngân sách chính xác sẽ khóa tại precode của từng phase, trước khi xem kết quả.

| Năng lực | Evidence cần có | Không được xem là đủ |
|---|---|---|
| Learning | Học được mapping/quan hệ từ dữ liệu, nhiều khởi tạo; train và held-out readout; so với frozen/random control. | Oracle operands, hand-coded đáp án hoặc train accuracy đơn lẻ. |
| Knowledge transfer | Source→target protocol; held-out concept/role/composition, few-shot hoặc zero-shot được định nghĩa; đối chứng train-from-scratch và exposure-matched. | Nhớ mẫu, trùng template, hoặc tái sử dụng test để tuning. |
| Logic | Nhiệm vụ có formal oracle: quan hệ, binding vai trò, phủ định, hợp thành, entailment; kiểm tra phản ví dụ và nhất quán. | Chỉ đúng ví dụ quen thuộc hoặc câu giải thích nghe hợp lý. |
| Deep reasoning | Độ sâu suy luận thực sự được kiểm soát; held-out chain length và composition; đánh giá kết quả, trace/checker hợp lệ và continuation qua nhiều bước. | Tăng độ dài sinh văn bản, học shortcut, hoặc chỉ đúng ở độ sâu đã train. |
| Language competence | Natural prediction, generation có verifier khi có thể, robustness và transfer ngoài synthetic fixture. | Chỉ giảm perplexity hoặc chỉ thắng một benchmark reasoning. |
| B-scale readiness | Scaling trend qua nhiều kích thước, chất lượng trên compute/data tương đương; đo memory, throughput, latency, stability và khả năng phân tán. | Ngoại suy một mô hình nhỏ hoặc chỉ đếm FLOPs lý thuyết. |

Reasoning verification: dùng checker độc lập với model, kiểm tra đáp án và các bước trung gian có thể quan sát trong bài toán có contract; không yêu cầu công khai private chain-of-thought. Với bài toán không có oracle đầy đủ, phân biệt đánh giá tự động, nhận định ngữ nghĩa của agent và bất định. Tri thức chuyển giao trong tham số phải được tách khỏi truy xuất dữ liệu bên ngoài và fine-tuning có thêm exposure.

## 06. Phương pháp nghiên cứu: từ giả thuyết đến evidence

Mỗi operation tuân thủ chuỗi: QUESTION → PRIOR ART → MATHEMATICAL / COMPUTER-ARCHITECTURE MODEL → DATAFLOW & COST → BOUNDS & COUNTEREXAMPLES → ADVERSARIAL REVIEW → MECHANISM PREDICTION → MINIMAL DISCRIMINATING EXPERIMENT → CONFIRMATORY RUN → CLOSEOUT.

### Trước khi chạy
1. Khóa một câu hỏi phân xử, giả thuyết cạnh tranh và dự đoán khác biệt; nếu đại số hoặc phản ví dụ bác bỏ giả thuyết, dừng trước khi code.
2. Khóa source/runner, data generation, oracle, split, metrics, seeds, controls, acceptance/rejection và hard budget; không điều chỉnh sau khi thấy kết quả. Dùng prior art đúng phạm vi trước khi tuyên bố novelty.
3. Kiểm tra availability, ontology, leakage/hash, split và near-miss/counterexample. TRAIN dùng học; DEV dùng chọn mô hình; TEST khóa tới khi protocol cho phép. Không chọn lại threshold theo TEST.

### Trong khi chạy và nghiệm thu
4. Dùng thí nghiệm CPU tối thiểu nếu đủ; matched controls phải có cùng nhiệm vụ và công bằng về exposure, tuning allowance, active parameters/FLOPs hoặc tài nguyên liên quan. Nếu không thể match tất cả, ghi rõ từng trade-off.
5. Lưu raw inputs/labels hợp lệ, predictions, losses, gradients hoặc state/operand captures cần thiết, run manifest, versions, hashes, budgets, failures và terminal receipt. Thiết kế capture để phân xử cơ chế và continuation ngay từ đầu; không mặc định lưu mọi tensor.
6. Đối chiếu oracle và counterexamples; kiểm tra numerical stability, gradient flow, degeneration, shortcuts. Confirmation phải dùng holdout hoặc run độc lập theo protocol, không phải chỉ re-parse cùng evidence.
7. Reaudit độc lập về implementation/arithmetic khi phù hợp; phân biệt same-author replay với second-agent review và independent data. Agent thực hiện kiểm tra định tính, ghi rõ phương pháp; không biến human review thủ công thành blocker mặc định.

### Quy tắc verdict
PASS_SCOPED: đạt tiêu chí đã khóa và controls hợp lệ. FALSIFIED_SCOPED: giả thuyết dự đoán thất bại trong miền đã thử. UNRESOLVED: evidence không đủ phân xử. HOLD/BLOCKED: thiếu điều kiện execution/custody; không phải kết luận khoa học. Không nâng cấp descriptive result thành PASS; không mở lại FAIL bằng cách đổi cách chấm sau thực nghiệm. Sửa giả thuyết phải có version và lý do riêng.

## 07. Lộ trình phase: chỉ mở rộng khi nền tảng đứng vững

Mỗi phase phải khai báo phần việc, mục tiêu, dependency, unlock conditions, exit criteria và ngân sách ở opening. Bảng dưới là roadmap định hướng, không phải quyền thực thi đồng thời. Mỗi phase đóng bằng reaudit, consolidation và merge evidence đã nghiệm thu trước khi mở phase sau.

| Phase | Mục tiêu và phép thử tối thiểu | Điều kiện mở khóa tiếp theo |
|---|---|---|
| F0 — Foundations | Đóng khung axioms, target functions, observation/continuation contracts, giới hạn lý thuyết; đối chứng prior art. | Giả thuyết còn đứng vững sau phản ví dụ; có minimal discriminating experiment. |
| F1 — Primitive | Một primitive ứng viên so với operator đơn giản; toán hạng được kiểm soát; miền có lợi và có hại. | Năng lực chức năng có evidence, không chỉ geometric gain; cost được hạch toán. |
| F2 — Learnable cell | Học toán hạng và phép tính từ input hợp lệ; matched capacity/exposure; kiểm tra gradient và held-out. | Learned competence tái lập; không dựa oracle hoặc shortcut. |
| F3 — Composition | Hai rồi nhiều cells; protected payload, multi-step continuation, role/logic và held-out depth. | Local gain chuyển thành competence qua chuỗi; không suy giảm không kiểm soát. |
| F4 — Temporal & transfer | Chỉ thêm state nếu cần; historical access/reset, knowledge transfer, unseen roles/relations, distractors. | Temporal/transfer competence có đối chứng; state cost và failure boundaries rõ. |
| F5 — Model integration | Tích hợp input/output, native language objective, logic/reasoning có verifier; matched model controls. | Chất lượng đa nhiệm, learning ổn định, không đánh đổi một family để che failure khác. |
| F6 — Scaling | Tăng quy mô có kiểm soát qua các nấc từ nhỏ đến M-scale rồi B-scale; đo learning/compute curves và runtime. | Evidence hỗ trợ nấc tiếp theo; không mặc định thành công B-scale. |
| F7 — Extensions | Chỉ mở từng cơ chế phụ khi failure contract yêu cầu và có dự đoán lợi ích. | Lợi ích chức năng và chi phí được nghiệm thu; regression và custody đóng. |

Không yêu cầu đạt một mục tiêu B-scale bằng mọi giá. Nếu primitive không có lợi thế hoặc composition thất bại, quay lại đúng giả thuyết cần sửa, thay thế hoặc đóng nhánh; không tự động tăng capacity. Các phase có thể dừng sớm với tri thức âm có giá trị. Không dùng roadmap làm lý do chạy phép thử không có khả năng phân xử.

## 08. Ràng buộc chi phí và con đường B-scale

Mục tiêu hàng tỷ tham số đặt ra ngay từ ngày đầu, nhưng không khóa trước số lượng tham số hoặc cỡ model cho mỗi phase. CPU-first ở bước nghiên cứu nhỏ không đồng nghĩa CPU-only ở quy mô sản phẩm. Khi cần GPU/distributed training, phải có feasibility, tài nguyên và ngân sách được duyệt.

**Cost ledger:** tổng chi phí gồm formation, computation, integration, preservation/state update, retrieval, readout và renewal; không tính riêng core rồi bỏ qua phần phụ trợ. Ghi rõ tổng/active parameters, forward/backward/optimizer FLOPs, token exposure, steps, activation/optimizer/weight bytes, persistent state, memory traffic, communication, critical path và measured wall time/throughput. Phân biệt MAC với FLOP, analytical bound với measurement, peak allocation với payload bytes.

### Nguyên tắc scaling
- Trước khi tăng width/depth/sequence length, lập dự báo độ phức tạp theo d, L, T, batch và state size; xác định bottleneck compute/bandwidth/communication. Đánh giá parallelism và numerical precision, không chỉ asymptotic FLOPs.
- Khóa nấc scale và baseline trước khi chạy. So sánh ở nhiều điểm budget, không chọn một điểm thuận lợi. Kiểm tra transfer, logic, reasoning depth, natural competence và continuation ở mỗi nấc.
- Tách parameter efficiency, training compute efficiency, inference cost và quality. Không lấy giảm state bytes làm bằng chứng giảm end-to-end latency, hoặc dùng cùng số tham số để tuyên bố cùng ngân sách.
- Thành phần mới chỉ có lý do được giữ nếu lợi ích chức năng hoặc Pareto trade-off được xác lập và regression được giải thích. Khi cần tăng chi phí, trình Owner một trade-off có bằng chứng thay vì ngầm tăng ngân sách.

### Hard budget contract cho mọi operation
Manifest phải khóa thiết bị/runtime, số run và seeds, optimizer steps, tokens, hard wall-time, RAM/VRAM/disk, output size và giới hạn thực thi. Nếu không đủ quyền hoặc không bảo đảm giới hạn, giữ HOLD; không tự tạo workload, bypass lease, đổi thiết bị hoặc tăng ngân sách. Dừng sớm chỉ theo điều kiện đã định. Các con số cụ thể chưa khóa ở charter vì phụ thuộc câu hỏi và runtime.

## 09. Governance, nguồn tham chiếu và hành động kế tiếp

**Owner** duyệt charter, phase opening, budget, thay đổi mục tiêu và mở khóa TEST/scale khi protocol yêu cầu. **Research agent** xây giả thuyết, đối chứng, thực thi và báo cáo. **Reviewer agent** kiểm tra evidence và phản biện theo scope; không tuyên bố độc lập nếu cùng implementation hoặc cùng tác nhân. Không tạo thêm gate ngoài các điều kiện cần thiết cho claim đang xét.

### Quy tắc quản trị
- Tách branch/repository của hệ mới khỏi E2/E3, DRG, RLR/SILM. Không sửa frozen evidence, không copy cơ chế và gọi là novelty. Baseline E2 chỉ được dùng theo contract hợp lệ.
- Mỗi phase có canonical source, manifest, receipt, ledger claim–evidence và closeout. Giữ negative results, exception, seeds, failure cases và raw evidence; không overwrite bản đã khóa. Mọi thay đổi charter cần version, lý do, ảnh hưởng và Owner approval.
- Khi thiếu evidence, hỏi liệu source hoặc algebra đủ phân xử trước khi chạy thêm. Chỉ tạo một operation tiếp theo có mục tiêu rõ ràng; nếu không có câu hỏi phân xử thì đóng hoặc HOLD. Không biến quản trị thành vòng xác nhận vô ích.
- Công bố kết quả với phạm vi: theorem, empirical scope, data/compute limits, provenance và unknowns. Không dùng magic number để chứng nhận chân lý. Không mở phase tiếp khi closeout còn thiếu, trừ quyết định Owner sửa scope có truy vết.

### Nguồn tri thức kế thừa
1. `REFLECTION_E2_UNIFIED_SIX_LAYER_COMPUTATIONAL_MODEL_V1_2_20261202.md` — SHA-256 `d3d65da6c06c9d7f0e8a5254446bd78be28553ad0f5e4db403e6dc048827128d`.
2. `REFLECTION_E2_SIX_LAYER_FUNCTIONAL_KNOWLEDGE_CONSOLIDATION_AND_EVIDENCE_BOUNDARY_20261202.json` — SHA-256 `4ec63c3404cadd019bd5406d972ad2ec01029d6786f9d065aebc691bfece8899`.
3. `DRG_TO_LAYER_SCIENCE_SCIENTIFIC_KNOWLEDGE_TRANSFER_V1` — advisory handoff do Owner cung cấp; không tái nghiệm thu raw DRG trong charter.

### Thực hiện tiếp theo — duy nhất (sau khi charter được duyệt)
`NEW_NEURAL_ARCHITECTURE_FOUNDATIONAL_AXIOMS_PRECODE`

Mở F0, định nghĩa domain, functional contracts và giả thuyết primitive cạnh tranh; nghiên cứu prior art, lập mô hình đại số/dataflow/cost, tìm phản ví dụ và thiết kế phép thử nhỏ nhất có khả năng bác bỏ. Exit F0: đặc tả precode đủ chặt, có đối chứng, dự đoán, hard budget và điều kiện đóng. Chưa chọn chính thức primitive, chưa training, chưa chạy thí nghiệm, chưa mở F1 hoặc E3.

**Charter verdict:** PROPOSED_FOUNDATION_FIRST_RESEARCH_CHARTER_V01 — OWNER_APPROVAL_PENDING.
