# ICC F5 DL01 D6 — Định vị độ nhạy chức năng theo thứ tự vai trò V01

Operation ICC_F5_DL01_D6_ROLE_ORDER_FUNCTIONAL_SENSITIVITY_LOCALIZATION; 2026-12-13 ICT; Parent CP87. READ_ONLY, Author analytical/retrospective localization. Zero new model calls, zero forward/backward, no training, no parameter/architecture/learning rule changes.

## 1. Binding and inherited evidence
Canonical prior 6455c7a47c5d4f0a4f7c475afd70530d43aefa45; 65 lineage IDs.
Read exact mi01/model.py blob d2c6fe57c57f53fc87b99a99d50b0b755b2d3c1b, lc01/model.py blob 2fdc6e5f7f7dda708d6ee16103f012c18080d01f, mi01/verifier.py blob 3961535c0d8b3c2530abcfa9cf1d8decca0b92fa. D1 frozen diagnostic source commit bd773874b1aedc1ff562fe6bbaac057019771e3c confirms native panel schema. D1 accepted receipt blob aad4b67a870c862f414edd7fbb2fa4a5004cc68e; G2 receipt eead1841bcc7f49798253f2a29be1a1905f81acf; D4 receipt 95a3b943c2a72b2d06cbb996a7a242ec7028588f; D5 receipt 19aac46a906da04fb5d2a8bfbd1d1418ed99e4ac.
LC01 supplied distinct typed roles, B306 cell learned routing and function on its contract; MI01-B1155 learns all typed latent groups from tokens, uses same B cell algebra, no direct role shortcut. LC01 operator mapping differs (no XOR); LC01 competence does not establish MI01 competence. D1 typed and exact operands substitutions FAIL on older MI01 A/B; G2 native single-coordinate intervention 4/384 pairs, context substitution descriptive benefit but no unique cause; D4 both acquisition regimes FAIL; D5 final role-order pairs 0/192 per regime despite positive final Local role-order alignment. D1/G2 older MI01 checkpoint seals differ from D4/D5; no transfer of numerical findings as identity.

## 2. Analytical conditions (B arm only)
Let S=row-softmax(R), rho=Sx, u=l^T rho, v=r^T rho, f=(u,v,q), gamma=V[1]-V[0], delta=d[1]-d[0], m(f)=gamma^T ReLU(Mf+b)+delta. u-v=(l-r)^T Sx. Within this intended routing pathway, u!=v requires l!=r, nonconstant rho, nonzero projection of role difference on rho; these are not requirements that every possible role-sensitive output must use canonical l/r. Since l,r each sum to one, |u-v| <= (max(rho)-min(rho))*||l-r||_1/2. No lower bound from norm alone. Uniform/equal role distributions or constant rho collapse the antisymmetric routed component. MI01 can instead encode role-dependent changes in x or q; canonical slot interpretation is not guaranteed.

For actual matched pair 0,1, fixed token semantics x_truth/q_truth does not imply projected x,q fixed. Define Delta=state1-state0, overbar=(state1+state0)/2, a=l-r. Exact product identity Delta(u-v)=Delta(a)^T S x_bar + a_bar^T S Delta(x). Likewise Delta u and Delta v split role and value terms; no new evaluation needed to derive. With ideal swap l'=r,r'=l,x'=x,q'=q, f'=(v,u,q). If f'=f (including when u=v in ideal swap), binary output cannot differ in B. For actual native pair f differs potentially via q and x, so role collapse does not imply full f collapse. For A the extra C[l,r] path changes necessary condition; don't apply B-only condition to A.

Exact secant: define D diagonal with D_j=(ReLU(t1_j)-ReLU(t0_j))/(t1_j-t0_j) if denominator nonzero, otherwise 0; t_i=M f_i+b. 0<=D_j<=1. Delta m=gamma^T D M Delta f, |Delta m|<=||gamma||_2 ||M||_2 ||Delta f||_2. Nonzero Delta f alone insufficient. Orient endpoints by oracle y=1 and y=0. Pair binary correctness iff m_plus>0 and m_minus<0; equivalently (m_plus-m_minus)/2 > |(m_plus+m_minus)/2|. Positive contrast alone or nonzero parameter gradient does not imply pair correctness. Even/odd decomposition separates common bias from signed functional discrimination; no trained weights changed or estimated here.

