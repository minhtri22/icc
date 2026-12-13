# ICC F5 DL01 D6 — Thiết kế tối thiểu Role-Order Boundary Trace V01

Operation: ICC_F5_DL01_D6_ROLE_ORDER_BOUNDARY_TRACE_MINIMAL_DESIGN.
Parent CP88; 2026-12-13 ICT; DESIGN_ONLY. No implementation, qualification, runtime grant, or model execution. 66 scientific knowledge IDs preserved.

## 1. Scientific question and inherited boundary

Ở sáu frozen D4 B1155 update608, sự phân biệt chức năng khi đảo thứ tự vai trò suy giảm ở recurrent representation, projection, routing hay computation output? Phân biệt observable representation response, explicit role-slot geometry, routed value differentiation, realized finite output sensitivity và paired correctness. Không tuyên bố đo được khả năng giải mã tùy ý trong h, không dùng probe học, không định vị nguyên nhân duy nhất từ quan sát thuần túy.

CP88 canonical main 62174685de3d36f34080ddb903c20be0c03bbc4f; lineage blob f6e276b4063be2a30f0a697de9a22be0d99126c5 (66). D6 localization receipt 44db90926f02abe572722476a2cbf83b22feade3, blob 06b9a61bc872ef3e85ee12de02ff184a02785492. D1 historical native role geometry deficiency 0/192, routed swap closer 20/192, output both correct 0/192; different model weights, not D4. D4 H-L/H-J FAIL_SCOPED; D5 final role-order pair correctness 0/192 per regime on exact Local TRAIN, despite final L global role gradient alignment. D5 outer terminal limitations preserved. LC01 typed roles and learned B306 competence on its own finite contract do not imply sufficiency of canonical substitution into MI01 (D1 negative); G2 native single scalar substitution negative. No new intervention.

## 2. Exact roster, pins, and minimal coverage

Machine-1 diagnostics/ICC_F5_DL01_D4_V01; exact acquisition.json SHA-256 542c64b6fa21dfcc7b3e4dec7060934c3e7884af1631a377ddb06e8255316d0a, L.train.json e6bf3d2608a7fa28e0baf9b1fdaac62baf522220a06a6d5e4f04d497850ef20b. Current design read both to EOF, verified 512 unique prompts each length20, swap tokens at positions16/17 (zero-based), fixed all other tokens; 256 unordered pairs, no missing counterpart; stored labels yield operator counts below. Future implementation must verify full independent semantic/label oracle using existing mi01/verifier.py, not simply trust labels. Model SHA-256 bc2b8f7002b7965c42b679a2a7432dfb20b670d1fb28ca3a27c0c3a83fb6ac23; verifier cc810b7e0c45b5cc67ee1ec357fb642f57ba839f2876ab000d64dfe654601259. GitHub source blob d2c6fe57c57f53fc87b99a99d50b0b755b2d3c1b for model.

| Model | Exact final weight SHA-256 | Historical TRAIN panel SHA-256 |
|---|---|---|
| L113 | 1c1583a47a0c2e83e16adeb9cb1ca4208cc139964eb6eb4c0d71f03509fb14ef | 91f37ea8ae36e8fa752e902bc1f01d31abd2c1767017f1d52ee791a0b3715865 |
| L227 | 448029c9a77c3fe81cd190a584ed6c33f28366c5da69e3c8f0d13bcd770a6e26 | df87224b7e29e3cd5794c8d6bee446831fe2065b60f7a71bfb425566f9048704 |
| L349 | d3835c59c0b1de75671057807e4d3acd8fca19b9c973328995054386539f1d70 | b27d202dfdaadc700fd8418f72bb8534fbd756fb37529076637d3d2a82343b4a |
| M113 | 23396f0cc9cc856f4f7e2223f795951015cbbd01b2bce4e9e9f8208f35b22130 | a9d61349ebe6dddc5c84043492de0d2a45256bff7c2affaaf1279aac2f26a5b3 |
| M227 | 654e3af57bdf5c8d88b2393e50f13c2b5f80692edd131cac3ea8b17c57d8c6ae | 51ae1bcaa96627650799dab513673d2705fbed7bbdcb9ec5f3eec7a3cd8ca689 |
| M349 | 58e65a7604eb810174414890baf194e1ed9f3030fdcf168695cffe47c68fcd43 | 74c408a86d998d23b77e0bc7d34b4461194133cb726dd1e22057fa30514944d6 |

