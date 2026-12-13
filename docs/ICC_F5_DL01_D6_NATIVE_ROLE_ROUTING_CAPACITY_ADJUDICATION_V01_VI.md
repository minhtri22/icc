# ICC F5 DL01 D6 — Phân xử năng lực routing vai trò native V01

Operation ICC_F5_DL01_D6_NATIVE_ROLE_ROUTING_CAPACITY_ADJUDICATION. Parent CP99. 2026-12-14 ICT. READ_ONLY, Author scoped algebraic adjudication; no distinct reviewer attestation, no model calls, no weight or rule changes.

## Binding and methods
CP99 canonical lineage 69 IDs, blob d85fef6d1911d309d51a16323dbc0deb843ee5a4. D6 acceptance d9a0a0ee57e6b4f27804c4b1ee86e58eed55c521. Direct Ordinary Native Core readback terminal SHA-256 b552c8332799ac56ab1a79ad4e9c26b252b3dd8bcf28d1d959285784bf688405 and six exact D6 trace files (9,645,603 bytes, contiguous 120000-byte chunks to EOF, each reported SHA-256 matches terminal). No new model invocation or synthetic inputs fed to model. Read-only JavaScript arithmetic on stored matrices, endpoint vectors and existing secants K. Each model 512 endpoints and 256 pairs: 128 endpoints of 64 changing pairs and 384 endpoints of 192 invariant pairs. All 3072 rho, slot gap and upper-bound identities checked at absolute/relative tolerance 2e-12 (inequalities absolute tolerance 2e-12); all 1536 stored common/antisymmetric products verified. Six row-stochastic matrices checked; six exact maxima checked via 16 cube vertices each, 96 algebraic evaluations of Sx, not native model calls. No independent full-file digest implementation; readback digests supplied by Core and prior outer wrapper verification.

## Analytical capacity and utilization
osc(x)=max(x)-min(x). Delta=delta(S)=max_ij TV(S_i,S_j)=max_ij ||S_i-S_j||_1/2. For any row-stochastic S, osc(Sx)<=Delta osc(x), and max_{x in [0,1]^4} osc(Sx)=Delta, achieved by choosing a Boolean vertex according to positive entries of a maximizing row difference (cube is a relaxation of reachable encoder states). Delta is contrast capacity, not task sufficiency. Let X=osc(x), R=osc(rho), T=TV(l,r), G=|u-v|, B=R*T. Exact upper chain G<=B<=R<=Delta*X<=Delta<=1. For fixed rho, unrestricted simplex slots can attain R at opposing extrema; with fixed TV T the bound B is attainable over unrestricted role distributions. Neither asserts reachability through trained projection. Define U_R=R/(Delta X), U_role=G/R, A=G/B; G=Delta X * U_R * T * A, when denominators nonzero. All denominators nonzero on all 3072 endpoints. Means below are means of per-endpoint ratios, not ratios of means or causal attribution. No arbitrary sufficiency threshold. Compare changing and invariant groups separately; operator strata composition differs, so controls descriptive only.

| Model | Delta | min row TV | max row TV | mean X | mean R | mean T | mean G | mean B | mean U_R | mean U_role | mean A |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| L113 |.128647434|.010565931|.128647434|.033794983|.000840584|.942435080|.000138782|.000793373|.190504060|.154532212|.163796459|
| L227 |.092345678|.029870271|.092345678|.167617162|.005138438|.504561777|.001046394|.002585682|.333428218|.202729980|.397302396|
| L349 |.084951891|.023520754|.084951891|.138578802|.006930608|.434519795|.002564143|.003000438|.590414971|.371021346|.854548662|
| M113 |.389288547|.133204268|.389288547|.160226268|.033950491|.023745561|.000587652|.000816833|.545447392|.017058838|.707264991|
| M227 |.198414998|.007225456|.198414998|.296869707|.023323925|.119530151|.002332746|.002865461|.413692627|.095057620|.768791465|
| M349 |.476945727|.119690383|.476945727|.423949791|.185768518|.833526308|.142732266|.151858789|.925151154|.785612752|.939577303|

Table on oracle-changing endpoints. All three M Delta greater than all three L. L113 combines low X and low U_R and poor alignment A despite large T; L227 lower Delta, middling T and A; L349 uses most TV-conditioned bound A but absolute R small. M113 has higher Delta and R, T only .02375, and U_role .01706; M227 T .11953 and U_role .09506. M349 retains substantial R and G, with high U_R and A, but no correct role pair, no routed swap closer and no sign reversal of u-v (the last follows from strictly nonzero gaps and swap distance geometry). Nonzero routing capacity not sufficient for competence; no claim that a particular Delta threshold is necessary.

