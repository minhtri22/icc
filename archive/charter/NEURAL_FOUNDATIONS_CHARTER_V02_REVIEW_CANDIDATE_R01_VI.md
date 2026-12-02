# HIẾN CHƯƠNG NGHIÊN CỨU KIẾN TRÚC NEURAL MỚI

**Research Charter v0.2 — REVIEW CANDIDATE | 02.12.2026**  
**Trạng thái:** Author remediation candidate; Independent Review OPEN; Owner approval HOLD  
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

Nguồn bài học là Reflection E2 Layer Science R1–R8 đã đóng scoped, Unified Six-layer Computational Model v1.2, DRG K01–K10 (advisory) và MPR R0–R4 (MPR-B 4D). Các kết quả chỉ có thẩm quyền trong phạm vi evidence tương ứng; không chuyển thành bằng chứng rằng ICC đã hoạt động.

| Bài học đã rút ra | Quy tắc thiết kế hệ mới |
|---|---|
| L1 có giá trị nền tảng cao dù native projection nhỏ. | Không đánh giá computation chỉ bằng readout tức thời. |
| Signal và bias có thể tăng cùng lúc; 95/330 component-condition comparisons có signal value và worst-margin value trái dấu. | Đo cả signal, competing preference, margin và correctness khi contract phù hợp. |
| L6 MLP có signal–bias trade-off trên TMP; không phải universal bias corrector. | Không suy cơ chế nội tại từ total intervention effect; không hardcode bias suppression. |
| State Gate có trade-off theo context; Bypass Only không tốt trên mọi condition. | Không chọn route hoặc allocation chỉ từ một family. |
| DRG: norm preservation, conditioning và payload retention không đủ chứng minh information preservation/isolation. | Tách geometric properties khỏi functional properties; bắt buộc đối chứng âm. |
| DRG: local gain không bảo đảm continuation; dùng chung kernel không tạo bằng chứng độc lập. | Kiểm chứng composition và chi phí toàn chuỗi; phân biệt mức tương đương. |

| MPR K77–K81, NEG48–NEG50: current-query equivalence có thể thô hơn future-computation equivalence. | Contract-first: xác định query, transition và policy trước state. |
| MPR K40, K43, K76: cận thông tin cho delayed exact queries và lịch sử. | Xác lập cận khi có thể trước khi giới hạn state; ghi precision và side information. |
| MPR K48–K65, E03–E05: consistency và recovery có điều kiện. | Tách structural validity, semantic/numerical correctness, recovery và verification. |
| MPR K25, K45–K47, K85, NEG12, NEG24, NEG54: packed skew, cache và conventional equivalence. | Không nhầm utility với novelty; đối chứng cùng thông tin, cache, precision và workload. |

MPR: 85 scientific entries, 54 negative entries, errata E01–E11. Errata có ưu tiên diễn giải đối với mục được hiệu chỉnh. Register là export tái dựng, Proof Traceability ghi giới hạn transcript R2–R4; hash không chứng nhận mọi chứng minh. Hồ sơ R5 tại MPR/docs là proposal FC-1–FC-7; Owner báo cáo CONVENTIONAL_EQUIVALENCE nhưng chưa xác minh raw R5 execution. Không nâng báo cáo thành kết quả đã nghiệm thu; không mở MPR R6 hoặc nhập operator MPR vào ICC.

Giữ nguyên các unknowns: first semantic formation, semantic preservation, selective isolation, exact mediation, continuation sufficiency và generalization. DRG Track A chưa xác minh đủ evidence; IR-R10 là FALSIFIED_SCOPED. RLR/SILM vẫn HOLD. Không tái sử dụng operator bị bác bỏ chỉ vì đổi tên.

**Phân loại tri thức:** theorem/identity (chứng minh toán học dưới giả thiết), source-derived property (thuộc implementation đã xác định), descriptive observation (mô tả), scoped causal effect (can thiệp có đối chứng), empirical qualification (theo protocol), hypothesis (chưa chứng minh). Mỗi claim phải ghi loại, domain, evidence và giới hạn; không nâng cấp loại bằng suy diễn.

