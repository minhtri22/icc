# ICC — Tổng hợp khoa học và chuyển giao tri thức liên dự án (C-KTR)

**Phiên bản:** v0.2 — candidate — 03.12.2026  
**Operation:** `ICC_C_KTR_SCIENTIFIC_CLOSEOUT`  
**Vai trò:** Author  
**Nghiệm thu v0.1 theo handover do người dùng cung cấp:** `PASS SCOPED` (Reviewer B). Candidate v0.2 chờ chủ nhiệm phê duyệt publication và closeout.  
**Canonical ICC tham chiếu:** `ee0e7000571dd8f9e2ea13533b140adc7064ad45`  
**Trạng thái quyền hạn:** F0.5 `CLOSED PASS SCOPED`, F0 `OPEN`, F0.6/F0.7/F1 `UNOPENED` và TEST `LOCKED`. Các mô tả truy xuất nguồn ở §0–§8 thuộc lượt tổng hợp v0.1.

## 0. Tóm tắt điều hành

C-KTR tổng hợp cuộc rà soát 5/5 workspace ngày 03.12.2026 thành một tài liệu phục vụ ICC. Nguồn gồm báo cáo đọc trực tiếp Machine-1 do chủ nhiệm chuyển giao (gọi là R0), cùng Charter và toàn bộ register F0.1–F0.5 được truy xuất từ exact GitHub canonical trong lượt tổng hợp này. Không đọc lại raw tensor, log theo từng bước hay toàn bộ các tài liệu ngoài ICC; số liệu của bốn dòng nghiên cứu ngoài ICC được dẫn theo R0, không phải tái nghiệm thu độc lập. Không thay đổi nguồn.

Kết luận trung tâm: một thiết kế computation cần phân xử riêng **tính đủ của thông tin hợp lệ, khả năng truy cập theo lớp phép tính và ngân sách, gắn đúng đối tượng/vai trò, sử dụng native, cạnh tranh toàn cục, và tổng quát hóa/tiếp diễn**. Đây là các nghĩa vụ tùy claim, không phải sáu module bắt buộc hoặc sáu nấc kéo theo nhau. Các kết quả âm của Think, Vec2Bit và SFALT đặc biệt hữu ích: loại bỏ việc dùng một proxy thành công thay cho một nghĩa vụ khác. CGFA và ICC cung cấp các điều kiện toán học để xác định phạm vi của phép suy luận.

Mười hai KT là các mục bổ sung phương pháp và bằng chứng tham chiếu, không phải mười hai định lý mới. Bốn câu hỏi U-KT là các khoảng trống cần phân xử, không phải bốn phase mới. Binding có truy vấn điều kiện là một ứng viên assay có lý do, không phải quyết định mở F0.6 hay chọn architecture. H0 conventional adequacy vẫn nguyên vẹn ở mức oracle cho CC gốc.

## 1. Authority, nguồn và phân tầng bằng chứng

### 1.1. Quy tắc sử dụng

- ICC có ba trục Information–Computation–Continuation; composition là thuộc tính của computation/continuation. Learning, transfer, selectivity và verification xuyên suốt. C-KTR không thêm trục Charter hay gate thực thi.
- Kế thừa A09/MSM: cơ chế tối thiểu đủ trong tập candidate có cơ sở, xét đồng thời contract, học, ổn định, tiếp diễn và tài nguyên; không mặc định ít operator, ít tham số hay ít bit hơn là tốt hơn.
- Tách nguồn tri thức, claim, miền, quyền quan sát, metric, evidence tier và điều kiện transfer. Không suy từ một bộ mẫu finite đến phân bố tổng quát, từ QA đến mechanism, từ oracle đến acquisition, hoặc từ cost count đến lợi thế vật lý.
- T1: direct (mệnh đề logic/toán học dưới cùng giả thiết); T2: conditional (điều kiện và lớp phép tính phải được tái lập); T3: method (chuyển cách đo/đối chứng, không chuyển verdict); T4: hypothesis (đề xuất cần kiểm chứng); T5: không đủ điều kiện chuyển kết luận. Mức T không phải evidence tier.

| Evidence tier | Ý nghĩa trong tài liệu này |
|---|---|
| E-MATH | Định lý hoặc phản ví dụ trong mô hình/giả thiết chỉ định; không hàm ý neural acquisition. |
| E-FROZEN | Kết quả trên roster, checkpoint và protocol frozen được R0 mô tả; không suy population/generalization ngoài phạm vi. |
| E-EMP | Kết quả học/can thiệp đã thực hiện theo R0; chỉ hỗ trợ claim nguồn, không tự thành bằng chứng ICC. |
| E-DESIGN | Đặc tả, toán học cấp Author hoặc precode đã review; không chứng minh thực nghiệm. |
| E-QA | Kiểm thử runner, parity, replay, custody; không chứng minh năng lực chức năng. |
| E-OPEN | Chưa có bằng chứng đủ hoặc nguồn chưa xác minh; chỉ cho phép đề xuất câu hỏi. |

`EVIDENCE_BOUNDARY` là nhãn trạng thái của mục tri thức canonical. Bảng trên liệt kê đầy đủ các evidence tier dùng trong C-KTR.

### 1.2. Định danh workspace và cách truy vết

R0 = báo cáo “C-KTR cho ICC · Rà soát ngày 03/12/2026” do chủ nhiệm cung cấp. Tên tài liệu ngoài ICC ở §2 và §4 là relative path theo gốc sau; mã trong ngoặc là **tiền tố SHA-256 do R0 báo cáo**, không phải hash toàn phần do Author tổng hợp tính lại. Không tự tạo exact pins ngoài ICC.

| Mã | Gốc Machine-1 theo R0 | Task đọc theo R0 |
|---|---|---|
| TH | `D:\WORK\RESEARCH\SSM_Models\Elip\moph\starfish_elip\reflection_starfish_ultra\_evidents\reflection_e2_thinking_cm0` | `tsk_1071092722eba25317c784dd` |
| VB | `D:\WORK\RESEARCH\SSM_Models\multimodal_core` | `tsk_5376cc5d234cdea4d6306d43` |
| IC | `D:\WORK\RESEARCH\ICC` | `tsk_fb81888ac6168ad344c38858` |
| SF | `D:\WORK\RESEARCH\SSM_Models\Hub_opt\CAUSAL_HUB_V5\Mixer` | `tsk_2817e12552a6394a0532bf4e` |
| CG | `D:\WORK\RESEARCH\SSM_Models\Elip\moph\starfish_elip\reflection_starfish_ultra\HS` | `tsk_852cebed16222bd64d757fdc` |

ICC exact readback trong lượt này (Git blob SHA-1 từ GitHub connector, không gọi là SHA-256):

| Tệp tại canonical ref `ee0e7000571dd8f9e2ea13533b140adc7064ad45` | Git blob | Register |
|---|---|---:|
| `docs/NEURAL_FOUNDATIONS_CHARTER_V02_TARGETED_SUCCESSOR_VI.md` | `63928892bc4dd57bac2730d0e726ec8218972b95` | A09/MSM tham chiếu |
| `docs/F0.1.md` | `9abdb0873f41ef19d9f02e1c37925a1e163ee307` | K18 |
| `docs/F0.2.md` | `bece94c4f49d00d34e4fcbd47485ba9cddd9f647` | IF50 |
| `docs/F0.3.md` | `99e12c65b5ea4958d4b30c21a63b375cd6ab2388` | CM47 |
| `docs/F0.4.md` | `9ad652c4004bd0d84ec89bb804469367b077077c` | LF50 |
| `docs/F0.5.md` | `841e2c5dd85aef3d68c830c7b036b6aa25348fc6` | DC50 |
| **Tổng** | | **215** |

Canonical: https://github.com/minhtri22/icc/tree/ee0e7000571dd8f9e2ea13533b140adc7064ad45/docs . F0.5 §8.5–8.6 được dùng trực tiếp để giữ H0/H-R/H-S/H-P/H-E và U1–U6. Không tái review toàn bộ 215 chứng minh, không nâng mức bằng chứng của bất kỳ mục cũ nào.

## 2. Kết quả nguồn và bài học chuyển giao

### 2.1. Reflection-E2-Think (TH): tách thông tin, truy cập và native margin

