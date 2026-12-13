"""Non-scientific qualification fixtures for the D5 adapter.
This file is test source only; importing it runs no tests or model calls.
Run only after technical qualification is authorized.
"""
import importlib.util
from pathlib import Path
import numpy as np
from mi01 import model

MODULE = Path(__file__).resolve().parent / "ICC_F5_DL01_D5_FUNCTIONAL_GRADIENT_ALIGNMENT_V01.py"
spec = importlib.util.spec_from_file_location("icc_d5_assay", MODULE)
assay = importlib.util.module_from_spec(spec)
spec.loader.exec_module(assay)

def fixture():
    q = np.repeat(np.arange(4), 2)
    y = np.tile(np.array([0,1], dtype=np.int64), 4)
    pairs = {
        "operand": np.array([[1,0],[3,2],[5,4],[7,6]]),
        "operator": np.array([[3,0],[5,2],[7,4],[1,6]]),
        "role_order": np.array([[5,4],[7,6]]),
        "nuisance": np.array([[0,2],[1,3]]),
        "serialization": np.array([[4,6],[5,7]]),
    }
    return q,y,pairs

def test_all_six_logit_cotangents():
    q,y,pairs = fixture()
    z = np.random.default_rng(8071).normal(size=(8,2,3))
    direction = np.random.default_rng(8072).normal(size=z.shape)
    losses,cot,_ = assay.objectives(z,q,y,pairs)
    h = 1e-5
    lp,_,_ = assay.objectives(z+h*direction,q,y,pairs)
    lm,_,_ = assay.objectives(z-h*direction,q,y,pairs)
    for k in assay.KINDS:
        np.testing.assert_allclose((lp[k]-lm[k])/(2*h),
                                   np.sum(cot[k]*direction), atol=2e-9, rtol=2e-7)
    assert set(losses)==set(assay.KINDS)

def test_prior_control_and_center_adjoint():
    q,y,pairs=fixture()
    z=np.zeros((8,2,3),dtype=np.float64)
    z[:,0,1]=np.array([-2.,0.,2.,2.])[q]
    loss,cot,report=assay.objectives(z,q,y,pairs)
    np.testing.assert_allclose(loss["F_operator"],np.log(2.),atol=1e-14)
    assert report["operator"]["separation_positive"]==0
    assert report["operand"]["separation_positive"]==0
    assert report["role_order"]["separation_positive"]==0
    assert report["nuisance"]["max_abs_gap"]>=0
    for k in range(4):
        np.testing.assert_allclose(cot["F_operator"][q==k,0,1].sum(),0.,atol=1e-14)
    # Centered objective is insensitive to arbitrary operator-only shifts.
    d=np.zeros_like(z)
    d[:,0,1]=np.array([.4,-.3,.9,-.5])[q]
    shifted,_,_=assay.objectives(z+d,q,y,pairs)
    np.testing.assert_allclose(shifted["F_operator"],loss["F_operator"],atol=1e-14)
    np.testing.assert_allclose(np.sum(cot["F_operator"]*d),0.,atol=1e-14)

def synthetic_rows():
    # Deliberately non-scientific prompts; never read the historical roster.
    return [([0,5+i%4,9+(i//2)%2,17],[9+i%2,18]) for i in range(8)]

def test_native_completion_gradient_parity_and_read_only():
    q,y,pairs=fixture()
    rows=synthetic_rows()
    w=model.init("B",8073)
    seal=model.checkpoint("B",w)
    for v in w.values():
        v.flags.writeable=False
    z,cache,_=assay.capture(w,rows)
    loss,cot,_=assay.objectives(z,q,y,pairs)
    ce,pred,_=model.teacher("B",w,rows)
    np.testing.assert_allclose(z,np.asarray(pred),atol=assay.ATOL,rtol=assay.RTOL)
    np.testing.assert_allclose(ce,(loss["B"]+loss["G"]+loss["E"])/2,
                               atol=assay.ATOL,rtol=assay.RTOL)
    grads={k:assay.backward(w,cache,cot[k]) for k in assay.KINDS}
    report=assay.summarize(w,grads)
    _,native,_=model.teacher("B",w,rows,True)
    for k in w:
        np.testing.assert_allclose(grads["L"][k],native[k],
                                   atol=assay.ATOL,rtol=assay.RTOL)
    assert report["F_operand"]["eos"]["norm_F"]==0.
    assert report["F_operand"]["eos"]["cosine"] is None
    assert model.checkpoint("B",w)==seal

def test_all_six_parameter_directional_derivatives():
    q,y,pairs=fixture()
    rows=synthetic_rows()
    w=model.init("B",8074)
    z,cache,_=assay.capture(w,rows)
    _,cot,_=assay.objectives(z,q,y,pairs)
    grads={k:assay.backward(w,cache,cot[k]) for k in assay.KINDS}
    rng=np.random.default_rng(8075)
    h=1e-5
    # One deterministic direction per disjoint parameter block.
    for block,keys in assay.BLOCKS.items():
        v={k:np.zeros_like(x) for k,x in w.items()}
        for k in keys:
            v[k]=rng.normal(size=w[k].shape)
        scale=np.sqrt(sum(float(np.sum(x*x)) for x in v.values()))
        v={k:x/scale for k,x in v.items()}
        wp={k:x+h*v[k] for k,x in w.items()}
        wm={k:x-h*v[k] for k,x in w.items()}
        zp,_,_=assay.capture(wp,rows)
        zm,_,_=assay.capture(wm,rows)
        lp,_,_=assay.objectives(zp,q,y,pairs)
        lm,_,_=assay.objectives(zm,q,y,pairs)
        for k in assay.KINDS:
            expected=sum(float(np.sum(grads[k][p]*v[p])) for p in w)
            np.testing.assert_allclose((lp[k]-lm[k])/(2*h),expected,
                                       atol=2e-8,rtol=2e-5,err_msg=block+"/"+k)