## 03. Ba trục nền tảng và chín tiên đề

**Contract-first:** bắt đầu bằng computation cần thực hiện và kiểm chứng, không bắt đầu bằng neuron, memory hay latent width. Các trục là thuộc tính, không phải module.

| Trục | Hợp đồng tối thiểu | Điều kiện bác bỏ claim tương ứng |
|---|---|---|
| I — Information | Toán hạng khả dụng và đủ theo domain, query, precision; formation, preservation, accessibility, isolation. | Cùng observation/context hợp lệ nhưng cần kết quả khác nhau ngoài dung sai. |
| C_comp — Computation | Phép tính đúng mục tiêu; hệ học hình thành năng lực từ input hợp lệ. | Sai target hoặc không học được theo protocol; không vượt baseline chỉ bác bỏ claim lợi thế tương ứng. |
| C_cont — Continuation | Khi cần tiếp tục, state đủ cho queries/transitions tương lai. | Future-query collision, transition failure, mất protected payload hoặc sai causal/reset semantics. |

### A01–A09
- **A01 — Causal Information:** input, state quá khứ, side information và computation hợp lệ là nguồn duy nhất trong native inference. Không dùng gold, future token, counterpart oracle hoặc TEST labels. Oracle operands chỉ dùng trong assay được phân loại rõ.
- **A02 — Query-defined Information Sufficiency:** sufficiency tương đối với domain, queries, context, side information, precision và error contract. Cùng observation/context mà đòi output phân biệt được thì không deterministic exact decoder chỉ dùng observation đó có thể đúng trên cả hai. Không coi tập mẫu không collision là chứng minh phổ quát.
- **A03 — System-level Learnability:** Hệ computation phải có khả năng hình thành năng lực thông qua learning từ objective và input hợp lệ theo claim. Formation, access, elementary computation và các vai trò chức năng khác có thể cố định hoặc được tham số hóa; không bắt buộc từng thành phần phải học riêng. Tách expressiveness, optimization, sample/compute efficiency và generalization. Elementary operators cố định được phép; không bắt mọi operator tự có tham số. Oracle competence không chứng minh learned competence.
- **A04 — Selectivity and Isolation:** khóa protected quantities, target transformation, domain và error tolerance khi claim yêu cầu; đo retention và cross-interference qua các bước cần thiết. Norm, stability, constraint satisfaction không bảo đảm semantic preservation. Không mặc định projector hoặc module isolation.
- **A05 — Future-computation Sufficiency and Composition:** tách readout khỏi continuation. Khóa legal contexts, transitions, policies, horizon và targets; kiểm tra domain invariance, thông tin policy sử dụng, error accumulation và causal/reset semantics. Local correctness không đủ; không yêu cầu arbitrary history nếu contract chỉ cần aggregate.
- **A06 — Cost and Falsifiability:** khóa claim, giả thiết, điều kiện bác bỏ, conventional comparator phù hợp và ledger theo claim. Tách functional competence, comparative advantage, novelty. Ngưỡng thực nghiệm không chứng nhận chân lý; conventional equivalence có thể giữ làm foundation/reference.
- **A07 — Information Budget and Minimal Augmentation:** trước quyết định compression/state limit, xác định thông tin phải phân biệt, side information, precision và lower bounds nếu khả định. Nếu chưa có cận đáng tin cậy, ghi unresolved và lý do, upper bound/construction hoặc phản ví dụ khả dụng. Không bắt tối ưu toàn cục trước mọi assay. Augmentation theo nhu cầu computation, learning, robustness hoặc tài nguyên có cơ sở.
- **A08 — Independent Functional Verification:** tách structural validity, semantic/functional correctness, numerical correctness, transition correctness. Verifier độc lập với chính constraint/đường tạo hoặc sửa kết quả ở mức cần thiết cho claim. Kiểm tra đáp án và proof/trace quan sát được khi phù hợp; không coi diễn giải trôi chảy là reasoning. Ghi giới hạn oracle.
- **A09 — Minimum Sufficient Mechanism (MSM):** ưu tiên cơ chế đơn giản đủ năng lực trong contract, learning, composition, continuation, numerical stability, robustness và resource envelope đã định. Minimality tương đối với tập candidate có cơ sở, không phải định lý tối ưu toàn cục hay ít module nhất. Conventional primitives (linear operators, MLP...) được dùng làm foundation, candidate hoặc comparator. Phân biệt minimal mechanism, parameters, computation và persistent state; khi xung đột, dùng functional competence và Pareto trade-off toàn hệ. Độ phức tạp thêm chỉ được giữ khi có lý do chức năng, optimization, robustness hoặc physical-cost benefit, dự đoán có thể bác bỏ và evidence tương ứng; không cần đợi failure cục bộ nếu giả thuyết lợi ích có cơ sở. Không loại cơ chế chỉ vì phức tạp hơn. MSM áp dụng cả governance: vừa đủ phân xử claim, bảo toàn evidence và kiểm soát tài nguyên.

