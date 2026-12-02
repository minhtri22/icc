# ICC — Targeted successor remediation and AR regression handoff

**Operation:** `ICC_FOUNDATION_CHARTER_V01_MPR_INTEGRATION_INDEPENDENT_REVIEW`  
**Date:** 02.12.2026  
**Role:** Author — not Reviewer B  
**Disposition:** TWO_TARGETED_REMEDIATIONS_COMPLETE — INDEPENDENT_SUCCESSOR_VERIFICATION_PENDING — OWNER_APPROVAL_HOLD

## 1. Source identity and scope

Parent: `NEURAL_FOUNDATIONS_CHARTER_V02_REVIEW_CANDIDATE_VI.md` — 35,353 bytes — SHA-256 `0544fb940c01694d8e91d6a755aed20765a3c59c221be8513868059bb569fb9b`. Recomputed from the Library file and matched Reviewer B's reported exact pin. The parent is not overwritten.

Successor: `NEURAL_FOUNDATIONS_CHARTER_V02_REVIEW_CANDIDATE_R01_VI.md` — 35,762 bytes — SHA-256 `f51c29ae05801ec8ed9e5527aad215d210877686300991874fe3a6f012ad5a12`. R01 is a file-level revision suffix within Charter v0.2; version heading and approval status remain unchanged to preserve all non-target content. No v0.3 or new axiom.

Reviewer B's successor report is supplied by Owner in this conversation: 12/14 IR and 9/11 RV pass, two MEDIUM required residuals, zero new critical/high findings. Author accepts both residuals. Historical reviewer results remain unchanged; this is not a new independent review verdict.

## 2. Exact edits (two only)

### ICC-V02-R01 — A03 (IR04 → RV04)

**Before:** hệ computation tham số hóa và cơ chế hình thành và truy cập toán hạng phải học được từ objective hợp lệ theo claim.

**After:** Hệ computation phải có khả năng hình thành năng lực thông qua learning từ objective và input hợp lệ theo claim. Formation, access, elementary computation và các vai trò chức năng khác có thể cố định hoặc được tham số hóa; không bắt buộc từng thành phần phải học riêng.


### ICC-V02-R02 — §09 (IR11 → RV09)

**Before:** Không mở phase tiếp khi closeout còn thiếu, trừ quyết định Owner sửa scope có truy vết.

**After:** Owner có thể điều chỉnh scope, dependency, ngân sách hoặc exit criteria của phase hiện hữu bằng quyết định có truy vết. Phase tiếp theo chỉ được mở sau khi phase hiện hữu đã hoàn tất closeout theo scope được duyệt, bao gồm reaudit, consolidation và merge evidence tương ứng.

R01 makes A03 consistent with §4.4: fixed operand access and fixed elementary operators can participate in a learning system. The rest of A03 remains byte-identical. R02 distinguishes Owner authority to adjust the current scope from authority to open the next phase; §07 remains unchanged, including early learning/transfer/composition assays within current scope.

## 3. Byte-level regression

- Parent binary SHA-256 matches the exact reviewed candidate.
- Exactly two uniquely matched UTF-8 substrings replaced; two changed lines, no insertions/deletions of lines.
- Reverse replacements reconstruct every byte of the parent. All non-target content is identical, including the A09/MSM text, historical source pins and approval status.
- No change to §§01–02, 04–08, or other clauses in §§03/09. No formatting cleanup or other editorial modifications.

## 4. Original AR scope and Author regression

AR01–AR10 labels below are copied from the original review instruction visible in this conversation. AR11 label and eight questions are copied from the original MSM addendum visible in this conversation. This restores the text available in the original conversation, not a claim that a contemporaneous versioned AR artifact existed. Reviewer B must confirm the recovered scope and the two local fixes. Historical independent verdicts are not overwritten. The following is an Author-level 11/11 coverage check, not independent 11/11 PASS.

