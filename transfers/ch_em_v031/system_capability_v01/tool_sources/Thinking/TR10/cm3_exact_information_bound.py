import pathlib,hashlib,json,itertools,collections,math,sys,platform
import numpy as np
P=pathlib.Path
B=P('_evidents/reflection_e2_thinking_cm0')
O=B/'cm3_opening_custody_20261202'
C=B/'cm3_a01_recovered_publication_closeout_20261203'
F=B/'cm1_single_execution_20261202'
D=B/'cm3_frozen_head_exact_information_bound_20261203'
def ck(v,m):
 if not v:raise ValueError(m)
def J(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
pins={str(O/'CM3_ROSTER.json'):'b79b326810cda4d221741e191d01bffd4461c23e6107ae488696f4ddb5d4c076',str(O/'CM3_PARENT_PINS.json'):'09a45a65d2c75adec4ce909351f70e1302e3cf4e1e252fc5fb66fe0a22f64c67',str(O/'CM3_MATHEMATICAL_CONTRACT.md'):'b8b178e16ecf0a2c062770b234ab7b7465589a2461325db922a3c42e50f2b339',str(B/'CM0_PLAN.json'):'da30b954f8886b23228ae17a5e76803e452889764d28d8d815ff8798b0851b97',str(B/'CM0_CONTINUATION_RUNNER.py'):'9b0db213911cf62c21d653cc800b35e4b8cf4a982832ec3593f3e11bac064a3f',str(F/'evidence.npz'):'20a49407a7a2d2618dc9d82685e1d359dc9195b0654dc2914db078cacc23270e',str(F/'mediation.json'):'921908075a3ac9f088aca5d276099ee789b70ec1446c9a72f9a47b30935714d6',str(C/'SHA256SUMS.txt'):'971d2533fa019e67e85f8c6c276d62159d68e5435b03ee8291593ec3ed01c708'}
for p,h in pins.items():ck(sha(P(p))==h,'pin '+p)
for l in (C/'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines():
 h,n=l.split('  ',1);pins[str((C/n).resolve())]=h
pp=J(O/'CM3_PARENT_PINS.json')['source_files']; sch=P('_evidents/ctfb_v02_single_execution_20261201/schedule.json')
pins[str(sch)]=pp[sch.as_posix()]['sha256']
def verify():
 out={}
 for n,h in pins.items():
  p=P(n);actual=sha(p);ck(actual==h,'pin '+n);out[n]={'sha256':actual,'bytes':p.stat().st_size}
 return out
pre=verify()
r=J(O/'CM3_ROSTER.json');plan=J(B/'CM0_PLAN.json');med=J(F/'mediation.json');schedule=J(sch)
rows=r['rows'];families=r['families'];ck(rows==plan['rows']==med['rows'],'row order binding')
ck(len(rows)==80 and len(families)==10 and r['suffix_positions']==[13,14,15,16,17],'roster')
ck(len({x['index'] for x in rows})==80 and {(x['family'],x['g'],x['q'],x['o']) for x in rows}==set(itertools.product(families,range(2),range(2),range(2))),'cells')
records=[];z=[];y=[];t=[]
for i,x in enumerate(rows):
 h=schedule[x['index']]
 ck(h['split']=='EVAL' and all(h[k]==x[k] for k in ('family','g','q','arm','ids','bounds','names','colors','object','assigned','gold','other')),'schedule '+str(i))
 ck(x['bounds']==[12,-1,13,17] and len(x['ids'])==18 and x['arm']==('DIRECT' if x['o']==0 else 'PERMUTATION'),'boundary')
 c=tuple(x['fixed_color_ids']);colors=x['colors'];ck(len(c)==len(set(c))==2 and len(set(colors))==2,'candidates')
 k=(x['g']+x['q'])%2;ck(x['gold']==colors[k] and x['other']==colors[1-k] and x['assigned'][x['q']]==x['gold'],'label')
 ck(c[k] in x['ids'] and c[1-k] in x['ids'],'candidate presence')
 z.append(c);y.append(c[k]);t.append(1 if k==0 else -1)
 records.append({'row':i,'historical_index':x['index'],'family':x['family'],'g':x['g'],'q':x['q'],'o':x['o'],'arm':x['arm'],'Z':list(c),'Y':c[k],'T':t[-1],'gold':x['gold']})
for f in families:ck(len({z[i] for i,x in enumerate(rows) if x['family']==f})==1,'family orientation')
# Candidate IDs are bound to color tokens by source input positions and graph/order.
for i,x in enumerate(rows):
 c=z[i];g=x['g'];o=x['o'];ck(x['ids'][4]==c[g^o] and x['ids'][10]==c[1^(g^o)],'candidate token binding '+str(i))
with np.load(F/'evidence.npz',allow_pickle=False) as a:
 H0=a['native_suffix_heads'];ck(H0.shape==(80,5,318) and H0.dtype==np.float32 and np.isfinite(H0).all(),'native HEAD schema')
 H=H0[:,4,:].copy(order='C')
 # source native-key mapping is checked against the independently accepted row order
 ck(len(med['native_key_indices'])==80 and len(set(med['native_key_indices']))==80,'native key map')
 for i,k in enumerate(med['native_key_indices']):
  key=med['keys'][k];x=rows[i];ck(key==[x['index'],x['index'],x['ids'][13:18]],'native key')
# Numeric equality of finite FP32 coordinates, not merely raw bytes: +/- zero equal.
U=H.copy();U[U==0]=0
headkeys=[a.astype('<f4',copy=False).tobytes() for a in U]
rawkeys=[a.astype('<f4',copy=False).tobytes() for a in H]
for i,a in enumerate(records):a.update(head_numeric_sha256=hashlib.sha256(headkeys[i]).hexdigest(),head_raw_sha256=hashlib.sha256(rawkeys[i]).hexdigest())
pairs=[];ncheck=0;bit_only_diff=0
for i,j in itertools.combinations(range(80),2):
 equal=bool(np.array_equal(H[i],H[j]));ck(equal==(headkeys[i]==headkeys[j]),'partition mismatch')
 ncheck+=1
 if equal:
  bit_only_diff+=int(rawkeys[i]!=rawkeys[j])
  pairs.append({'i':i,'j':j,'same_Z':z[i]==z[j],'different_Y':y[i]!=y[j],'different_T':t[i]!=t[j],'same_family':rows[i]['family']==rows[j]['family']})
ck(ncheck==3160,'pair budget')
def census(keys,labels,inds):
 g=collections.defaultdict(list)
 for i in inds:g[keys[i]].append(i)
 groups=[];err=0;ent=0.;mixed=0;coll=0;conf=0
 for vs in g.values():
  counts=collections.Counter(labels[i] for i in vs);m=len(vs);e=m-max(counts.values());err+=e
  if m>1:coll+=1
  if len(counts)>1:mixed+=1
  conf+=sum(labels[i]!=labels[j] for i,j in itertools.combinations(vs,2))
  ent+=sum(-n*math.log2(n/m) for n in counts.values())
  groups.append({'rows':vs,'label_counts':dict(sorted(counts.items())),'minimum_errors':e})
 n=len(inds)
 return {'n':n,'unique_keys':len(g),'duplicate_groups':coll,'mixed_label_groups':mixed,'conflicting_pairs':conf,'minimum_errors':err,'risk_exact':str(err)+'/'+str(n),'risk':err/n,'empirical_conditional_entropy_bits':ent/n,'groups':groups}
keys={'H_Y':headkeys,'HZ_T':list(zip(headkeys,z)),'HZ_Y':list(zip(headkeys,z)),'H_T_diagnostic':headkeys,'Z_T_control':z,'Z_Y_control':z}
labels={'H_Y':y,'HZ_T':t,'HZ_Y':y,'H_T_diagnostic':t,'Z_T_control':t,'Z_Y_control':y}
res={k:census(v,labels[k],list(range(80))) for k,v in keys.items()}
ck(res['HZ_T']['minimum_errors']==res['HZ_Y']['minimum_errors'],'same-Z target bijection')
ck(res['HZ_Y']['minimum_errors']<=res['H_Y']['minimum_errors'],'same-target info monotonicity')
ck(res['Z_T_control']['minimum_errors']==40 and res['Z_Y_control']['minimum_errors']==40,'Z-only balance')
byfamily={str(f):{k:census(v,labels[k],[i for i,x in enumerate(rows) if x['family']==f]) for k,v in keys.items() if k in ('H_Y','HZ_T')} for f in families}
byarm={a:{k:census(v,labels[k],[i for i,x in enumerate(rows) if x['arm']==a]) for k,v in keys.items() if k in ('H_Y','HZ_T')} for a in ('DIRECT','PERMUTATION')}
# No decoder constructed or evaluated; exact optimum follows majority-per-fiber.
# Native logits/role restriction/affine/robustness not measured in this operation.
post=verify();ck(pre==post,'source custody changed')
out={'operation':'REFLECTION_E2_THINKING_CM3_FROZEN_HEAD_SEMANTIC_SUFFICIENCY_EXACT_INFORMATION_BOUND','status':'AUTHOR_BODY_READY_FOR_DISTINCT_REVIEW','scope':'I-R finite equal-weight roster only; ordinary individual zero-one loss; unrestricted deterministic maps','source':'CM1 native_suffix_heads[:,4,:] token 17 post-norm FP32; no replay','python':platform.python_version(),'numpy':np.__version__,'pin_count':len(pre),'pre_post_match':True,'pins_pre':pre,'pins_post':post,'head_shape':list(H.shape),'head_raw_sha256':hashlib.sha256(H.astype('<f4',copy=False).tobytes()).hexdigest(),'rows':records,'family_count':len(families),'candidate_pair_count':len(set(z)),'Y_counts':dict(sorted(collections.Counter(y).items())),'T_counts':dict(sorted(collections.Counter(t).items())),'pairwise_exact_checks':ncheck,'numeric_equal_pairs':pairs,'bitwise_difference_for_numeric_equals':bit_only_diff,'raw_unique_heads':len(set(rawkeys)),'numeric_unique_heads':len(set(headkeys)),'negative_zero_coordinates':int(np.sum((H==0)&np.signbit(H))),'census':res,'by_family_diagnostic':byfamily,'by_arm_diagnostic':byarm,'limits':['H_Y is actual gold token (multiclass); HZ_T is relative binary fixed-color target; compare same target H_Y versus HZ_Y only','H_T_diagnostic is not HEAD-only token recovery','Roster is purposive and previously examined; no independent confirmation or distributional claim','Zero error may be arbitrary lookup on unique full-precision HEADs, not semantic organization, useful geometry or Thinking','I-P/I-U, bounded/affine accessibility, robust readiness, internal computation unresolved; role restriction not assayed','No paired optimum computed; native CM3.3 limitation preserved'],'model_forwards':0,'training':0,'probe_fitting':0,'readout_edits':0,'architecture_edits':0,'CM3':'OPEN_RESEARCH_ONLY','CM3_4':'LOCKED','E3':'UNOPENED'}
D.mkdir(exist_ok=False)
def put(n,b):
 with (D/n).open('xb') as f:f.write(b)
put('cm3_exact_information_bound.py',sys.argv[1].encode('utf-8'))
put('CM3_EXACT_INFORMATION_BOUND_RECEIPT.json',(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode('utf-8'))
lines=['# CM3 frozen HEAD exact information bound','Author result — distinct review pending.','80 observations / 10 families / post-norm token 17 / FP32. Ordinary individual risk only.','| Contract | Unique keys | Mixed groups | Minimum errors | Risk |','|---|---:|---:|---:|---:|']
for k,v in res.items():lines.append('| '+k+' | '+str(v['unique_keys'])+' | '+str(v['mixed_label_groups'])+' | '+str(v['minimum_errors'])+' | '+v['risk_exact']+' |')
lines+=['','Exact minimum error count = sum over identical-input groups of (group size - maximum label count). No fitted decoder.','Pairwise equality comparisons: '+str(ncheck)+'. Numeric equal HEAD pairs: '+str(len(pairs))+'. Raw unique HEADs: '+str(len(set(rawkeys)))+'.','Input pins: '+str(len(pre))+'/'+str(len(pre))+' matched before and after.','',*['- '+x for x in out['limits']],'','CM3 OPEN_RESEARCH_ONLY; CM3.4 LOCKED; E3 UNOPENED.']
put('CM3_EXACT_INFORMATION_BOUND_REPORT.md',('\n'.join(lines)+'\n').encode('utf-8'))
put('SHA256SUMS.txt',(''.join(sha(p)+'  '+p.name+'\n' for p in sorted(D.iterdir()))).encode('utf-8'))
print(json.dumps({'directory':str(D),'pin_count':len(pre),'raw_unique_heads':len(set(rawkeys)),'numeric_unique_heads':len(set(headkeys)),'pairs':pairs,'T_counts':out['T_counts'],'Y_counts':out['Y_counts'],'candidates':out['candidate_pair_count'],'summary':{k:{n:v for n,v in a.items() if n!='groups'} for k,a in res.items()},'files':{p.name:sha(p) for p in D.iterdir()}},ensure_ascii=True))