R0 báo cáo 80 HEAD FP32 frozen phân biệt được từng mẫu, nên ánh xạ xác định không giới hạn có thể đạt 0/80 lỗi trên roster này; quan sát chỉ gồm cặp ứng viên có cận lỗi 40/80. Đó không phải kết quả của một đầu đọc hạn chế hoặc kết quả held-out. Phép đọc native lịch sử không có cặp nào đạt worst margin dương (0/40), và với điều kiện cố định norm tín hiệu, norm readout và bias của phép phân tích, căn chỉnh hoàn hảo vẫn thiếu biên ở 26/40 cặp. Không đồng nhất mẫu số 80 (mẫu) với 40 (cặp), không suy 26 cặp có cùng nguyên nhân ngoài điều kiện phân tích. Exact non-collision không loại near-collision, không chứng nhận độ bền hay khả năng truy cập khi bị giới hạn tài nguyên. E-FROZEN.

R0 cũng báo census lớp augmented rank-1 không chặn chuẩn có thể nội suy nhãn trên roster; minimum-norm/decision-margin design v0.2 và implementation precode v0.1+A01 đã đóng trong phạm vi (8/8 nghĩa vụ, 3/3 findings). Biên nhận đó chưa có runner hoặc synthetic QA mới và frozen execution vẫn khóa. E-DESIGN, không phải kết quả minimum-norm thực nghiệm. Historical exact-information custody vẫn `PENDING_REMOTE_READBACK` theo R0; không tuyên bố đã tái xác minh lịch sử. TH cung cấp KT01–03, KT05, KT12.

### 2.2. Vec2Bit (VB): binding không thể rút gọn về một accuracy

Query-conditioned binding giữ oracle theo các kiểm tra đã đăng ký nhưng 6/6 lượt không đạt minority, all-three và target-slot Top-1. Decoupled key/query matching sau đó đạt `PASS_D0_CE_ONLY_SCOPED` theo bài đo nguồn. Frozen SIM trên 6.264 truy vấn: native slot đúng 646/648 khóa quen (99,69%), 442/1.296 khóa chữ/số mới (34,10%); centroid probe phân biệt 1.220/1.296 khóa mới (94,14%). Native/probe khác lớp đọc nên không coi chênh lệch là hiệu quả can thiệp. `NEW_VALUE_3`: chọn slot 98,15–100% qua sáu checkpoint, oracle đọc giá trị trong nghiên cứu đạt 0%. Oracle này là một endpoint cụ thể; không kết luận mọi value decoder đều không thể thành công. E-EMP/E-FROZEN theo R0.

SIM loại trừ giải thích chỉ bằng priority trên roster đã xét; endpoint/projection/quantization vẫn chưa phân xử. Precode v0.2+A02 nêu 33 contrast và native parity; CL-R02/CL-R06 kỹ thuật đạt tại intake nhưng thẩm quyền nghiệm thu độc lập còn chờ theo R0, CL4 HOLD. Bản Author v0.1 nguyên văn thiếu và custody thay thế có giới hạn. E-DESIGN/E-OPEN. Bài học: tách admission, identity, slot, value, output; ghi đúng vị trí oracle và khả năng cạnh tranh. VB cung cấp KT04, KT08, KT11–12.

### 2.3. ICC (IC): nền toán học đã đóng, chưa có learned advantage

F0.1–F0.5 có 215 mục, CC01–CC05, LG01–LG06, V01–V08; SC01–SC08 đã được nghiệm thu scoped theo hồ sơ trước đó. F0.5 §4.8 xác định nullspace projector N=0 khi rank(P)=d, N=I khi rank(P)=0. §7.4 yêu cầu error bound hợp lệ cho construction, không biến rank-floor thành upper bound. Với sai số score cực đại ≤ η và margin tham chiếu Δ>2η, unique argmax được bảo toàn; equality không đủ. Chưa chứng minh learned competence, physical superiority, novelty hay minimum sufficient mechanism tổng quát. E-MATH/E-DESIGN. ICC là hợp đồng tiếp nhận và đối chứng, không phải bằng chứng thực nghiệm độc lập thứ năm.

### 2.4. CH-Mixer-SFALT (SF): interaction quan sát được không phải incremental utility

F0.2 EMA Hub đóng PASS SCOPED (13 định lý, 3 phản ví dụ). Tách trạng thái toán học khả thi với trạng thái learner đạt tới; ba truy vấn cùng trạng thái cố định khác ba bước native có update. F0.3 V01 cấp Author: dưới giả thiết Mixer cô lập, global LayerNorm vẫn cho cross-branch influence khi kernel đường chéo; off-diagonal Jacobian D/D* hạng tối đa 2, B có cấu hình đạt 64; affine LayerNorm tự do theo tọa độ làm D/D* cùng lớp hàm toàn module trong điều kiện tài liệu. Các kết quả F0.3 là E-DESIGN ở cấp Author, không kế thừa như định lý độc lập đã nghiệm thu hoặc neural rank phổ quát.

R2 independent replay v0.2 đạt, binding assay 0/18 điều kiện đạt. Tại hai checkpoint tương tác mạnh, pairwise win 86,1–97,3% nhưng global Top-1 21,1–39,8%. Zero-read hỗ trợ causal contribution của slow-memory read tới lag 96 trong phạm vi nguồn, không chứng minh sole cause, full binding hay ưu thế ADD/DELTA qua seed. E-QA cho replay; E-EMP cho assay/can thiệp. Bài học: tính incremental mechanism contribution so với comparator có các đường tương tác thông thường; đánh giá joint competence. SF cung cấp KT05–08, KT12.

### 2.5. Reflection-E2-HS-CGFA (CG): geometry, chức năng và tiếp diễn

CGFA-0 v0.2 toán học đã đóng theo R0: khớp hình học finite, conjugacy khi cả hệ readout đổi tọa độ, và thay thế trạng thái dưới native readout cố định là ba claim khác nhau. Cận đầu ra phải đúng intervention domain, Lipschitz hoặc margin; tính đủ cho tương lai xét legal continuation. E-MATH (theo R0). Frozen capture đủ điều kiện cùng template; precode v0.2 đã review, runner readiness kế thừa 15 SVD synthetic vì kernel/input/fixture giữ nguyên byte, successor không chạy thêm và `execution_authorized=false`. E-DESIGN/E-QA. Tệp `docs/CGFA_F1_RUNNER_DISTINCT_ACCEPTANCE_V02.json` không đọc được theo R0; thông tin chat về RA01–RA02 không thay thế publication receipt. Không có CGFA-1 alignment empirical verdict đã xác minh (T5 với kết luận đó). CG cung cấp KT09–10, KT12.

## 3. Khung phân xử chung cho ICC

Đặt S là source hợp lệ, q query tại thời điểm được phép, z=φ(S), h side information hợp lệ, y=q(S), o=(z,q,h). Gọi A lớp đầu đọc, B ngân sách theo hợp đồng, r_native đường native được khóa. Sáu nghĩa vụ dưới đây có thể áp dụng độc lập hoặc kết hợp, theo claim.

| Nghĩa vụ | Câu hỏi và đối chứng phân biệt | Không được suy ra |
|---|---|---|
| Information sufficiency | Các fiber của o có cùng target không? Với roster hữu hạn đồng trọng số, lỗi tốt nhất unrestricted deterministic là N⁻¹ Σ_o(n_o−max_y n_{o,y}). Kiểm exact collisions và quyền thông tin. | Không suy restricted access, robustness, acquisition. |
| Computational accessibility | Tồn tại r∈A_B đạt tiêu chí không? Cận sàn, witness, norm, conditioning và certified margin; nhãn đối chứng cùng roster/class. | Không suy native sử dụng witness hay optimizer tìm được nó. |
| Identity & binding | Query trỏ đúng operand/role/slot theo hợp đồng? Đổi role/key, giữ history hợp lệ, tách value decoding. | Slot đúng không suy value đúng; probe đúng không suy routing native. |
| Native utilization | Can thiệp trên legal domain, parity đường native, sham/control; effect so với comparator và kiểm off-target. | Không suy duy nhất cơ chế từ intervention đơn hoặc tương quan. |
| Competitive competence | Đúng khi xét mọi ứng viên hợp lệ và đạt joint target/protected predicates? | Pair win, mean score hoặc marginal accuracy không chứng nhận full Top-1/joint. |
| Generalization & continuation | Held-out input/role/composition/horizon; bảo toàn hành vi trên induced reachable states và legal actions. | Không suy từ geometry, current readout, finite fit, hay stability cục bộ. |

