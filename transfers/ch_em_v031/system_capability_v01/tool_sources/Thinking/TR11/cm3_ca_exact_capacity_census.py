import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
from fractions import Fraction as F
import math,hashlib,json,sys,itertools,platform
import numpy as np
base=Path('_evidents/reflection_e2_thinking_cm0'); pub=base/'cm3_ca_mathematical_design_publication_20261203'; ir=base/'cm3_frozen_head_exact_information_bound_closeout_20261203'; O=base/'cm3_opening_custody_20261202'; C=base/'cm1_single_execution_20261202'; out=base/'cm3_ca_exact_capacity_census_20261203'
def ck(v,m):
 if not v:raise ValueError(m)
def J(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def H(b):return hashlib.sha256(b).hexdigest()
review=J(ir/'CM3_FROZEN_HEAD_DISTINCT_REVIEW_20261203.json')
pins={}
def pin(p,h):pins[str(Path(p).resolve())]=h
pin(ir/'CM3_FROZEN_HEAD_DISTINCT_REVIEW_20261203.json','b5b2b72ef57b365efd9e40b5e7ecdc5416f3d053e6f8c39c4bfee73f3833ec9e')
pin(pub/'SHA256SUMS.txt','951e2da6cff5104c14138365cb1f89faa6275598a4650b7b48d7bbc0ab2e7570')
for l in (pub/'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines():
 h,n=l.split('  ',1);pin(pub/n,h)
for n,r in review['verified_source_pins'].items():pin(n,r['sha256'])
for r in review['artifact_sha256'].values():pin(r['path'],r['sha256'])
for n,h in J(pub/'CM3_CA_DESIGN_PUBLICATION_RECEIPT.json')['parent_pins'].items():pin(base/n,h)
pin(ir/'SHA256SUMS.txt','53b02887471af9ea0f5ffb6322cf1d217176e4e2f21fb748e63a896d9edb711d')
for l in (ir/'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines():
 h,n=l.split('  ',1);pin(ir/n,h)
weights=Path('_evidents/reflection_e2_safe_weight_only_recovery_20261130/E2_step5243_tensor_only.npz')
pin(weights,'e11b182b9414788cd425064d815be313a0be3cf6fbaf3ccd96125968490da0dc')
def verify():
 r={}
 for n,h in pins.items():
  p=Path(n);actual=sha(p);ck(actual==h,'pin '+n);r[n]={'sha256':actual,'bytes':p.stat().st_size}
 return r
pre=verify()
ck(review['disposition']=='PASS_SCOPED_I_R' and review['recomputation']['summary']['numeric_unique_heads']==80,'accepted uniqueness')
roster=J(O/'CM3_ROSTER.json');rows=roster['rows'];families=roster['families'];med=J(C/'mediation.json');plan=J(base/'CM0_PLAN.json');schedule=J(Path('_evidents/ctfb_v02_single_execution_20261201/schedule.json'))
ck(len(rows)==80 and len(families)==10 and rows==med['rows']==plan['rows'],'roster')
ck({(r['family'],r['g'],r['q'],r['o']) for r in rows}==set(itertools.product(families,range(2),range(2),range(2))),'factorial')
Z=[];row_binding=[]
for i,r in enumerate(rows):
 z=tuple(r['fixed_color_ids']);g,q,o=r['g'],r['q'],r['o'];hist=schedule[r['index']]
 ck(len(z)==2 and z[0]!=z[1] and r['ids'][4]==z[g^o] and r['ids'][10]==z[1^(g^o)],'candidate')
 ck(hist['split']=='EVAL' and all(hist[k]==r[k] for k in ('family','g','q','arm','ids','bounds','names','colors','object','assigned','gold','other')),'schedule')
 ck(r['gold']==r['colors'][(g+q)%2] and r['bounds']==[12,-1,13,17],'target/boundary')
 ck(med['keys'][med['native_key_indices'][i]]==[r['index'],r['index'],r['ids'][13:18]],'native key')
 Z.append(z);row_binding.append({'ordinal':i,'index':r['index'],'family':r['family'],'g':g,'q':q,'o':o,'Z':list(z),'T':(-1)**(g+q),'Y':z[(g+q)%2]})
ck(len(set(med['native_key_indices']))==80,'key uniqueness')
pairs=sorted(set(Z));tokens=sorted(set(t for z in Z for t in z));ck(len(pairs)==7 and len(tokens)==6,'candidate set')
ck(len({frozenset(z) for z in pairs})==7,'orientation')
for f in families:ck(len({Z[i] for i,r in enumerate(rows) if r['family']==f})==1,'family orientation')
with np.load(C/'evidence.npz',allow_pickle=False) as a:
 H0=a['native_suffix_heads'];ck(H0.shape==(80,5,318) and H0.dtype==np.float32 and np.isfinite(H0).all(),'HEAD')
 head=H0[:,4,:].copy(order='C')
headhash=H(head.astype('<f4',copy=False).tobytes());ck(headhash=='0d2365410351fba91539e92b19ddae4d0469e3f272287f82cb90984b9bcb33a6','HEAD hash')
with np.load(weights,allow_pickle=False) as a:
 E=a['emb.weight'];ck(E.shape==(3398,318) and E.dtype==np.float32 and np.isfinite(E).all(),'embedding')
ehash=H(E.astype('<f4',copy=False).tobytes());ck(ehash=='977b578ca39d1b0c6a0bfdd0f14999a139face036c91b3300fbeed7704f80afc','embedding hash')
# Scale exact stored FP32 by 2^149: integer, including subnormal values. Exact subtraction before any rounding.
scale=1<<149
def integer(x):
 n,d=float(x).as_integer_ratio();ck(scale%d==0,'dyadic');return n*(scale//d)
X=[[integer(v) for v in h]+[scale] for h in head]
EI={t:[integer(v) for v in E[t]] for t in tokens}
W=[[a-b for a,b in zip(EI[z[0]],EI[z[1]])] for z in pairs]
nonzero=[any(r) for r in W]
pairidx=[pairs.index(z) for z in Z]
def prime(p):return p>1 and all(p%d for d in range(2,math.isqrt(p)+1))
def modrank(A,p):
 ck(prime(p),'prime')
 a=np.array([[int(v%p) for v in r] for r in A],dtype=np.int64);m,n=a.shape;order=list(range(m));cols=[];det=1
 for j in range(n):
  k=len(cols)
  if k==m:break
  nz=np.flatnonzero(a[k:,j])
  if not len(nz):continue
  q=k+int(nz[0])
  if q!=k:a[[q,k]]=a[[k,q]];order[q],order[k]=order[k],order[q]
  v=int(a[k,j]);det=det*v%p
  a[k,j:]=(a[k,j:]*pow(v,-1,p))%p
  if k+1<m:a[k+1:,j:]=(a[k+1:,j:]-a[k+1:,j,None]*a[k,j:])%p
  cols.append(j)
 r=len(cols);ids=order[:r]
 # Recompute determinant of selected original square minor, with independent elimination.
 b=[[int(A[i][j]%p) for j in cols] for i in ids];d=1
 for j in range(r):
  q=next(i for i in range(j,r) if b[i][j])
  if q!=j:b[j],b[q]=b[q],b[j];d=-d
  v=b[j][j];d=d*v%p;iv=pow(v,-1,p)
  for i in range(j+1,r):
   f=b[i][j]*iv%p
   for k in range(j,r):b[i][k]=(b[i][k]-f*b[j][k])%p
 ck(d%p!=0 and d%p==det,'minor determinant')
 return {'prime':p,'rank_lower':r,'rows':ids,'columns':cols,'determinant_mod_prime':d%p}
def coeff(A,cert):
 # Express all rows as exact combinations of selected rows, using inverse of selected square minor.
 ids=cert['rows'];cols=cert['columns'];r=len(ids);n=len(A[0]);B=[A[i] for i in ids]
 if r==0:return ([[] for _ in A] if all(not any(a) for a in A) else None)
 aug=[[F(B[i][j]) for j in cols]+[F(i==k) for k in range(r)] for i in range(r)]
 for j in range(r):
  q=next(i for i in range(j,r) if aug[i][j]);aug[j],aug[q]=aug[q],aug[j];v=aug[j][j];aug[j]=[a/v for a in aug[j]]
  for i in range(r):
   if i!=j and aug[i][j]:
    f=aug[i][j];aug[i]=[a-f*b for a,b in zip(aug[i],aug[j])]
 inv=[a[r:] for a in aug];cs=[]
 for i,a in enumerate(A):
  if i in ids: c=[F(i==k) for k in ids]
  else:c=[sum((F(a[cols[j]])*inv[j][k] for j in range(r)),F(0)) for k in range(r)]
  den=math.lcm(*(v.denominator for v in c));ints=[int(v*den) for v in c]
  if any(sum(ints[k]*B[k][j] for k in range(r))!=a[j]*den for j in range(n)):return None
  cs.append(c)
 return cs
def certify(A,upper=None,need_basis=False):
 m,n=len(A),len(A[0]);upper=min(m,n) if upper is None else min(m,n,upper)
 best=None;attempts=[]
 for p in (65521,1000003,1000033):
  c=modrank(A,p);attempts.append(c)
  if best is None or c['rank_lower']>best['rank_lower']:best=c
  if best['rank_lower']==upper:break
 r=best['rank_lower'];cs=None
 if need_basis or r<upper:cs=coeff(A,best)
 exact=r if r==upper or cs is not None else None
 result={'shape':[m,n],'exact_rank':exact,'lower_certificate':best,'upper_bound':upper if cs is None else r,'upper_method':'exact row factorization' if cs is not None else ('dimension/structural bound' if r==upper else 'unresolved'),'attempts':attempts}
 if cs is not None:result['row_coefficients']=[[str(v) for v in c] for c in cs]
 if exact is not None:result['column_nullity']=n-exact;result['left_nullity']=m-exact
 return result,cs
xc,_=certify(X);wc,cw=certify(W,upper=5,need_basis=True)
ck(wc['exact_rank'] is not None and cw is not None,'W rank unresolved')
k=wc['exact_rank'];ck(k>0,'zero candidate span')
# Exact C_W uses rational row coefficients; integer-clear all denominators uniformly.
den=math.lcm(*(v.denominator for c in cw for v in c));CI=[[int(v*den) for v in c] for c in cw]
Mred=[[x*c for x in X[i] for c in CI[pairidx[i]]] for i in range(80)]
mc,_=certify(Mred);rM=mc['exact_rank'];ck(rM is not None and xc['exact_rank'] is not None,'rank unresolved')
ck(not (xc['exact_rank']==80 and all(nonzero)) or rM==80,'theorem crosscheck')
# Numerical diagnostics only. Original frozen coordinates FP64, exact differences rounded once by integer->FP64 scaling.
xf=np.column_stack((head.astype(np.float64),np.ones(80)))
wf=np.array([[float(F(v,scale)) for v in a] for a in W],dtype=np.float64)
Q,_=np.linalg.qr(wf[wc['lower_certificate']['rows']].T,mode='reduced')
wq=wf@Q
mf=np.einsum('ij,ik->ijk',xf,wq[pairidx]).reshape(80,319*k)
def spectrum(a):
 s=np.linalg.svd(a,compute_uv=False);tau=max(a.shape)*np.finfo(np.float64).eps*float(s[0]);rr=int(np.sum(s>tau))
 return {'shape':list(a.shape),'singular_values':s.tolist(),'tolerance':tau,'numerical_rank':rr,'sigma_max':float(s[0]),'sigma_min':float(s[-1]),'condition_nonzero_numerical':float(s[0]/s[rr-1]) if rr else None}
numerical={'X':spectrum(xf),'W':spectrum(wf),'M_orthonormal_reduced':spectrum(mf),'Q_orthogonality_max_abs':float(np.max(np.abs(Q.T@Q-np.eye(k)))),'W_projection_max_abs_residual':float(np.max(np.abs(wf-wq@Q.T))),'note':'FP64 QR reduced coordinates approximate original M nonzero singular spectrum; no numerical basis used for exact ranks; tolerance max(represented matrix shape)*eps64*sigma_max'}
# No collision replay, no decoder coefficients, no fitting. Only rank certificates and theorem adjudication.
post=verify();ck(pre==post,'pin drift')
result={'operation':'REFLECTION_E2_THINKING_CM3_FROZEN_HEAD_COMPUTATIONAL_ACCESSIBILITY_EXACT_CAPACITY_CENSUS','status':'AUTHOR_BODY_READY_FOR_DISTINCT_REVIEW','design_publication_manifest_sha256':sha(pub/'SHA256SUMS.txt'),'source_pins_pre':pre,'source_pins_post':post,'pin_count':len(pre),'row_alignment':80,'rows':row_binding,'tokens':tokens,'ordered_pairs':[list(z) for z in pairs],'head_sha256':headhash,'embedding_sha256':ehash,'candidate_directions_nonzero':nonzero,'exact_arithmetic':{'X_W_scale':'2^149; exact FP32 dyadic integer decoding, W exact subtraction','C_W_scale':str(den),'M_red_scale':'2^149 * C_W_scale; exact rank equivalence by full-row B_W','column_order':'x coordinate outer, candidate basis coordinate inner'},'X':xc,'W':wc,'M_red':mc,'M_original_shape':[80,101442],'M_original_exact_rank':rM,'M_original_column_nullity':101442-rM,'effective_affine_coordinates':319*k,'numerical':numerical,'theorems':{'unrestricted_role':'ESTABLISHED_SCOPED' if all(nonzero) else 'PERFECT_RECOVERY_EXCLUDED','rank_one_arbitrary_labels':'ESTABLISHED_SCOPED' if xc['exact_rank']==80 and all(nonzero) else 'UNRESOLVED','shared_affine_arbitrary_labels':'ESTABLISHED_SCOPED' if rM==80 else 'EXCLUDED_SOME_LABELING_TRUE_LABEL_UNRESOLVED','HEAD_only_closed_set_affine':'ESTABLISHED_SCOPED_BY_FULL_ROW_X' if xc['exact_rank']==80 else 'UNRESOLVED','unrestricted_true_label_fit_required':False if rM==80 else None},'scope':'Exact stored-number unbounded real structural class, finite examined roster only; no precision/norm/budget, robust margin, generalization or internal computation claims','OBS_01_02':'deferred before control generation; no controls generated','new_model_forwards':0,'fitting':0,'training':0,'collision_recomputation':0,'decoder_witnesses_constructed':0,'readout_edits':0,'architecture_edits':0,'CM3':'OPEN_RESEARCH_ONLY','CM3.4':'LOCKED','E3':'UNOPENED','python':platform.python_version(),'numpy':np.__version__}
out.mkdir(exist_ok=False)
def put(n,b):
 with (out/n).open('xb') as f:f.write(b)
put('cm3_ca_exact_capacity_census.py',sys.argv[1].encode())
put('CM3_CA_EXACT_CAPACITY_CENSUS_RECEIPT.json',(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+'\n').encode())
lines=['# CM3 Exact Capacity Census — Author result','Distinct review pending.','Exact stored FP32 dyadics; modular minor lower certificates and exact row factorization / dimension upper bounds.','| Matrix | Exact rank | Nullity |','|---|---:|---:|',f"| X | {xc['exact_rank']} | {xc['column_nullity']} |",f"| W | {k} | {wc['column_nullity']} |",f"| M reduced | {rM} | {mc['column_nullity']} |",f"| M original | {rM} | {101442-rM} |",'','Candidate directions nonzero: '+str(sum(nonzero))+'/7. Effective affine coordinates: '+str(319*k)+'.','Theorem dispositions: '+json.dumps(result['theorems']),result['scope'],'No forward, fitting, training, collision replay, decoder witness or model changes. CM3 OPEN_RESEARCH_ONLY; CM3.4 LOCKED; E3 UNOPENED.']
put('CM3_CA_EXACT_CAPACITY_CENSUS_REPORT.md',('\n'.join(lines)+'\n').encode())
put('SHA256SUMS.txt',(''.join(sha(p)+'  '+p.name+'\n' for p in sorted(out.iterdir()))).encode())
print(json.dumps({'status':result['status'],'pin_count':len(pre),'rank_X':xc['exact_rank'],'rank_W':k,'rank_M':rM,'nonzero_directions':sum(nonzero),'effective_coordinates':319*k,'nullity_X':xc['column_nullity'],'nullity_W':wc['column_nullity'],'nullity_M_reduced':mc['column_nullity'],'nullity_M_original':101442-rM,'certificates':{n:c['lower_certificate'] for n,c in [('X',xc),('W',wc),('M_red',mc)]},'numerical':{n:{k:v for k,v in a.items() if k!='singular_values'} for n,a in numerical.items() if isinstance(a,dict)},'theorems':result['theorems'],'files':{p.name:sha(p) for p in out.iterdir()}},allow_nan=False))