| ID | Nguyên văn tiêu chí ban đầu | Charter | Author disposition | Evidence / reasoning |
|---|---|---|---|---|
| AR01 | Tầm nhìn, mục tiêu B-scale và tính nhất quán chiến lược | §01, §08 | PASS DESIGN — bảo toàn | Tầm nhìn và B-scale, CPU-first không phải CPU-only; không thay đổi byte. |
| AR02 | Ba trục Information–Computation–Continuation | §03, §4.4 | PASS DESIGN — bảo toàn | I, C_comp, C_cont là thuộc tính; không áp đặt module. |
| AR03 | Computation-contract-first và observation equivalence | A02, §4.1–4.2 | REMEDIATION RETAINED | Contract quyết định operands; domain, query, action và policy được khai báo. |
| AR04 | Mathematical sufficiency, transition closure và information bounds | A02, A05, A07, §4.2–4.3 | REMEDIATION RETAINED | Fiber invariance, legal action, finite horizon, lower bounds, approximate error propagation. |
| AR05 | Learnability, knowledge transfer và generalization | A03, §4.4, §05 | TARGETED FIX — AUTHOR PASS | System-level learnability; formation/access có thể cố định; giữ nguyên expressiveness, optimization, sample/compute efficiency, generalization và oracle caveat. |
| AR06 | Logic, deep reasoning và independent verification | A08, §05–06 | PASS DESIGN — bảo toàn | Formal oracle, held-out depth, trace/checker, không đồng nhất diễn giải với reasoning. |
| AR07 | Selectivity, preservation, numerical stability và continuation | A04, A05, A08, §4.3 | REMEDIATION RETAINED | Protected payload, cross-interference, error tolerance và horizon; stability không bảo đảm retention. |
| AR08 | Conventional equivalence, matched cost và scaling feasibility | A06, §05–08 | REMEDIATION RETAINED | Sáu loại equivalence; competence, advantage, novelty riêng; full cost ledger và matched controls. |
| AR09 | Phase structure, dependency, falsification và exit criteria | §06–07, §09 | TARGETED FIX — AUTHOR PASS | Scope change có truy vết; không mở phase sau trước closeout; early assays trong scope hiện tại được phép. |
| AR10 | Evidence provenance, negative knowledge và governance | §02, §06, §09 | REMEDIATION RETAINED SCOPED | MPR errata, R5 proposal/reported only; DRG advisory, IR-R10 FALSIFIED_SCOPED; provenance limits giữ nguyên. |
| AR11 | Minimum Sufficient Mechanism | A09, MSM-01–04, §4.4, §06–08 | REMEDIATION RETAINED | Constrained minimality, conventional operators, Pareto trade-off, learnability/robustness, minimum governance. |

### AR11 — Eight original review questions (verbatim from conversation)

1. Liệu Charter có đang áp đặt độ phức tạp kiến trúc không cần thiết ngay từ đầu hay không.
2. Liệu các hợp đồng chức năng có bị hiểu sai thành yêu cầu xây dựng những module riêng biệt hay không.
3. Khả năng sử dụng MLP, linear operators và conventional neural primitives làm nền tảng hoặc đối chứng.
4. Điều kiện khoa học cần thiết để bổ sung một cơ chế mới.
5. Sự khác biệt giữa minimal mechanism, minimal parameters, minimal computation và minimal persistent state.
6. Khả năng học, composition, knowledge transfer, logic và suy luận sâu của các đơn vị tính toán đơn giản.
7. Nguy cơ tối giản quá mức làm suy giảm khả năng học hoặc cản trở scaling lên hàng tỷ tham số.
8. Liệu chính quy trình quản trị nghiên cứu có đang trở nên phức tạp hơn mức cần thiết hay không.

AR11 original review also requires counterexamples against MSM, separate adjudication of A09 and MSM-01–04, consolidation into the same Independent Review Report without a new operation/phase/gate, and preservation of learning, transfer, logic, verified deep reasoning and B-scale goals. The exact A09 and MSM text in v0.2 has not changed. Reviewer B's existing PASS is retained as historical evidence; no re-review of those clauses requested.

## 5. Remaining review action (targeted only)

Reviewer B: recompute parent and successor hashes, check the two exact substitutions and reverse byte reconstruction; adjudicate ICC-V02-R01/IR04/RV04 and ICC-V02-R02/IR11/RV09; confirm original AR01–AR11 scope and regression using recovered criteria, preserving previous accepted findings and scoped provenance. No need to rerun full review. Issue final content verdict and operation disposition separately, recording any remaining evidence gaps. Owner approval stays HOLD until the distinct targeted verification is accepted; F0 is NOT OPENED.

No experiments, model forwards, training, new scientific gates, primitive selection, architecture implementation, remote laptop changes or source-branch reopening occurred in this remediation. Evidence-only work; execution budgets for model runs NOT_APPLICABLE. No claim of independent raw MPR/DRG/E2 revalidation. No direct transmission to Reviewer B or acknowledgment is claimed.