| MSM | Quy tắc thực thi |
|---|---|
| MSM-01 Minimality | Bắt đầu bằng candidate/comparator đơn giản phù hợp contract và ngân sách; không bắt đúng một neuron hoặc một operator. |
| MSM-02 Necessity | Nhu cầu hoặc giả thuyết lợi ích chức năng, học, robustness, composition hay chi phí phải được định vị và kiểm chứng bằng đối chứng thích hợp. |
| MSM-03 Sufficiency | Tách oracle, learned và continuation competence; tiêu chí theo claim/giai đoạn. |
| MSM-04 Scalability | Hạch toán quality, learning dynamics, parameters, FLOPs, persistent state, traffic, latency, communication và composition theo workload. |

Chín tiên đề là ràng buộc khoa học, không phải chín module hoặc chín scientific gates.

## 04. Hợp đồng toán học và hiện thực tối thiểu

### 4.1. Computation contract
Khóa hoặc ghi rõ phần chưa xác định: miền source S∈Ω; target/query family Q; legal context c và side information; allowed transition T_c, reset, terminal, action availability; policy class và thông tin policy được phép dùng; horizon H; output/error/precision contract; learning/exposure và resource envelope. Contract quyết định số lượng, kiểu, vai trò và cấu trúc operands: unary, binary, variable arity, reduction, set/sequence... Không mặc định (a,b,q). Thay đổi contract phải có version và không tuning theo TEST.

### 4.2. Exact sufficiency và future-computation equivalence
Với z=φ(S) và cùng side information/context hợp lệ:
- Readout: φ(S₁)=φ(S₂) ⇒ q_c(S₁)=q_c(S₂) cho mọi q,c thuộc contract. Fiber invariance là cần và đủ cho sự tồn tại deterministic exact readout trên ảnh φ, không chứng minh readout dễ học hoặc rẻ.
- Transition closure: cùng fiber phải có cùng action availability và φ(T_c(S₁))=φ(T_c(S₂)) cho mọi c hợp lệ chung. Khi đó và chỉ khi đó reduced transition xác định trên quotient cho họ T. Multi-step closure theo quy nạp nếu miền bất biến, transition đúng họ, policy dùng observation/side information hợp lệ hoặc action nhất quán trên fiber. Không suy reversibility. Hidden-state-dependent policy cần đưa vào contract/state.
- Future-computation equivalence: cùng legal histories/action availability và cùng target outputs dưới mọi chuỗi context/action hợp lệ đến H, gồm bước 0; với policy thích nghi, đối chiếu dưới policy hợp lệ và cùng exogenous information. Exact future sufficiency yêu cầu observation partition tinh ít nhất bằng equivalence này. Horizon hữu hạn có thể dùng quotient phụ thuộc số bước còn lại; không mặc định time-homogeneous closure. Future-output equivalence không tự chứng minh transition closure của φ tùy ý chứa thêm thông tin ngoài hành vi tương lai.
- Finite evidence: không collision, probe fit, rank, CKA hay geometry chỉ có thẩm quyền trên mẫu/assay; không chứng nhận universal sufficiency hoặc first semantic formation.