Nếu A_B nằm trong tập mọi decoder hợp lệ, infimum loss unrestricted ≤ infimum loss restricted. Không đồng nhất infimum restricted với loss của một optimizer đã chạy. Với score target y, m_pair=s_y−s_j và m_global=s_y−max_{k≠y}s_k, m_global≤m_pair khi j thuộc tập đối thủ. Do đó m_pair>0 không đủ cho unique global Top-1. Tính joint score trên cùng mẫu, không nhân marginals khi chưa có independence. Các phép phân rã chỉ dùng khi endpoint và miền quan sát phù hợp contract; không bắt buộc ICC phải có slot, vector geometry hoặc logits nếu bài toán không dùng chúng.

## 4. Knowledge Transfer Register — KT01–KT12

Từng mục dưới đây là disposition cấp Author; các ID ICC chỉ là liên kết, không thay thế nội dung canonical. Ký hiệu C = củng cố tri thức cũ bằng nhân chứng hoặc điều kiện cụ thể; M = bổ sung phương pháp phân xử; G = khoảng trống nghiên cứu. Mỗi mục có nguồn và điều kiện, cùng ranh giới không chuyển.

### KT01 — Tách tính đủ thông tin và khả năng truy cập (C/M)

**Mệnh đề:** tính đủ đối với unrestricted decoder không bảo đảm đủ đối với decoder hạn chế về class, norm, precision hoặc work; cũng không bảo đảm learned/native access. **T2**, E-MATH (ICC), E-FROZEN (TH theo R0).

**Nguồn:** TH `cm3_frozen_head_exact_information_bound_closeout_20261203/CM3_KNOWLEDGE_REGISTER_V2.md` (`de15005954da`); ICC IF01, IF06–08, IF10, IF14, IF18, CM41, LF16–18, DC44. **Giả thiết:** cùng legal observation, target, side information, support và metric; nêu rõ class decoder. **Chuyển giao:** collision bound trước restricted witness; thêm near-collision/conditioning nếu claim đòi robustness. **Không chuyển:** 0/80 thành generalization, native competence hay bit-minimum. **Phân xử:** nếu hai observation giống nhau nhưng target khác, xác định floor do thông tin; nếu không có va chạm, vẫn kiểm restricted class và native riêng.

### KT02 — Nội suy finite không bảo đảm computation tổng quát (C/M)

**Mệnh đề:** class có thể fit finite roster mà chưa xác định được quy luật, chưa chứng minh acquisition hay unseen behavior. **T2/T3**, E-MATH (ICC), E-FROZEN/E-DESIGN (TH theo R0).

**Nguồn:** TH `cm3_ca_exact_capacity_census_closeout_20261203/CM3_CA_ECC_CLOSEOUT_RECEIPT.json` (`89f22f951ef7`); ICC K11–14, K18, LF02, LF05, LF10–12, LF21, LF39. **Giả thiết:** kiểm năng lực lớp trên đúng roster; nhãn khác hoặc held-out semantic family phải cùng quyền quan sát. **Chuyển giao:** label controls, capacity census và split độc lập; xem representability trước acquisition. **Không chuyển:** kết luận augmented rank-1 của TH sang mọi affine class/ICC. **Phân xử:** nếu nhãn đối chứng cũng fit, chỉ giữ claim fit; đánh giá target-specific norm/margin và EVAL mới nếu cần.

### KT03 — Minimum norm và certified margin là công cụ phân xử (M/G)

**Mệnh đề:** so độ khó truy cập bằng witness chuẩn nhỏ nhất hoặc bound đã chứng nhận và margin, với class, scale, bias và constraints đã khóa. **T3**, E-DESIGN (TH), E-MATH (ICC).

**Nguồn:** TH `cm3_3_independent_native_raw_reaudit_20261202/CM3_3_INDEPENDENT_ACCEPTANCE_REPORT.md` (`cc6b3471bb69`); `cm3_ca_minimum_norm_decision_margin_design_v02_closeout_20261203/CM3_CA_NMD_V02_DISTINCT_ACCEPTANCE_CLOSEOUT_RECEIPT.json` (`45681179e583`); `cm3_nmd_precode_final_closeout_20261203/CM3_CA_NMD_IMPLEMENTATION_PRECODE_FINAL_CLOSEOUT_RECEIPT.json` (`83adb4f30f1a`); ICC IF47, CM20–21, CM26, LF16, LF21, DC44–46. **Giả thiết:** cùng features và norm/coordinate convention, bias treatment, target constraints, precision; không so chuẩn giữa gauge khác tùy ý. **Chuyển giao:** khi thích hợp, tách primal feasible witness, lower bound/dual certificate, numerical uncertainty và native margin. **Không chuyển:** chưa có nghiệm NMD mới của TH; min norm không phải intrinsic information cost hoặc learning cost. **Phân xử:** feasible upper/lower bounds có gap khai báo; nếu solver không chứng nhận, verdict là chưa phân xử, không gọi infeasible.

### KT04 — Identity, slot và value là nghĩa vụ riêng (C/M)

**Mệnh đề:** đánh giá riêng từng nghĩa vụ về lựa chọn và nội dung, kể cả admission và global output nếu có. Cách phân rã này không hàm ý độc lập thống kê hoặc nhân quả. **T3**, E-EMP/E-FROZEN (VB theo R0), E-MATH (ICC, có tham chiếu các mục canonical mang nhãn trạng thái `EVIDENCE_BOUNDARY`).

**Nguồn:** VB `VEC2BIT_QUERY_CONDITIONED_BINDING_RESULTS_20261202/RESULT.json` (`ca681ebdee7b`); `VEC2BIT_DECOUPLED_KEY_QUERY_MATCHING_RESULTS_20261202/RESULT.json` (`6de7f72fef34`); `VEC2BIT_FROZEN_ASSOCIATIVE_BINDING_GENERALIZATION_RESULTS_20261202/RESULT.json` (`9c9ff6a3dd4e`); `VEC2BIT_FROZEN_IDENTITY_ALIGNMENT_CAUSAL_LOCALIZATION_PRECODE_V02/AMENDMENT_A01_20261202/SIM1_SIM4_CONSOLIDATED_CLOSEOUT.md` (`dae31287c614`); ICC K04, IF05, IF18, CM11–14, CM16–17, DC14–15. **Giả thiết:** có định nghĩa query/role/slot/value hợp lệ; oracle slot và oracle value là những endpoint rõ ràng, không đưa gold vào native. **Chuyển giao:** bảng lỗi theo strata và joint; chỉ dùng slot nếu candidate có nghĩa vụ đó. **Không chuyển:** không chọn kiến trúc decoupled hay kết luận VB đã generalize. **Phân xử:** đổi query/role cùng history; nếu slot đúng mà value sai, chưa đủ cơ sở quy lỗi vào identity; oracle endpoint giúp định vị chứ không bảo đảm nguyên nhân duy nhất.

### KT05 — Pairwise correctness không đủ cho global competence (C/M)

**Mệnh đề:** với cùng scores và tập ứng viên chứa đối thủ j, m_global≤m_pair. **T1** cho quan hệ toán học; **T3** cho phương pháp đo. E-MATH (lập luận §3), E-EMP (SF theo R0), E-FROZEN (TH theo R0).

**Nguồn:** SF `MIXER_ARCH_R2_SCIENTIFIC_CLOSEOUT_20261203_V01/SCIENTIFIC_CLOSEOUT.md` (`75b91965b090`); TH native raw reaudit nêu ở KT03; ICC IF38, IF47, V08, DC45, DC49. **Giả thiết:** cùng mẫu, target, score/tie rule và legal candidate set; unique target khi dùng strict margin. **Chuyển giao:** pair margin, global margin, outside-pair error và joint criteria. **Không chuyển:** tỷ lệ SF thành dự báo ICC; nếu bài toán không có ranking thì dùng joint semantic predicate tương ứng. **Phân xử:** khi pair margin dương, global margin âm cho thấy có ứng viên được chấm cao hơn target. Global margin bằng 0 loại unique Top-1 theo strict margin. Nếu giao thức có tie-breaking, Top-1 được báo theo quy tắc phá hòa đã khai báo. Biên toàn cục không dương vẫn tương thích với tương tác cục bộ.

