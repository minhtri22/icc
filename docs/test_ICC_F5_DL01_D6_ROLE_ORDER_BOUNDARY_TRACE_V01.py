"""Non-scientific algebra qualification source. No model invocation at all.
Not executed during implementation; run only under subsequent technical admission.
"""
import importlib.util
from pathlib import Path
import numpy as np

SOURCE=Path(__file__).resolve().parent/"ICC_F5_DL01_D6_ROLE_ORDER_BOUNDARY_TRACE_V01.py"
spec=importlib.util.spec_from_file_location("icc_d6_trace",SOURCE)
assay=importlib.util.module_from_spec(spec)
spec.loader.exec_module(assay)

def weights():
    M=np.zeros((32,6),dtype=np.float64)
    M[0,0]=1.; M[0,1]=-1.
    M[1,0]=1.; M[1,1]=1.
    M[2,2]=2.; M[2,3]=-2.
    b=np.zeros(32); b[0]=0.; b[1]=-.5
    V=np.zeros((2,32)); V[1,:3]=[2.,-.5,.25]
    return {"M":M,"b":b,"V":V,"d":np.array([0.,-.1]),
            "P_h":np.zeros((16,16))}

def endpoint(w,S,x,l,r,q):
    # Synthetic arithmetic endpoints only, no trained checkpoint or native model call.
    x,l,r,q=map(lambda z:np.asarray(z,dtype=np.float64),(x,l,r,q))
    rho=S@x
    f=np.r_[l@rho,r@rho,q]
    pre=w["M"]@f+w["b"]
    a=np.maximum(pre,0.)
    z=np.r_[w["V"]@a+w["d"],0.]
    return dict(h=np.zeros(16),x=x,q=q,l=l,r=r,rho=rho,f=f,pre=pre,a=a,z=z)

def test_exact_swap_and_activation_crossing():
    w=weights(); S=np.eye(4)
    a=endpoint(w,S,[1,0,0,0],[1,0,0,0],[0,1,0,0],[1,0,0,0])
    b=endpoint(w,S,[1,0,0,0],[0,1,0,0],[1,0,0,0],[1,0,0,0])
    d=assay.decompose(w,S,a,b)
    np.testing.assert_allclose(d["d_role"],[-1.,1.])
    np.testing.assert_allclose(d["d_value"],[0.,0.])
    assert d["role_geometry"]["strict"]=="CLOSER"
    assert d["routed_geometry"]["strict"]=="CLOSER"
    assert d["active_mask_changes"]==1
    np.testing.assert_allclose(d["D"][0],.5)
    np.testing.assert_allclose(d["margin_delta"],-2.)
    np.testing.assert_allclose(d["C_role"],-2.)
    np.testing.assert_allclose(d["C_antisymmetric_slot"],-2.)
    np.testing.assert_allclose(d["C_common_slot"],0.)

def test_role_value_cancellation_and_q_path():
    w=weights(); S=np.eye(4)
    a=endpoint(w,S,[1,0,0,0],[1,0,0,0],[0,1,0,0],[1,0,0,0])
    b=endpoint(w,S,[0,1,0,0],[0,1,0,0],[1,0,0,0],[0,1,0,0])
    d=assay.decompose(w,S,a,b)
    np.testing.assert_allclose(d["d_uv"],[0.,0.])
    # This ideal binary double swap yields zero midpoint terms individually.
    np.testing.assert_allclose(d["d_role"],-np.array(d["d_value"]))
    np.testing.assert_allclose(d["margin_delta"],-.5)
    np.testing.assert_allclose(d["C_q"],-.5)
    assert d["routed_geometry"]["strict"]=="FARTHER"
    # Nonzero opposed role/value terms: same selected scalar, other values vary.
    c=endpoint(w,S,[.8,.2,0,0],[1,0,0,0],[1,0,0,0],[1,0,0,0])
    e=endpoint(w,S,[1.,.6,0,0],[.5,.5,0,0],[1,0,0,0],[1,0,0,0])
    d=assay.decompose(w,S,c,e)
    assert abs(d["d_role"][0])>0 and abs(d["d_value"][0])>0
    np.testing.assert_allclose(d["d_role"][0]+d["d_value"][0],0.,atol=2e-12)

def test_identical_endpoint_and_geometry_tie():
    w=weights(); S=np.full((4,4),.25)
    a=endpoint(w,S,[1,0,1,0],[1,0,0,0],[0,1,0,0],[1,0,0,0])
    d=assay.decompose(w,S,a,a)
    assert all(d["exact_equal"].values())
    assert all(d["near_equal"].values())
    assert d["margin_delta"]==0 and d["absolute_sum"]==0
    assert d["routed_geometry"]["strict"]=="SAME"
    assert d["routed_geometry"]["tolerance_tie"]
    assert d["slots"][0]["bound"]==0
    assert d["slots"][0]["u_minus_v"]==0
    np.testing.assert_array_equal(d["D"],np.zeros(32))

def test_oracle_orientation_and_margin_slack():
    w=weights(); S=np.eye(4)
    a=endpoint(w,S,[1,0,0,0],[0,1,0,0],[1,0,0,0],[0,1,0,0])
    b=endpoint(w,S,[1,0,0,0],[1,0,0,0],[0,1,0,0],[0,1,0,0])
    traces={k:np.stack([a[k],b[k]]) for k in assay.DIMS}
    keys=[("L",(2,),(("B","A"),),0,0,0,(0,0),(1,0,0,0),0),
          ("L",(2,),(("A","B"),),0,0,0,(0,0),(1,0,0,0),0)]
    # Labels here are synthetic sign targets, not a scientific oracle.
    pair={"i0":0,"i1":1,"changed":True,"q_truth":2,"unequal":True,
          "role_pair":"AB","serialization":0}
    r=assay.pair_record(w,S,traces,keys,[0,1],pair)
    assert r["both_correct"] and r["output_class"]=="BOTH_CORRECT"
    assert r["slack"]>0
    np.testing.assert_allclose(r["slack"],min(r["margin1"],-r["margin0"]))
    assert assay.summarize([r])["changing"]["counts"]["both_correct"]==1