Invariant controls (384 endpoints/model):
| Model | mean X | mean R | mean T | mean G | mean U_R | mean U_role | mean A |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| L113 |.045361524|.003289456|.934957146|.001112623|.524748337|.288183869|.308978698|
| L227 |.140703431|.007093403|.511982251|.002051449|.567406909|.244125153|.439259037|
| L349 |.089038835|.003970656|.686706661|.001995813|.504331675|.582973788|.849894906|
| M113 |.209433901|.057628700|.081395333|.005386287|.671098212|.072995230|.829913529|
| M227 |.367858217|.033177655|.178276847|.005898917|.458134586|.158372012|.833385287|
| M349 |.310927405|.128536485|.731788774|.094375268|.840741681|.687915283|.931056953|

## Secant utilization of antisymmetric slot

K_s=K_u+K_v, K_a=K_u-K_v. C_s=K_s Delta s and C_a=K_a Delta a. K is exact finite secant on actual pair, not a global Jacobian or derivative of alternate input. Mean absolute quantities on 64 changing pairs/model:
| Model | abs K_s | abs K_a | abs Delta s | abs Delta a | count abs K_a>abs K_s /64 |
|---|---:|---:|---:|---:|---:|
| L113 |.112847978|.305579656|.003805321|.000059729|64|
| L227 |.284257485|1.155551078|.028485139|.000232440|64|
| L349 |.273889866|.288540410|.008889533|.000042002|64|
| M113 |.192821591|.019125868|.019968107|.000098660|0|
| M227 |1.792856151|.067928479|.049390007|.000848977|0|
| M349 |1.333974158|1.205611864|.107989095|.014790615|0|

L all 192 changing pairs abs K_a>abs K_s; all M 192 abs K_a<abs K_s (verified strict min/max ranges disjoint per M for M227 and M349; M113 max Ka .02919 exceeds min Ks .02172 across different pairs, so comparison count 0 means <= per pair, not strict < unless equality explicitly tested; use <= for all M). For L common contribution dominance therefore not explained by smaller absolute antisymmetric secant coefficient; mean absolute Delta a very small relative to mean absolute Delta s. M113/M227 both weak role differentiation and mean abs K_a substantially below mean abs K_s. M349 mean abs K_a comparable to K_s, yet no correct role pair; separation of slots does not imply order-dependent swap. M349 no exact gap zero and all 64 routed swap farther, so gap sign does not reverse (swap distance squared difference = 2*(u1-v1)*(u0-v0)). This is an algebraic implication of qualified D6 geometry and rechecked gaps, not separate intervention. Invariant controls mean abs K_s/K_a/Delta s/Delta a: L113 .412620/.153693/.00695533/.000105177; L227 .206407/1.219547/.01981157/.000241450; L349 .313445/.414566/.00363209/.000023290; M113 1.255967/.105869/.01366585/.000785017; M227 2.196376/.728886/.06018353/.000646583; M349 1.701474/1.395019/.06771757/.01234721. No causal conclusion.

## Scientific knowledge
DL01-D6-K05 PASS_SCOPED: exact row-stochastic contrast capacities positive in 6/6, Joint range .198415-.476946 above Local range .084952-.128647, exact cube maximum verified. All 3072 native endpoints satisfy G<=R*T<=R<=Delta*X; separates intrinsic contrast limit and realized utilization. No task capacity or reachable input guarantee.
DL01-D6-K06 PASS_SCOPED: on changed endpoints M113 mean TV(l,r)=.023746 and M227=.119530 despite larger Delta than all L; mean G/R=.017059 and .095058 respectively. M349 mean U_R=.925151, A=.939577, G/R=.785613 yet 0/64 correct and 0/64 routed swap closer. Thus large realized static slot gap and high conditional utilization do not establish order-sensitive competence. L113 high T=.942435 but small A=.163796 and R=.000841; L349 high A=.854549 but small R=.006931. Distinct realized limitations, not causal identification.
DL01-D6-K07 PASS_SCOPED: abs K_a>abs K_s on all 192 Local changing pairs and on 0/192 Joint. Local common-dominant output not due to lower absolute antisymmetric coefficient on these secants; small realized Delta a is directly observed. Joint M113/M227 mean abs K_a .019126/.067928 versus abs K_s .192822/1.792856; M349 1.205612 versus 1.333974. No unique causal bottleneck, no global sensitivity claim.
D5-K05 remains UNRESOLVED: whether recurrent semantics, role projection learning, routing learning or optimizer dynamics cause failures. No architecture/learning change.
Proposed next only: ICC_F5_DL01_D6_ROLE_ORDER_SIGN_CONSISTENCY_ADJUDICATION — use retained endpoints and oracle-selected truth values to compare signed u-v with true ordered operand contrast, distinguish persistent slot preference from correct sign/order encoding; no new model calls or intervention. Preserve 69 previous entries, append three observations, F5 OPEN. 