Read 512 prompts in historical ordinal order per model, first bit only. No TEST, no midpoint/initial, no fresh roster. 64 pairs/operator/model: AND 0 changing/64 invariant; XOR 0/64; implication 32/32; reverse implication 32/32. Changed pairs oriented by oracle y1-y0; invariant pairs oriented by ascending token role at first endpoint. Compare geometry symmetrically. Stratify by q_truth, equal/unequal truth values of selected operands, semantic unordered role pair and serialization; do not pool controls across operator without reporting strata. Q2/Q3 equal-value invariant controls and Q0/Q1 unequal-value invariant controls are important. Same prompt occurs once; reuse trace endpoints in all pair metrics. No independently sampled/IID claim, no fitting or TEST tuning.

## 3. Readout with existing kernels

Reuse model.restore, model.advance (20 raw prompt tokens, no answer-token exposure), model.head("B",w,h) once at final prompt boundary; head returns existing cell cache (x,q,l,r,S,rho,f,c,pre,a). Retain h (16), x/q/l/r (16), rho (4), f=(u,v,q) (6), pre (32), a (32), z0/z1/zEOS (3), model-level S (4x4) and existing immutable M,V,b,d,P_h. c derived from l/r, margin m=z1-z0 derived, no redundant model call. Store semantic key and oracle outside model inputs. No new model layer, no gradient, no probe, no artificial swapped latent vector fed to head/cell, no hybrid evaluation. Optional algebraic projection difference P_h Delta h and softmax gauge-centering are deterministic arithmetic on saved endpoints/weights, not model calls; use only for boundary localization. Record row ordinals, hashes, raw FP64 values; all summaries reproducible from traces and immutable weights.

## 4. Exact decomposition

For pair endpoints 0,1, Delta=1-0, bar=arithmetic mean. For changed pairs orient by y=1 minus y=0; for invariant use canonical role order. S fixed per model. rho=Sx; Delta rho=S Delta x.
Delta u = (Delta l)^T rho_bar + l_bar^T Delta rho.
Delta v = (Delta r)^T rho_bar + r_bar^T Delta rho.
Let d_uv=(Delta u,Delta v)=d_role+d_value, where d_role comprises first terms and d_value second. These are exact product identities, not counterfactual interventions or unique causal mediation.
Compute u-v=(l-r)^T rho; bound |u-v| <= (max rho-min rho)*||l-r||_1/2, retain raw norm of l-r, rho range and realized slot separation. Compare c1 to c0 and swap(c0), and (u1,v1) to (u0,v0) and swap(u0,v0). Since swap is an isometry, distance comparison independent of pair orientation. Report strict closer/same/farther, ties within numerical tolerance separately; canonical unique argmax roles both endpoints as descriptive check only. Projected x/q may change despite fixed oracle x/q. Record canonical operator consistency descriptively, no assumption of canonical latent identity.

Let t=pre=Mf+b, a=ReLU(t), gamma=V1-V0. D_j=(a1_j-a0_j)/(t1_j-t0_j) when denominator nonzero, 0 otherwise. K=gamma^T diag(D) M (length6). Delta m=K Delta f. No finite differences or new backward calls. Define K_uv first two coordinates, K_q remaining four. Exact realized decomposition:
C_role=K_uv d_role; C_value=K_uv d_value; C_q=K_q Delta q; Delta m=C_role+C_value+C_q.
Also K_s=K_u+K_v, K_a=K_u-K_v, Delta s=(Delta u+Delta v)/2, Delta a_slot=(Delta u-Delta v)/2; Delta m=K_s Delta s+K_a Delta a_slot+C_q. This separates common versus antisymmetric slot variation. K depends on the actual endpoint pair, not a global Jacobian or attribution of causal effect. Signed contributions can cancel. Retain K, D, active-mask changes and raw magnitudes, signed sum and absolute-sum; no ratio when denominator numerically zero. Do not compare raw norms across unlike spaces as a causal attenuation ratio.
m_even=(m_plus+m_minus)/2, m_odd=(m_plus-m_minus)/2; paired binary success iff m_odd>|m_even|. Slack=m_odd-|m_even|. Distinguish wrong direction m_odd<=0, positive but inadequate magnitude, and success. Invariance controls: compare unique binary prediction and oracle correctness at both endpoints; nonzero margin difference not itself an invariance failure.