### KT06 — Tương tác quan sát được không quy kết đóng góp tăng thêm (C/M)

**Mệnh đề:** differential interaction, Jacobian và pair effect không xác định duy nhất mechanism hoặc utility. **T3**, E-DESIGN/E-EMP (SF), E-MATH (ICC).

**Nguồn:** SF `SFALT_F0_3_MIXER_MATHEMATICAL_FOUNDATION_V01_20261203.md` MX02–MX07 (`f45fb42f5efb`); `MIXER_ARCH_R2_SCIENTIFIC_CLOSEOUT_20261203_V01/KNOWLEDGE_REGISTER_V01.json` (`ea2fdc8c4f64`); ICC CM07–08, CM17, CM23, CM42, CM46–47, LF29. **Giả thiết:** cùng legal input/context và baseline đầy đủ; can thiệp giữ native parity trước khi đo, không đổi đồng thời nhiều đường ngoài chủ đích. **Chuyển giao:** contrast match/mismatch, sham, ablation với tác dụng phụ được ghi; đo incremental effect trên endpoint phù hợp. **Không chuyển:** zero-read lag 96 không chứng minh sole cause hoặc mọi slow memory hữu ích. **Phân xử:** nếu ordinary comparator đã có cùng interaction/competence, phải tìm dự đoán phân biệt khác hoặc thu hẹp claim.

### KT07 — Xét lớp hàm toàn module, không chỉ toán tử (C/M)

**Mệnh đề:** giới hạn một kernel không tự là giới hạn toàn module; normalization, gate, residual và projection có thể đổi lớp hàm và đường ảnh hưởng. **T2/T3**, E-DESIGN (SF Author), E-MATH (ICC).

**Nguồn:** SF F0.3 V01 MX02–MX07 như KT06; ICC CM01, CM07–08, CM18, CM38–43, LF25, DC11–18. **Giả thiết:** công bố toàn module, activation/normalization, trainable/fixed params, miền và readout; giữ cùng tham số hóa hoặc phân biệt rõ. **Chuyển giao:** xác định operator class và module class; so equivalence/construction trước claim novelty; đo actual learning/cost riêng. **Không chuyển:** hạng 2/64 hoặc tương đương D/D* sang normalization khác, ngoài điều kiện cô lập hay không tự do affine; chưa có distinct F0.3 acceptance theo R0. **Phân xử:** comparator phải có các đường tương tác hợp lệ; equality lớp hàm không chứng minh equal optimization/cost.

### KT08 — Tập trạng thái khả thi khác tập learner đạt tới (C/M/G)

**Mệnh đề:** existence of solution/feasible state không chứng nhận acquisition, reachability hoặc learned continuation. **T2**, E-MATH/E-DESIGN (SF/ICC), E-EMP (VB theo R0).

**Nguồn:** SF `SFALT_F0_2_FINAL_CLOSEOUT_RECEIPT_V01_20261203.json` (`8dc15a98c5f0`); VB binding và decoupled result như KT04; ICC K13, IF23–26, CM27, LF10, LF20–27, LF35–36, DC31, DC34. **Giả thiết:** cùng feasible class/contract; training transcript, initialization, exposure, optimizer, allowed state update và reset được khai báo. **Chuyển giao:** tách existence, optimization, reachable-domain và native competence; matched baseline theo LG02. **Không chuyển:** thất bại protocol nguồn thành impossibility của class; trạng thái frozen không tự chứng nhận reached trajectory khác. **Phân xử:** oracle đạt nhưng learned không đạt chỉ giới hạn protocol; lỗi class phải có chứng minh/cận độc lập.

### KT09 — Geometric alignment không chứng nhận functional substitution (C/M)

**Mệnh đề:** geometric alignment, conjugacy của hệ tọa độ và thay thế tại native readout cố định khác nhau. **T2/T3**, E-MATH (ICC và CG theo R0), E-OPEN cho CGFA-1 empirical.

**Nguồn:** CG `docs/CGFA_F0_GEOMETRIC_ALIGNMENT_FOUNDATIONS_V02.md` (`075804793b93`); `docs/CGFA_F0_SCIENTIFIC_CLOSEOUT_AND_KNOWLEDGE_REGISTER_V01_VI.md` K11–K17, N01–N06 (`d48b72c9188f`); ICC IF16, IF30, IF36, IF40, CM07, CM25–26, CM38–40, LF34. **Giả thiết:** cùng paired domain, map được học chỉ trên FIT nếu có split; biết native readout, legal intervention và metric. **Chuyển giao:** EVAL geometry là diagnostic; thay thế native là phép đo khác; sai số geometry chỉ suy ra output khi có cận sensitivity hợp lệ. **Không chuyển:** không khẳng định CGFA-1 đã transfer giữa layer; readiness không phải empirical evidence. **Phân xử:** kiểm trực tiếp output khi claim chức năng; nếu chỉ đổi tọa độ và đồng thời đổi readout thì không gọi native interchangeability.

### KT10 — Đúng hiện tại không bảo đảm tính đủ cho tiếp diễn (C/M/G)

**Mệnh đề:** state/current readout sufficient chưa chắc sufficient cho legal future action/query; phải xét behavioral equivalence và closure theo horizon. **T2**, E-MATH (ICC, CG theo R0), E-DESIGN (SF).

**Nguồn:** CG CGFA-0 foundation/closeout như KT09; SF F0.2 closeout như KT08; ICC IF19, IF21–30, IF39, IF48–50, CM24–25, CM28–37, CM44, LF33, LF35–38, LF48, DC21, DC24–29. **Giả thiết:** future input/legal action/domain, horizon, policy/reset, source reaccess và protected obligations rõ ràng. **Chuyển giao:** đối chứng current-only, held-out continuation, per-step/final/joint theo claim; lỗi truyền phải giữ same-action/domain hoặc xét policy thay đổi. **Không chuyển:** 3 query cùng state thành 3 transition native; stability không bảo đảm retention. **Phân xử:** hai state hiện cùng output nhưng có legal future phân biệt là phản ví dụ đối với current-only sufficiency.

### KT11 — Tổng quát hóa theo identity, value, role và composition (C/M)

**Mệnh đề:** mỗi trục novelty cần split theo claim. Atomic coverage áp dụng cho các thành phần mà claim tái tổ hợp giả định đã được tiếp xúc. Chỉ report aggregate sẽ che failure của strata. **T3**, E-EMP/E-FROZEN (VB), E-MATH/E-DESIGN (ICC).

**Nguồn:** VB frozen associative generalization và SIM consolidated closeout như KT04; ICC K04, K14–15, LG03–06, V01–04/V08, CM16–17, LF14, LF31–39. **Giả thiết:** semantic equivalence, input law, support, allowed exposure và train/dev/test được khóa; identity/value chủ ý giữ mới cần có target semantics xác định được và quyền tiếp xúc được khai báo. **Chuyển giao:** G1 input holdout khi contract có holdout có ý nghĩa và G2–G4 combination/role/depth/size nếu claim đòi; thêm novel key/value/minority strata khi phù hợp. **Không chuyển:** không yêu cầu mọi CC có tất cả strata, không gọi unseen string tự động là systematic novelty. **Phân xử:** giữ marginals và joint trên cùng records; nếu thiếu exposure cần thiết, không quy failure cho capacity.

### KT12 — Oracle, verifier, probe và native không thay thế nhau (C/M)

**Mệnh đề:** endpoint diagnostic, oracle correctness, độc lập verifier và learned native competence là các nghĩa vụ riêng. **T3**, E-DESIGN/E-QA và E-FROZEN/E-EMP tùy nguồn.