### 4.3. Information lower bounds và approximate continuation
Nếu exact contract cần phân biệt N lớp hành vi và fixed-width deterministic encoding là nguồn thông tin duy nhất (hoặc side information chung đã cố định), b ≥ ceil(log₂ N) bit. Với n quan hệ độc lập mỗi quan hệ K giá trị, arbitrary exact retrieval cần b ≥ ceil(n log₂ K). Khi side information thay đổi, xét lớp cần phân biệt điều kiện theo nó; tính chi phí giữ/truy cập nếu thuộc hệ. Không áp dụng cận này cho aggregate hoặc approximate contract không cần phân biệt toàn bộ lịch sử. Intrinsic dimension, scalar slots, bits, padding và reconstruction costs là các đại lượng riêng.

Approximate contract khóa metric, tolerance, worst-case/probabilistic scope, precision và horizon. Nếu reduced transition có local error bound ε và Lipschitz L trên miền chứa cả trajectory chuẩn và xấp xỉ, cùng context schedule, e_(t+1) ≤ L e_t + ε; do đó e_H ≤ L^H e_0 + ε Σ_(k=0)^(H−1) L^k (L=1: e_0+Hε). Không mặc định bound tồn tại hoặc áp dụng cho policy đổi action do error. Decision margin phải lớn hơn error bound hợp lệ để bảo đảm dấu nghiêm ngặt; xử lý tie và rounding theo contract. Contraction ổn định không bảo đảm retention trong finite precision. Nếu chưa có bound chặt, stress-test theo horizon và báo empirical scope; không gọi là exact closure.