## 5. Prespecified interpretation, not a new competence gate

T01 recurrent: measure Delta h, exact equality and numeric near-equality separately; h difference rules out literal invariance on those pairs only, not establishes semantic encoding. If exact identical h but opposite oracle, deterministic native downstream cannot separate.
T02 projection: Delta x/q/l/r, role-slot swap-closer vs unchanged, unique canonical argmax, compare P_h Delta h groupwise if needed. Distinguish response with poor explicit slot geometry from complete interface collision. Noncanonical coadapted encodings not excluded.
T03 routing: measure d_role/d_value, slot separation, rho range, bound, swap geometry; if role term near zero with nonzero role change, realized role transmission weak/orthogonal/cancelled on that pair. Separate value-term cancellation, q bypass, and complete f collision. Do not treat u=v alone as proof that actual pair has identical f.
T04 computation: K, exact signed contributions, output direction/slack. If distinct f but wrong/insufficient output, realized readout fails on observed pair; report whether role contribution suppressed, opposed, cancelled by other terms, or unable to overcome common margin. No claim that a different representation or trained cell could/could not solve task.
All hypotheses may coexist across pairs and models; report raw values/counts by seed/regime/stratum, not forced unique culprit. Use FP64 tolerance atol=rtol=2e-12 for arithmetic parity and historical logits; for descriptive distance ties use abs(a-b)<=2e-12+2e-12*max(abs(a),abs(b)); exact equality separately, raw signs and strict binary correctness preserve original oracle no epsilon reclassification. No posthoc effect-size threshold, no IID significance test, no model selection. If no structural collision or clear contribution pattern, root mechanism UNRESOLVED. The procedure localizes realized flow, not information sufficiency of arbitrary learned decoder. Further causal discrimination would require separate design/admission if warranted, not part of V01.

## 6. Accounting and QA design

Six models * 512 = 3072 first-step prompt rows; 20 transitions each = 61440 recurrent transitions, 3072 head rows; 48 batches of 64 rows, 960 advance batch calls and 48 head batch calls. 1536 pair analyses (384 changing, 1152 invariant) computed offline from saved traces. 0 backward, 0 optimizer, 0 TEST, 0 new parameter sets, 0 retries. No second model invocation for parity. Verify stored first-target logits vs historical teacher and free first logits at matching ordinal (atol/rtol 2e-12, require same unique argmax/tie status or invalidate); 6x512 pairs of references. Historical logits verify exact frozen behavior but do not alone prove all intermediates; verify cache shapes, finite values, simplex sums, routing/activation/margin arithmetic and decompositions from stored traces, source/checkpoint/roster/panel hashes before and after, byte-identical weights. Synthetic non-scientific arithmetic fixture for decomposition and zero/activation-switch cases, not full MI01 qualification rerun. Retain failed evidence, fail closed on mismatched roster, source, numeric parity, count or custody. Separate scientific correctness from technical errors. Proposed future one-shot resource ceiling 180s wall (150s inner +30s terminal reserve), sampled 4 OS threads, BLAS1, RSS2GiB, evidence16MiB; not measured or admitted in this turn. Exact launcher binding and qualification pending. No Research Adapter.

## 7. Scope settlement

DESIGN_ONLY. Preserve all 66 lineage records, CP88 D6 scientific finding and D5 closure. No lineage addition for proposed design. No code/model modification, no new model calls, no implementation or execution authorized. Next sole proposal: ICC_F5_DL01_D6_ROLE_ORDER_BOUNDARY_TRACE_MINIMAL_IMPLEMENTATION. Reuse existing kernels and retain exact endpoints only; no further experiment unless admitted.