**Nguồn:** ICC V05–08, IF17–18, IF40, CM17, CM45–47, LF18, LF39, DC01, DC10, DC50; TH NMD precode closeout như KT03; VB `VEC2BIT_FROZEN_IDENTITY_ALIGNMENT_CAUSAL_LOCALIZATION_PRECODE_V02/VEC2BIT_PRECODE_V02.md` (`dd94609c9480`), `VEC2BIT_FROZEN_IDENTITY_ALIGNMENT_CAUSAL_LOCALIZATION_PRECODE_V02/AMENDMENT_A02_20261202/A02_FOCUSED_DISTINCT_TECHNICAL_REVIEW_INTAKE.md` (`05970f174caf`); SF R2 closeout như KT05; CG `docs/CGFA_F1_FROZEN_CAPTURE_ELIGIBILITY_REPORT_V01_VI.md` (`152011482afd`), `docs/CGFA_F1_GEOMETRIC_ALIGNMENT_PRECODE_V02_FOCUSED_REVIEWER_B_VI.md` (`bebba6cb8ec6`), `docs/CGFA_F1_RUNNER_READINESS_RECEIPT_V02.json` (`311ab7aa9857`). **Giả thiết:** ghi legal information và endpoint của mỗi arm, scorer không cấp target cho native, verifier đủ độc lập so với claim. **Chuyển giao:** fixture kiểm verifier/parity, baseline native, oracle can thiệp đúng vị trí; tách verdict technical/scientific. **Không chuyển:** CL4 HOLD, missing CG acceptance receipt, TH pending custody không được gán PASS; không lấy số contrast/QA làm bằng chứng learned mechanism. **Phân xử:** nếu parity hoặc verifier không đạt thì dừng diễn giải intervention, không đánh đồng với scientific failure.

## 5. Đối chiếu toàn bộ inventory 215 mục canonical

Đã truy xuất các tệp register theo exact ref, nhận dạng 18/50/47/50/50 dòng ID. Đây là đối chiếu theo họ tri thức và các mục liên quan trực tiếp; không tuyên bố từng định lý trong 215 mục được tái chứng minh hay mỗi mục có bằng chứng bên ngoài mới. Các nhóm dưới đây là phân hoạch toàn bộ inventory, không đếm trùng; ID cụ thể liên quan ở §4 có thể nối nhiều KT. Các mục không được dẫn riêng vẫn giữ nguyên trạng thái canonical.

| Phân hoạch register | Số mục | Củng cố / bổ sung / khoảng trống |
|---|---:|---|
| K01–K10 | 10 | KT04, KT10: role, context, final-output shortcuts, oracle state sufficiency; CC không là primitive. KT05–KT06 liên hệ ở cấp phương pháp. |
| K11–K18 | 8 | KT02, KT08, KT11–12: finite identifiability, expressiveness vs learning, G1–G4; thêm label control và endpoint map. |
| IF01–IF10 | 10 | KT01, KT04: legal observations, timing, restricted accessibility, minimality; bổ sung diagnostic norm/near-collision. |
| IF11–IF20 | 10 | KT01–03, KT09, KT12: derived result vs source information, probe/native, representation/feature changes. |
| IF21–IF30 | 10 | KT08–10: future equivalence, closure, policy; thêm current-state vs updated-state test. |
| IF31–IF40 | 10 | KT05–06, KT09–10: joint protection, feasible increment, geometry/retention; không suy causal isolation từ probe. IF38 hỗ trợ trực tiếp cho joint scoring. |
| IF41–IF50 | 10 | KT03, KT05, KT10: approximate contract, joint metric, certified margin và lan truyền. |
| CM01–CM17 | 17 | KT01–07, KT11–12: restricted class, interaction, role binding, access, recombination; thêm full-module audit. CM08 hỗ trợ trực tiếp cho giới hạn quy kết tương tác. |
| CM18–CM27 | 10 | KT06–10: residual, protected subspace, feasibility vs learned control; giữ exact/tangent distinction. |
| CM28–CM37 | 10 | KT08, KT10–11: sequential/merge/composition, reachable states; không chứng nhận acquisition bằng oracle. |
| CM38–CM47 | 10 | KT06–07, KT09–12: equivalence levels, bounds theo class, conventional coverage, hypothesis/failure boundaries. |
| LF01–LF10 | 10 | KT02, KT08, KT11–12: transcript, identification, exposure và native acquisition. |
| LF11–LF20 | 10 | KT01–04, KT08, KT11: inductive class, role, restricted readout, fixed/acquired access. |
| LF21–LF30 | 10 | KT03, KT06–08: objective floor vs optimization, reparameterization; thêm certified witness controls. |
| LF31–LF40 | 10 | KT09–12: interface/gauge, reachable composition, systematic transfer; không suy from held-out. |
| LF41–LF50 | 10 | KT08–10: source cost, portfolio retention, path vs endpoint; gaps về learned accumulation chưa đóng. |
| DC01–DC10 | 10 | KT05, KT12: quality/workload/rights/units, oracle vs learned/physical; không cộng units tùy ý. |
| DC11–DC20 | 10 | KT04, KT06–07: search vs gather, module counts, formation và resource trade-off. |
| DC21–DC30 | 10 | KT10: legal reaccess, running vs independent summary, horizon precision; không suy total advantage. |
| DC31–DC40 | 10 | KT08, KT11: exposure, adaptation, acquisition/retention/lifecycle, failed runs; không suy cost gain từ witness. |
| DC41–DC50 | 10 | KT03, KT05, KT09–10: conditioning, rank/precision, joint Pareto; physical/scaling chưa đo. |
| **Tổng** | **215** | **K18 + IF50 + CM47 + LF50 + DC50; không sửa canonical.** |

**Củng cố:** hầu hết các mệnh đề KT là tri thức ICC đã có ở cấp toán học hoặc evidence boundary. Bằng chứng ngoài ICC làm rõ vì sao các ranh giới này cần được tôn trọng, không phải phép chứng minh lại. **Bổ sung phương pháp:** bảng phân rã endpoint, norm/margin certificate dưới class/scale cố định, outside-pair/joint scoring, full-module comparator audit, native substitution test, và source/semantic novelty strata. **Khoảng trống:** functional accessibility dưới ngân sách, learned binding, incremental useful interaction, learned reusable continuation. Không thêm ID K/IF/CM/LF/DC; KT là register tham chiếu độc lập.

## 6. Bốn câu hỏi khoa học mở U-KT01–U-KT04

### U-KT01 — Từ information sufficiency tới accessible/native computation

**Câu hỏi:** khi legal observation đủ, điều gì làm lớp computation hạn chế có thể truy cập, và điều gì làm learner thực sự dùng thông tin? **Kế thừa:** IF01, IF06–08, IF14, IF18; LF16–18, LF21, DC44–46; U1/U2/U3 của F0.5. **Giả thuyết ứng viên T4:** organization/feature formation phù hợp với cấu trúc target có thể cải thiện norm/margin hoặc resource-constrained access, nhưng lợi ích học cần bằng chứng riêng. **Phân xử:** cùng observation/rights và target, collision floor, conventional decoder class, norm/margin control, label control, native scores và held-out; tách representation floor, optimization gap, precision/conditioning. **Falsifier:** không có lợi ích trên metric đã định khi match quality/resource, hoặc lợi ích cũng xuất hiện với nhãn đối chứng/ordinary baseline khiến claim target-specific không đứng vững. **Không suy:** exact non-collision không nghĩa là robustness hoặc information intrinsic cost thấp. Ưu tiên phương pháp cao, chưa khóa candidate.

### U-KT02 — Identity binding tổng quát hóa có hệ thống

**Câu hỏi:** learner có thể dùng query hợp lệ để chọn đúng role/identity và giải mã value mới khi cạnh tranh với toàn bộ alternatives không? **Kế thừa:** K04/K14, IF05, CM11–17, LF14/LF31–39, CC02/03/05 và U1/U2/U5. **Giả thuyết T4:** cấu trúc access/relation dùng chung phù hợp có thể hỗ trợ recombination; không mặc định key/query decomposition là cần thiết hoặc đủ. **Phân xử:** paired swaps, khóa mới, value mới, role/composition holdout, minority/frequency controls, oracle slot/value chỉ ở arm diagnostic. Kiểm atomic coverage và semantic split. So ordinary indexed/readout hoặc conditional functions theo cùng legal rights, với learned reference cùng exposure khi claim học. **Falsifier:** target-slot hoặc value/joint/global correctness không đạt trên strata đã khóa; ưu thế biến mất với đối chứng cùng quyền thông tin. Phân biệt lỗi admission, choice, value, output; không chọn sole cause trước causal contrast.