## 3. Read-only D1 native trace analysis
Ordinary Native Core task_read_file, first 600000 bytes of each B native panel, contiguous offset chunks; exact remote reported file SHA-256 matched G2 historical_reads: B113 c5e7917fb13c1e0c09a63bad61781139834119f479d5135699913c0bda7a1014; B227 372ed57cc2621f412967ce3742442953cb491dc4cd3ed00fc629863ea03fbc34; B349 84723eb4fe1dbfd0e43618ee821a6b565b7c5b39ddac842aca29a840d0f3602d. Each prefix includes complete 512 TRAIN rows and first TEST boundary; parsed TRAIN only, no TEST analysis, no full panel reread/independent hash recomputation. Verified 512 unique semantic+serialization keys, contiguous TRAIN ordinal, exact oracle from [0001,0110,1101,1011], vector dimensions and c=(l,r). Construct unordered pairs by swapping i,j, fixed semantic q,x and serialization, 256 pairs per seed: 64 oracle-changing (q2/3 unequal operands), 192 oracle-invariant. No fitting/probe/model call. Distances L2; canonical argmax diagnostic (not a necessary condition for arbitrary coadapted coordinates). Role swap-closer criterion ||c'-swap(c)||_2 < ||c'-c||_2; no tuning threshold. Compare u,v similarly. C orientation i<j; signed contrast m(y1)-m(y0).

| Oracle-changing pairs /64 each | B113 | B227 | B349 |
|---|---:|---:|---:|
| Both binary correct |0|0|0|
| Opposite margin signs |0|0|0|
| Positive oracle-signed margin difference |33|31|32|
| Canonical role argmax at both endpoints |0|0|0|
| Role vector closer to swapped than unchanged |0|0|0|
| Routed pair closer to swapped than unchanged |1|12|7|
| Mean norm Delta h |0.716179|0.585928|1.408671|
| Mean norm Delta x |0.070014|0.071079|0.204122|
| Mean norm Delta q |0.100066|0.035956|0.075884|
| Mean norm Delta c |0.012266|0.107215|0.312026|
| Mean norm c'-swap(c) |0.032741|0.508272|0.893028|
| Mean norm l-r across endpoints |0.021494|0.351130|0.582358|
| Mean norm Delta f |0.113366|0.037531|0.145289|
| Mean norm Delta(u,v) |0.048378|0.008266|0.121444|
| Mean absolute u-v across endpoints |0.000211678|0.002693500|0.041375724|
| Mean absolute Delta margin |0.072802|0.099704|0.382733|
| Mean signed margin difference |0.002032|0.020543|-0.000525|

Oracle-invariant controls /192 per seed: both binary correct 143,133,144; opposite signs 11,30,11; role swap-closer 13,0,0; routed swap-closer 16,16,7; mean absolute margin difference .238531,.239795,.480396. Controls aggregate differing operator strata; not a matched estimate of causal sensitivity relative to changed pairs.

Result: recurrent and projected states vary on role swap; no evidence of literal exact representation collapse across all pairs. Native projected roles fail the specific swap-closer geometry on all 192 oracle-changing pairs; native cell input changes but 0/192 output sign reversals; positive margin differences 96/192. The slot asymmetry and projection-to-cell routing are plausible bottlenecks; variation in q and x is also present. Not proof that h contains no role information, that no alternative encoding exists, or that downstream cell alone is causally insufficient. Historical B models not D4. Prior G2 and D1 interventions do not resolve order-specific causality.

## 4. Disposition and next
Analytical B routing/paired margin conditions established; direct native role geometry deficiency observed scoped on the three older MI01-B D1 TRAIN panels. D4/D5 representation-vs-use causal diagnosis UNRESOLVED. D5 raw gradients are aggregated parameter vectors, D4 panels save output logits, not intermediate activation traces. No numerical internal localization of D4/D5 from these sources. Preserve 65 prior entries; new bounded scientific observations only if canonically appended, not duplicate unresolved claim D5-K05. Next proposal only: role-order boundary trace design on exact D4 final frozen checkpoints, with existing role-changing and oracle-invariant controls; minimal readout h,x,q,l,r,rho,u,v,f,m and exact secant decomposition. No model calls until separately admitted; no intervention, no new rule, no TRAIN/TEST, no architecture change. F5 OPEN.