### 4.4. Cell minh họa, không phải universal interface
Có thể mô tả y=F_θ(x) cho stateless task, hoặc (y,z')=F_θ(x,z,c) khi cần state. Formation/access, computation, integration, continuation (A/F/U/T) chỉ là vai trò phân tích; có thể trùng, hợp nhất, cố định hoặc không cần. Không khóa residual, memory, gate, head riêng, số operands hoặc layer count. Native readout theo contract; learning ở cấp hệ tham số hóa.

| Ưu tiên | Thuộc tính/vai trò thực tế, không phải blacklist operator |
|---|---|
| P0 — Nền tảng | Causal information, computation đúng mục tiêu, system-level learnability, continuation khi cần, functional verification, cost accounting. |
| P1 — Hiện thực tối thiểu | Bất kỳ mechanism phù hợp P0: conventional linear/nonlinear/MLP, embedding, residual, normalization, readout, optimizer, state khi cần. Giữ controls ổn định nếu thích hợp. |
| P2 — Phần bổ sung | Mọi mechanism ngoài core đủ dùng (MLP bổ sung, reflection, attention, extra memory, gate, feedback, MoE, adaptive depth, tool use...). Có thể là P1 trong contract khác. |

Không đồng nhất functional decomposition với architecture decomposition. Mọi thay đổi incremental theo A09; không suy độ phức tạp chức năng bằng độ phức tạp operator.

## 05. Hợp đồng năng lực dài hạn

Phân xử từng năng lực bằng claim riêng và assay tương tác khi cần. Không bắt mọi primitive riêng lẻ chứng minh transfer/reasoning; khảo sát learning, transfer và composition sớm nếu cần phân xử giả thuyết, phân biệt oracle-assisted và native competence. Các phép thử dưới đây là lớp nhiệm vụ định hướng; dataset, baseline, cỡ mẫu, threshold và ngân sách chính xác sẽ khóa tại precode của từng phase, trước khi xem kết quả.

| Năng lực | Evidence cần có | Không được xem là đủ |
|---|---|---|
| Learning | Học được mapping/quan hệ từ dữ liệu, nhiều khởi tạo; train và held-out readout; so với frozen/random control. | Oracle operands, hand-coded đáp án hoặc train accuracy đơn lẻ. |
| Knowledge transfer | Source→target protocol; held-out concept/role/composition, few-shot hoặc zero-shot được định nghĩa; đối chứng train-from-scratch và exposure-matched. | Nhớ mẫu, trùng template, hoặc tái sử dụng test để tuning. |
| Logic | Nhiệm vụ có formal oracle: quan hệ, binding vai trò, phủ định, hợp thành, entailment; kiểm tra phản ví dụ và nhất quán. | Chỉ đúng ví dụ quen thuộc hoặc câu giải thích nghe hợp lý. |
| Deep reasoning | Độ sâu suy luận thực sự được kiểm soát; held-out chain length và composition; đánh giá kết quả, trace/checker hợp lệ và continuation qua nhiều bước. | Tăng độ dài sinh văn bản, học shortcut, hoặc chỉ đúng ở độ sâu đã train. |
| Language competence | Natural prediction, generation có verifier khi có thể, robustness và transfer ngoài synthetic fixture. | Chỉ giảm perplexity hoặc chỉ thắng một benchmark reasoning. |
| B-scale readiness | Scaling trend qua nhiều kích thước, chất lượng trên compute/data tương đương; đo memory, throughput, latency, stability và khả năng phân tán. | Ngoại suy một mô hình nhỏ hoặc chỉ đếm FLOPs lý thuyết. |

Reasoning verification: dùng checker độc lập với model, kiểm tra đáp án và các bước trung gian có thể quan sát trong bài toán có contract; không yêu cầu công khai private chain-of-thought. Với bài toán không có oracle đầy đủ, phân biệt đánh giá tự động, nhận định ngữ nghĩa của agent và bất định. Tri thức chuyển giao trong tham số phải được tách khỏi truy xuất dữ liệu bên ngoài và fine-tuning có thêm exposure.

### Equivalence, competence, advantage và novelty
Tách algebraic (cùng hàm dưới giả thiết), implementation (cùng thuật toán/kernel/schedule ở mức xét), observational (cùng nội dung thông tin theo contract), transition (cùng update behavior qua mapping/context), functional (cùng competence theo protocol/dung sai), physical-cost equivalence (tài nguyên đo trên runtime/workload tương ứng). Không suy loại sau từ loại trước; cùng kernel/replay không tạo independent evidence. Functional competence là đạt mục tiêu; comparative advantage cần matched comparator; novelty cần prior art và khác biệt cơ chế thực chất. CONVENTIONAL_EQUIVALENCE có thể giữ làm foundation/reference, không tự chứng minh lợi thế hoặc novelty. Failure local advantage chỉ bác bỏ claim đó; system-level learning/composition advantage cần giả thuyết và assay riêng.

## 06. Phương pháp nghiên cứu: từ giả thuyết đến evidence

Với giả thuyết thực nghiệm, chuỗi sau là dependency khoa học, không bắt buộc tạo mười thủ tục/gate; với proof/document review chỉ dùng phần liên quan, ghi NOT_APPLICABLE có lý do: QUESTION → PRIOR ART → MATHEMATICAL / COMPUTER-ARCHITECTURE MODEL → DATAFLOW & COST → BOUNDS & COUNTEREXAMPLES → ADVERSARIAL REVIEW → MECHANISM PREDICTION → MINIMAL DISCRIMINATING EXPERIMENT → CONFIRMATORY RUN → CLOSEOUT.

### Minimum Sufficient Governance
| Loại công việc | Evidence tối thiểu |
|---|---|
| Phân tích toán học | Giả thiết, proof/counterexample, phạm vi, claim, disposition. |
| Kiểm toán tài liệu | Source identity/version/hash nếu có, provenance, findings, traceability, disposition. |
| Thí nghiệm cơ chế | Contract, controls, hard limits, raw evidence, receipt, reaudit tương ứng. |
| Training/scaling | Protocol, data custody/splits, resource envelope, measured costs, confirmation và review theo claim. |

Không tạo optimizer-step budget cho document review. N/A không miễn quyền truy cập hoặc giới hạn an toàn của workload thực tế. Tái sử dụng evidence đủ; phân biệt independent implementation, independent reviewer và independent data.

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
PASS_SCOPED: đạt tiêu chí đã khóa và controls hợp lệ. FALSIFIED_SCOPED: giả thuyết dự đoán thất bại trong miền đã thử. UNRESOLVED: evidence không đủ phân xử. HOLD/BLOCKED: thiếu điều kiện execution/custody; không phải kết luận khoa học. CONVENTIONAL_EQUIVALENCE: equivalence đúng loại và scope đã kiểm tra, không tự động FAIL toàn hệ. Không nâng cấp descriptive result thành PASS; không mở lại FAIL bằng cách đổi cách chấm sau thực nghiệm. Sửa giả thuyết phải có version và lý do riêng.

## 07. Roadmap: quản trị tuần tự, dependency khoa học có điều kiện

Mỗi phase khai báo phần việc, mục tiêu, dependency, unlock conditions, exit criteria, ngân sách áp dụng. Roadmap không cấp quyền thực thi đồng thời. Phase đang mở được phép có assay nhỏ về learning, transfer, composition hoặc temporal behavior nếu trực tiếp phân xử claim và thuộc scope/budget đã duyệt; không coi đó là mở phase sau. Thay đổi scope cần Owner duyệt version/impact. Reaudit, consolidation và merge evidence đã nghiệm thu trước khi mở phase sau.

| Phase | Mục tiêu và phép thử tối thiểu | Điều kiện mở khóa |
|---|---|---|
| F0 — Foundations | Contract-first, future queries, observation/transition equivalence, information bounds hoặc lý do unresolved, prior art, cost/scaling model, phản ví dụ; candidate conventional hoặc mới. | Giả thuyết chưa bị bác bỏ, có assay phân biệt được dự đoán, precode và budget phù hợp. |
| F1 — Primitive | Kiểm tra competence và equivalence/advantage đúng claim; oracle operands, tiny learned graph hoặc composition nếu cần phân xử. | Core candidate/reference đủ cơ sở cho câu hỏi học tiếp theo; không bắt buộc local superiority nếu hypothesis system-level khác còn sống. |
| F2 — Learnable cell | Học từ input hợp lệ, gradient, held-out, matched exposure/budget; khảo sát transfer đơn giản sớm khi phù hợp. | Learned competence tái lập scoped, không oracle/shortcut; giới hạn rõ. |
| F3 — Composition | Nhiều units nếu cần, protected payload, continuation, role/logic, held-out depth và compositional transfer. | Competence qua chuỗi trong contract, không dùng local gain thay downstream tests. |
| F4 — Temporal & transfer | State chỉ khi cần; historical access/reset, delayed context, source→target transfer, unseen roles/relations. Nếu temporal requirement cần sớm, kiểm tra scoped từ phase trước. | Temporal/transfer competence có đối chứng, state cost/failure boundaries rõ. |
| F5 — Model integration | Native language objective, generation, logic/reasoning có verifier, matched controls. | Chất lượng đa nhiệm, learning ổn định, regression được phân xử. |
| F6 — Scaling | Nhỏ→M-scale→B-scale; quality/compute curves, runtime/traffic, stability, distributed feasibility. | Evidence hỗ trợ nấc tiếp, không ngoại suy thành công B-scale. |
| F7 — Extensions | Mechanism bổ sung theo A09, lợi ích chức năng/học/robustness/chi phí có cơ sở. | Evidence/Pareto trade-off nghiệm thu, regression/custody đóng. |

F1 oracle utility không bảo đảm F2 learnability; conventional equivalence không tự loại hypothesis system-level có thể phân xử. Không đạt B-scale bằng mọi giá. Sửa đúng giả thuyết, thay candidate, đóng hoặc HOLD, không tự tăng capacity. Phase có thể đóng với tri thức âm mà không mở phase sau. Không lặp assay nếu dependency đã được proof/evidence giải quyết.

## 08. Ràng buộc chi phí và con đường B-scale

Mục tiêu hàng tỷ tham số đặt ra ngay từ ngày đầu, nhưng không khóa trước số lượng tham số hoặc cỡ model cho mỗi phase. CPU-first ở bước nghiên cứu nhỏ không đồng nghĩa CPU-only ở quy mô sản phẩm. Khi cần GPU/distributed training, phải có feasibility, tài nguyên và ngân sách được duyệt.

**Cost ledger:** tổng chi phí gồm formation, computation, integration, preservation/state update, retrieval, readout và renewal; không tính riêng core rồi bỏ qua phần phụ trợ. Ghi rõ tổng/active parameters, forward/backward/optimizer FLOPs, token exposure, steps, activation/optimizer/weight bytes, persistent state, memory traffic, communication, critical path và measured wall time/throughput. Phân biệt MAC với FLOP, analytical bound với measurement, peak allocation với payload bytes.

### Nguyên tắc scaling
- Trước khi tăng width/depth/sequence length, lập dự báo độ phức tạp theo d, L, T, batch và state size; xác định bottleneck compute/bandwidth/communication. Đánh giá parallelism và numerical precision, không chỉ asymptotic FLOPs.
- Khóa nấc scale và baseline trước khi chạy. So sánh ở nhiều điểm budget, không chọn một điểm thuận lợi. Kiểm tra transfer, logic, reasoning depth, natural competence và continuation ở mỗi nấc.
- Tách parameter efficiency, training compute efficiency, inference cost và quality. Không lấy giảm state bytes làm bằng chứng giảm end-to-end latency, hoặc dùng cùng số tham số để tuyên bố cùng ngân sách.
- Thành phần mới chỉ có lý do được giữ nếu lợi ích chức năng hoặc Pareto trade-off được xác lập và regression được giải thích. Khi cần tăng chi phí, trình Owner một trade-off có bằng chứng thay vì ngầm tăng ngân sách.

### Hard budget contract theo loại operation
Với workload thực thi/training, manifest phải khóa thiết bị/runtime, số run và seeds, optimizer steps, tokens, hard wall-time, RAM/VRAM/disk, output size và giới hạn thực thi. Nếu không đủ quyền hoặc không bảo đảm giới hạn, giữ HOLD; không tự tạo workload, bypass lease, đổi thiết bị hoặc tăng ngân sách. Dừng sớm chỉ theo điều kiện đã định. Các con số cụ thể chưa khóa ở charter vì phụ thuộc câu hỏi và runtime. Proof/read-only document audit không chạy model: số runs, optimizer steps, tokens có thể NOT_APPLICABLE có lý do; nếu chạy script thì áp giới hạn runtime/resource phù hợp. Không lập training manifest cho việc đọc tài liệu.

## 09. Governance, nguồn tham chiếu và hành động kế tiếp

**Owner** duyệt charter, phase opening, budget, thay đổi mục tiêu và mở khóa TEST/scale khi protocol yêu cầu. **Research agent** xây giả thuyết, đối chứng, thực thi và báo cáo. **Reviewer agent** kiểm tra evidence và phản biện theo scope; không tuyên bố độc lập nếu cùng implementation hoặc cùng tác nhân. Không tạo thêm gate ngoài các điều kiện cần thiết cho claim đang xét.

### Quy tắc quản trị
- Tách branch/repository của hệ mới khỏi E2/E3, DRG, MPR, RLR/SILM. Không sửa frozen evidence, không copy cơ chế và gọi là novelty. Baseline E2 chỉ được dùng theo contract hợp lệ.
- Mỗi phase có canonical source, manifest, receipt, ledger claim–evidence và closeout. Giữ negative results, exception, seeds, failure cases và raw evidence; không overwrite bản đã khóa. Mọi thay đổi charter cần version, lý do, ảnh hưởng và Owner approval.
- Khi thiếu evidence, hỏi liệu source hoặc algebra đủ phân xử trước khi chạy thêm. Chỉ tạo một operation tiếp theo có mục tiêu rõ ràng; nếu không có câu hỏi phân xử thì đóng hoặc HOLD. Không biến quản trị thành vòng xác nhận vô ích.
- Công bố kết quả với phạm vi: theorem, empirical scope, data/compute limits, provenance và unknowns. Không dùng magic number để chứng nhận chân lý. Owner có thể điều chỉnh scope, dependency, ngân sách hoặc exit criteria của phase hiện hữu bằng quyết định có truy vết. Phase tiếp theo chỉ được mở sau khi phase hiện hữu đã hoàn tất closeout theo scope được duyệt, bao gồm reaudit, consolidation và merge evidence tương ứng.

### Nguồn tri thức kế thừa
1. `REFLECTION_E2_UNIFIED_SIX_LAYER_COMPUTATIONAL_MODEL_V1_2_20261202.md` — SHA-256 `d3d65da6c06c9d7f0e8a5254446bd78be28553ad0f5e4db403e6dc048827128d`.
2. `REFLECTION_E2_SIX_LAYER_FUNCTIONAL_KNOWLEDGE_CONSOLIDATION_AND_EVIDENCE_BOUNDARY_20261202.json` — SHA-256 `4ec63c3404cadd019bd5406d972ad2ec01029d6786f9d065aebc691bfece8899`.
3. `DRG_TO_LAYER_SCIENCE_SCIENTIFIC_KNOWLEDGE_TRANSFER_V1` — advisory handoff do Owner cung cấp; không tái nghiệm thu raw DRG trong charter.

4. MPR/docs: `MPR_KNOWLEDGE_REGISTER_V1_4.md` SHA-256 `6c1ddd09dc85be7cb5cedd376e94a627baefbfc60a45a37ba6c9b0347d53efbe`; `MPR_NEGATIVE_KNOWLEDGE_REGISTER_V1_4.md` `b058f5f602eba679e733bebfa3fc29f732c2df6d6ce8aeee8cea8c193a79f90c`; `MPR_R0_R4_UNIFIED_SCIENTIFIC_MODEL_V1.md` `b9b76eb0d1f9614b238c66172512d5ae44a0022f612f89a4e2652a5d17b9e7da`; `MPR_R0_R4_ERRATA_REGISTER.md` `27e5a92c9b78ee6628159256e9bdc347b91efa700c0140d96c82607724e24606`; `MPR_R0_R4_PROOF_TRACEABILITY.md` `7a782922785fbfcf19a88119be7d5a53fe412bd5fc76d05f0994b9feb8de3cde`; `MPR_R0_R4_SCIENTIFIC_CLOSEOUT.md` `685a5cdf062fe6258fd23730302527649a71e1db1b18e0112eac1497122b9f8c`.
5. `MPR_R5_RESEARCH_CHARTER.md` `423bbf9fb28adae6c44cb65b488537ad1a5f4559839223c657f5ee47eab16957` (proposal only); Owner-reported R5 chưa raw verified.
6. Reviewer B report ngày 02.12.2026 do Owner chuyển trong chat: 14 findings, RV01–RV11; nội dung v0.1 ACCEPTABLE_WITH_REQUIRED_REVISIONS, operation EVIDENCE_INSUFFICIENT. Không phải verdict v0.2. Author packet `ICC_AUTHOR_ADJUDICATION_AND_REVIEW_HANDOFF_20261202.md` lưu CR01–CR08, đề xuất ban đầu A01–A09/MSM và mapping findings.

### Operation hiện tại — chưa cấp quyền F0
`ICC_FOUNDATION_CHARTER_V01_MPR_INTEGRATION_INDEPENDENT_REVIEW`: Reviewer B đọc exact pinned candidate v0.2, Author packet và v0.1; đối chiếu CR01–CR08, A09/MSM, IR01–IR14, RV01–RV11. Owner chỉ quyết định duyệt sau disposition của review. Không tạo gate mới.

### Hành động có điều kiện (chỉ sau khi Charter được Owner duyệt)
`NEW_NEURAL_ARCHITECTURE_FOUNDATIONAL_AXIOMS_PRECODE`

Mở F0, định nghĩa domain, functional contracts và giả thuyết primitive cạnh tranh; nghiên cứu prior art, lập mô hình đại số/dataflow/cost, tìm phản ví dụ và thiết kế phép thử nhỏ nhất có khả năng bác bỏ. Exit F0: đặc tả precode đủ chặt, có đối chứng, dự đoán, hard budget và điều kiện đóng. Chưa chọn chính thức primitive, chưa training, chưa chạy thí nghiệm, chưa mở F1 hoặc E3.

**Charter verdict:** V02_AUTHOR_REMEDIATION_CANDIDATE — INDEPENDENT_REVIEW_OPEN — OWNER_APPROVAL_HOLD — F0_NOT_OPENED.