### U-KT03 — Incremental interaction tạo năng lực hữu ích

**Câu hỏi:** một phép tương tác mới bổ sung chức năng/learning/cost advantage nào mà whole-module comparator chưa có? **Kế thừa:** CM07–08, CM38–43, CM46–47, LF25/LF29, DC16–20; H-R, U1/U2/U4. **Giả thuyết T4:** structured interaction phù hợp với task family có lợi ích đo được so với dense/product/MLP hoặc đối chứng conventional đủ năng lực. **Phân xử:** xem function class toàn module trước, định nghĩa interaction contrast, match/mismatch structure, parity/sham và off-target checks; giữ cùng inputs, precision, exposure và quality. Báo global/joint competence, không chỉ Jacobian hoặc pairwise effect. **Falsifier:** đối chứng đạt tương đương chỉ bác lợi thế đã định nếu phép so sánh đủ khả năng phát hiện lợi thế đó. Nếu bằng chứng tài nguyên chưa đủ, lợi thế tài nguyên vẫn `unresolved`. **Không suy:** local cross derivative là đủ cho learned binding; hạng thấp tự động rẻ hoặc dễ học.

### U-KT04 — Reusable, compositional và protected continuation

**Câu hỏi:** điều kiện nào khiến năng lực đã hình thành có thể tái sử dụng qua interface, role, composition và legal future state mà không mất hành vi cần giữ? **Kế thừa:** IF21–30/IF39/IF48–50, CM24–25/CM28–37, LF31–50, DC21–29/DC38–39; H-S, H-P và U1/U2/U3/U4. **Giả thuyết T4:** reusable rule và functional interface có thể giảm target effort hoặc giữ joint behavior qua horizon, khi domain/closure đúng và cost toàn vòng đời tương ứng. **Phân xử:** current vs future behavior, learned vs oracle components, held-out combinations, matched scratch/unrelated source, legal reset, state substitution nếu contract đòi; distinguish fixed state queries vs updated trajectories; báo path/endpoint retention riêng. **Falsifier:** geometry/current readout tốt nhưng legal continuation hoặc joint protected competence trượt; gain chỉ do thêm exposure hoặc source cost xóa lợi ích tổng. **Không suy:** same-step Lipschitz/stability tự bảo đảm semantic retention. Không khóa state representation hoặc memory mechanism.

Bốn U-KT là các phiên bản tập trung của U1–U6 canonical, không xóa các nghĩa vụ còn mở. U4 lý thuyết vẫn đã đóng scoped, lợi thế thực đo chưa xác lập; U6 novelty vẫn mở. Một nghiên cứu tương lai có thể phân xử hơn một câu hỏi, nhưng phải đăng ký claim chính và tránh đổi tiêu chí sau khi thấy kết quả.

## 7. Nguyên tắc thiết kế và phân xử computation dành cho ICC

| ID | Nguyên tắc áp dụng | Lý do / ranh giới |
|---|---|---|
| P01 | Contract-first: xác định target, role, legal observation, query arrival, future actions, quality trước mechanism. | Charter/CC; không tăng quyền thông tin cho candidate. |
| P02 | Tách cận thông tin, restricted class, witness, learned/native utility. | KT01–03, KT08; exact fit không phải inference competence. |
| P03 | Phân rã endpoint có ý nghĩa theo bài toán; định vị admission, access, transform, value, output khi tồn tại. | KT04/12; không ép slot vào mọi architecture. |
| P04 | Đối chứng thông thường đủ năng lực, toàn module, cùng legal rights; kiểm fixed/acquired contributions. | KT06–08, MSM; không tạo baseline bị trói giả tạo. |
| P05 | Chỉ claim causal effect khi can thiệp hợp lệ, native parity, endpoint/negative controls và off-target rõ. | KT06/12; tương quan hoặc ablation đơn không xác định duy nhất mechanism. |
| P06 | Metric gắn với nghĩa vụ: global/joint, per-stratum, worst/near-miss nếu claim cần; định tie/tolerance trước. | KT05/11; marginal không chứng nhận joint. |
| P07 | Geometry là diagnostic; substitution và continuation có hợp đồng độc lập. | KT09–10; map FIT không được dùng EVAL để điều chỉnh; native readout cố định nếu claim yêu cầu. |
| P08 | Tách representation, acquisition, transfer, continuation, retention; match exposure/tuning/seed. | LG01–06/V01–08; oracle success không là học. |
| P09 | Precision và robustness phải có cận hợp lệ; không dùng rank-floor làm upper bound. | F0.5 §7.4, KT03; strict Δ>2η khi có valid score bound. |
| P10 | Hạch toán total cost trên cùng workload/quality/legal rights, kể cả formation/search/source learning/retention. | DC01/02/31/49; không suy measured advantage từ proxy. |
| P11 | Tri thức âm là kết quả có giá trị; failure được giới hạn đúng class/protocol/contract. | KT02/04–08; không coi HOLD hoặc QA fail là bác bỏ toàn cơ chế. |
| P12 | Giữ nghiên cứu cá nhân gọn: chỉ đo các nghĩa vụ cần thiết cho claim và kiểm tài nguyên đủ; không thêm infrastructure/gate. | A09/MSM, V07; không bỏ scientific validity hoặc custody, không biến mỗi metric thành phase riêng. |

## 8. Đề xuất đầu vào F0.6 — chưa mở, chưa khóa assay

### 8.1. Đối chiếu CC01–CC05 trước lựa chọn

| Contract canonical | Vai trò trong phân xử đề xuất | Giới hạn |
|---|---|---|
| CC01 elementary | Conventional sanity control cho acquisition/optimization cơ bản; thiết lập đúng observation và score. | CC01 trên toàn miền Boolean vẫn là sanity control hợp lệ. Toàn miền không có unseen input để lập G1 holdout và contract không đòi hỏi binding. |
| CC02 relational | Ordered operands, implication role swap, XOR; phân biệt relational computation và role confusion. | Không chứng nhận variable binding tổng quát từ truth table. |
| CC03 context-conditioned | Context đến cùng input. CC03 là ứng viên cho query/role/operator-dependent access. Context-blind bound 5/8 chỉ thuộc CC03 gốc. | Mở rộng role/key/value là biến thể cần đặc tả; không áp 5/8 cho mọi phân bố. |
| CC04 compositional | Kiểm tái tổ hợp và trace khi claim đòi, có semantic-equivalent shortcut controls. | P,N trên Z₃ chỉ 6 transforms; depth không chứng minh reasoning depth; final-only shortcut hợp lệ nếu contract chỉ final. |
| CC05 continuation | A parity và B delayed indexed retrieval làm rõ khác nhau về information/payload. Trong CC05-B, query đến sau encoding, khi source đã hết quyền truy cập. | Cận payload n bit chỉ áp dụng cho CC05-B exact, deterministic, fixed-width dưới các giả thiết canonical. Cận này tính payload logic. Hợp đồng để ngỏ kiến trúc bộ nhớ. |

**Đề nghị ưu tiên có điều kiện:** một assay binding có truy vấn điều kiện theo hợp đồng CC03 hoặc CC05-B (có thể dùng CC02 role contrasts, CC01 sanity control, CC04 chỉ nếu claim composition). Biến thể kết hợp phải xác lập lại oracle và các cận cho hợp đồng mới. Lý do là có thể phân xử nhiều nghĩa vụ với workload gọn. Nhưng phải chọn **một claim chính** trước; không gộp toàn bộ năm CC thành benchmark lớn hay coi binding là đích ICC duy nhất. Nếu claim trọng tâm khác, chọn assay khác theo Charter. Chưa khóa domain, labels, candidate, size, dtype, threshold, budget hay split.

### 8.2. Bản thiết kế precode tương lai (chỉ đề xuất nội dung)

1. Claim và hypothesis: mô tả primary functional/learning/efficiency outcome, miền, falsifier; phân biệt H0 oracle adequacy với H0 trained comparator.
2. Contract: source, legal context/query arrival, roles, observation rights, source reaccess, outputs, terminal/reset/horizon, tie/tolerance; xác định oracle label và verifier độc lập. Nếu slot không phải một phần contract/candidate, không tạo metric slot giả.
3. Capacity/access: collision floor nếu xác định được; restricted class với norm/precision/work, oracle reference và witness nếu phù hợp. Phân biệt lower/upper bound và numerical uncertainty.
4. Arms tối thiểu có khả năng phân xử: ordinary conventional reference; learned comparator cùng trainable scope/exposure nếu claim học; native candidate (chưa chọn); diagnostic oracle/probe/counterfactual với explicit information injection; sham/parity chỉ khi có causal intervention. Không tự cấp gold hoặc future query cho native.
5. Split: TRAIN/DEV/TEST theo V01–V08; G1 input holdout khi contract có holdout có ý nghĩa, G2/G3/G4 theo claim, semantic overlap audit, near-miss và role swaps; nếu dùng novel key/value/minority strata thì đăng ký trước; TEST vẫn sealed. FIT/EVAL của map diagnostic phải độc lập theo claim.
6. Metrics: primary endpoint theo contract; secondary admission/slot/value nếu tồn tại, pair/global margin khi có ranking, joint target/protected/continuation predicates nếu relevant. Báo theo strata và seed, denominator, invalid/exception records; không nhân marginal, không thay primary metric khi thấy số liệu.
7. Costs: ledger DC01–02/DC31; formation, search/read, transform, state/precision, reuse/adaptation/retention; work/span/traffic/live set và physical measurements là các biến khác nhau. Chỉ đo physical khi claim cần; kiểm máy đủ cho envelope thực thi và giữ CPU-first nếu phù hợp, không biến hạ tầng thành câu hỏi khoa học.
8. Falsifier và verdict: failure của technical parity/verifier dẫn đến evidence-inadmissible; failure của valid scientific assay chỉ bác claim theo scope; nếu oracle lower/upper gap chưa phân xử thì ghi unresolved. Không yêu cầu mở thêm gate ngoài F0.6.

### 8.3. Hypothesis mapping và điều kiện sử dụng

| Hypothesis F0.5 §8.5 | Bổ sung từ C-KTR | Điều kiện bác bỏ/không được claim |
|---|---|---|
| H0 | Conventional oracle coverage giữ nguyên; learned conventional reference phải học cùng exposure/rights nếu so học. | Một protocol trượt không bác mọi conventional class. |
| H-R | KT06–07 và U-KT03: whole-module capacity, incremental interaction, match/mismatch. | Pairwise interaction cao nhưng primary competence/quality không đạt hoặc đối chứng đạt tương đương trong phép so sánh đủ khả năng phát hiện lợi thế đã định (§6, U-KT03). |
| H-S | KT04, KT08, KT11 và U-KT02/04: shared role/relation reuse, source/target effort, novel combinations. | Gain chỉ do thêm exposure, fit hoặc marginal cost không tính source/retention. |
| H-P | KT09–10: fixed native readout, joint protected/future behavior, policy/horizon. | Bất kỳ protected/continuation obligation đã đăng ký không đạt; geometry/current success không cứu claim. |
| H-E | DC ledger và KT03/05/07/12: same quality, legal workload, precision, evidence tier, baseline execution hợp lý. | Khác chất lượng/rights, numerical bounds không hợp lệ hoặc total cost không đạt; không claim physical từ arithmetic counts. |

## 9. Scientific closeout cấp Author

**Trạng thái candidate:** Đã tiếp thu RC01–RC08 và đối chiếu diff với v0.1. Reviewer B đánh giá v0.1 là **PASS SCOPED** theo handover do người dùng cung cấp. Phán quyết được dẫn cho đúng phiên bản đã review. Publication trên `main` và closeout chính thức chờ chủ nhiệm phê duyệt.

### 9.1. Căn cứ nghiệm thu và tệp gốc

Tệp gốc `ICC_C_KTR_SCIENTIFIC_SYNTHESIS_AND_KNOWLEDGE_REGISTER_V01_VI.md` được đọc từ `docs/` trong workspace ICC. Author xác minh 49.704 byte, 305 dòng và SHA-256 `28ea3e59436ec7941b6eb929158a990084c058a03abc947ddc935be748114154`. Candidate là tệp v0.2 riêng. GitHub xác nhận commit ICC tham chiếu `ee0e7000571dd8f9e2ea13533b140adc7064ad45`. [Commit canonical ICC](https://github.com/minhtri22/icc/commit/ee0e7000571dd8f9e2ea13533b140adc7064ad45)

Nguồn nghiệm thu là **handover Reviewer B do người dùng cung cấp (user supplied)** trong chat ICC, cho operation `ICC_C_KTR_FOCUSED_DISTINCT_SCIENTIFIC_ACCEPTANCE`. Phụ lục A giữ nguyên nội dung handover. Đối chiếu diff ở §9.2 do Author thực hiện. Nguồn của các con số 12/12 KT, 215/215 mục, 6/6 Git blob, 4/4 câu hỏi mở và 12/12 nguyên tắc là handover v0.1. [Tin nhắn handover trong chat ICC](https://chatgpt.com/c/6b113b4e-8854-83ec-bb81-b22896eab76f#7913cdb5-9dc0-405e-a97f-f52c8e220ec9)

### 9.2. Kiểm toán diff theo phạm vi

Số dòng dưới đây trỏ tới v0.1. Phần khác biệt ngoài các dòng RC thuộc thông tin phiên bản ở đầu tệp, trạng thái closeout và handover ở cuối tệp.

| Hiệu đính | Vị trí trong v0.1 | Kết quả đối chiếu |
|---|---|---|
| RC01 | §4 KT04, dòng 129 | Đánh giá riêng các nghĩa vụ, tránh hàm ý độc lập thống kê hoặc nhân quả. |
| RC02 | §4 KT05, dòng 137 | Biên 0 loại unique Top-1 theo strict margin. Khi có tie-breaking, áp dụng quy tắc đã khai báo. |
| RC03 | §4 KT11, dòng 171 và 173 | Atomic coverage theo giả định tiếp xúc của claim tái tổ hợp. Identity/value chủ ý giữ mới có ngữ nghĩa đích xác định và quyền tiếp xúc được khai báo. |
| RC04 | §1.1 và §4 KT04, dòng 34 và 129 | `EVIDENCE_BOUNDARY` là nhãn trạng thái canonical. Danh mục evidence tier giữ nguyên. |
| RC05 | §5, dòng 187, 192 và 194 | K01–K10 liên hệ KT05–KT06 ở cấp phương pháp. IF38 và CM08 lần lượt hỗ trợ trực tiếp joint scoring và giới hạn quy kết tương tác. |
| RC06 | §6 U-KT03 và §8.3 H-R, dòng 224 và 279 | Tương đương chỉ phân xử trong phạm vi phép so sánh phát hiện được lợi ích đã định. Lợi thế tài nguyên còn unresolved khi chứng cứ chưa đủ. |
| RC07 | §8.1, dòng 257, 259 và 261 | CC03 nhận context cùng input. CC05-B nhận query sau encoding, khi source hết quyền truy cập. Biến thể kết hợp cần oracle và cận theo hợp đồng mới. |
| RC08 | §4 KT11, §8.1 và §8.2, dòng 173, 255 và 269 | G1 dùng khi contract có holdout có ý nghĩa. CC01 toàn miền là sanity control hợp lệ. |

Đối chiếu toàn văn xác nhận các dòng còn lại của §0–§8 khớp v0.1. Phân hoạch 215 mục K/IF/CM/LF/DC, 12 ID KT, bốn câu hỏi U-KT và 12 nguyên tắc thiết kế được bảo toàn. H0/H-R/H-S/H-P/H-E và CC01–CC05 giữ vai trò đã định, với phần diễn giải H-R và các hợp đồng CC được hiệu đính trong phạm vi trên.

Các giới hạn của R0 và phạm vi kết quả âm vẫn áp dụng. Custody lịch sử của Think, bản Author v0.1 và trạng thái CL4 của Vec2Bit, biên nhận và kết quả thực nghiệm CGFA-1, cùng trạng thái cấp Author của SFALT F0.3 giữ phạm vi bằng chứng đã nêu ở §2. Assay query-conditioned binding vẫn là đề xuất có điều kiện. Quyết định chọn claim và candidate thuộc một lượt được ủy quyền riêng.

### 9.3. Trình chủ nhiệm

Đề nghị phê duyệt publication của successor v0.2 và xác nhận chính thức đóng `ICC_C_KTR_SCIENTIFIC_CLOSEOUT` trong phạm vi `PASS SCOPED`. F0 giữ `OPEN`, F0.5 `CLOSED PASS SCOPED`, F0.6/F0.7/F1 `UNOPENED` và TEST `LOCKED`. F0.6 cần ủy quyền riêng sau closeout. Lượt này chỉ hoàn thiện tài liệu và đối chiếu diff.

**Remember — Route — Compose — Learn — Think.**

## Phụ lục A. Handover Reviewer B (user supplied)

Bên dưới là nguyên văn handover do người dùng cung cấp. Các phát biểu về phép kiểm và thẩm quyền trong trích dẫn thuộc handover v0.1.

> # ICC — C-KTR Independent Scientific Acceptance Handover
>
> **Vai trò tiếp nhận:** Author.
>
>
>
> **Operation đã nghiệm thu:** `ICC_C_KTR_FOCUSED_DISTINCT_SCIENTIFIC_ACCEPTANCE`
>
> ## 1. Phán quyết Reviewer B
>
> `PASS SCOPED`
>
>
>
> Chấp nhận C-KTR v0.1 ở phạm vi tổng hợp khoa học, chuyển giao tri thức và phương pháp phân xử computation.
>
> - KT01–KT12: 12/12 được nghiệm thu scoped.
> - Canonical inventory: 215/215, đủ và không trùng.
> - Canonical Git blobs: 6/6 khớp khi tính lại.
> - U-KT01–U-KT04: 4/4 được chấp nhận ở cấp câu hỏi khoa học mở.
> - P01–P12: 12/12 phù hợp ở cấp nguyên tắc thiết kế.
> - Ánh xạ CC01–CC05 và H0/H-R/H-S/H-P/H-E: phù hợp.
> - Đề xuất đầu vào F0.6: đủ điều kiện thảo luận precode khi được cấp quyền.
> - Không có blocker khoa học đối với C-KTR closeout scoped.
>
> ## 2. Exact custody
>
> Canonical ICC commit:
>
>
>
> `ee0e7000571dd8f9e2ea13533b140adc7064ad45`
>
>
>
> Artifact:
>
>
>
> `ICC_C_KTR_SCIENTIFIC_SYNTHESIS_AND_KNOWLEDGE_REGISTER_V01_VI.md`
>
> - 49.704 bytes.
> - 305 dòng.
> - Hai phép tính SHA-256 độc lập trên byte gốc cho cùng kết quả.
>
> SHA-256:
>
>
>
> `28ea3e59436ec7941b6eb929158a990084c058a03abc947ddc935be748114154`
>
>
>
> Digest tính lại khớp digest được Author báo cáo; chưa có digest phát hành độc lập riêng.
>
>
>
> Canonical reference:\
> [https://github.com/minhtri22/icc/tree/ee0e7000571dd8f9e2ea13533b140adc7064ad45/docs](https://github.com/minhtri22/icc/tree/ee0e7000571dd8f9e2ea13533b140adc7064ad45/docs)
>
> ## 3. Tiếp thu các hiệu đính của Reviewer B
>
> Các mã RC01–RC08 dưới đây được đặt để thuận tiện bàn giao, không phải scientific gates mới.
>
> | ID   | Phạm vi           | Hiệu đính                                                                                                                                                                       |
> | ---- | ----------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
> | RC01 | KT04              | Thay “kiểm độc lập” bằng “đánh giá riêng từng nghĩa vụ”, tránh hàm ý độc lập thống kê hoặc nhân quả.                                                                            |
> | RC02 | KT05              | Global margin bằng 0 loại unique Top-1 theo strict margin; kết quả nếu có tie-breaking phụ thuộc quy tắc phá hòa.                                                               |
> | RC03 | KT11              | Atomic coverage áp dụng cho thành phần mà claim tái tổ hợp giả định đã được tiếp xúc. Identity/value chủ ý giữ mới cần ngữ nghĩa xác định được và quyền tiếp xúc được khai báo. |
> | RC04 | Evidence tier     | Làm rõ EVIDENCE_BOUNDARY là nhãn trạng thái canonical, không phải evidence tier mới.                                                                                            |
> | RC05 | Canonical mapping | KT05–KT06 với K01–K10 là liên hệ phương pháp; IF38 và CM08 là nguồn hỗ trợ trực tiếp cho joint scoring và giới hạn quy kết tương tác.                                           |
> | RC06 | U-KT03            | Chỉ dùng kết quả tương đương để phân xử lợi thế khi phép so sánh đủ khả năng phát hiện lợi ích đã định. Nếu bằng chứng tài nguyên chưa đủ, giữ unresolved.                      |
> | RC07 | F0.6              | Phân biệt CC03 nhận context cùng input với CC05-B nhận query sau encoding, khi source không còn được truy cập. Biến thể kết hợp phải xác lập lại oracle và bounds.              |
> | RC08 | F0.6 split        | G1 input holdout chỉ áp dụng khi contract có holdout có ý nghĩa; CC01 toàn miền vẫn là sanity control hợp lệ.                                                                   |
>
> Đây là các hiệu đính làm rõ phạm vi và phương pháp, không phủ định verdict PASS SCOPED.
>
> ## 4. Những giới hạn phải bảo toàn
>
> - Không nâng các kết quả từ Think, Vec2Bit, SFALT và CGFA được dẫn theo R0 thành bằng chứng đã được Reviewer B tái kiểm toán độc lập.
> - Không chuyển KT01–KT12 thành 12 định lý mới.
> - Không thay đổi 215 mục tri thức canonical hiện hữu.
> - Không suy learned competence từ oracle, probe, mathematical feasibility hoặc technical QA.
> - Không tuyên bố physical superiority hoặc architectural novelty.
> - Mốc 5/8 chỉ thuộc CC03 gốc.
> - Cận payload n bit chỉ thuộc CC05-B exact, deterministic, fixed-width dưới các giả thiết canonical.
> - Không mặc định lựa chọn binding làm mục tiêu duy nhất của F0.6.
>
> ## 5. Thực hiện tiếp theo — duy nhất
>
> `ICC_C_KTR_SCIENTIFIC_CLOSEOUT`
>
>
>
> **Vai trò: Author.**
>
>
>
> Tiếp nhận verdict PASS SCOPED của Reviewer B từ phiên Work.
>
>
>
> Hoàn thiện bản C-KTR cuối cùng bằng cách tiếp thu đúng các hiệu đính RC01–RC08, bảo toàn exact artifact v0.1 và công bố bản successor có truy vết rõ ràng.
>
>
>
> Tích hợp biên nhận nghiệm thu Reviewer B vào hồ sơ khoa học của C-KTR. Kiểm tra bản cuối không làm thay đổi nội dung khoa học đã được nghiệm thu.
>
>
>
> Trình chủ nhiệm nghiệm thu publication và chính thức đóng C-KTR.
>
>
>
> Chỉ cần duy trì một tài liệu khoa học hợp nhất và thông tin nghiệm thu tương ứng. Không xây dựng thêm hạ tầng, không tái kiểm toán năm workspace và không mở thêm vòng nghiên cứu phụ.
>
> ## 6. Trạng thái quyền hạn
>
> - F0.1–F0.5: bất biến.
> - F0.5: CLOSED PASS SCOPED.
> - F0: OPEN.
> - F0.6/F0.7/F1: UNOPENED.
> - TEST: LOCKED.
> - Không lựa chọn kiến trúc.
> - Không benchmark.
> - Không training.
> - Không thực thi thí nghiệm mới.
>
> F0.6 chỉ được mở sau khi hoàn tất C-KTR closeout và có ủy quyền riêng của chủ nhiệm.
>
>
>
> **Remember — Route — Compose — Learn — Think.**
