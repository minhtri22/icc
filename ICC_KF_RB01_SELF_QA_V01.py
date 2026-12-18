"""Synthetic implementation checks only; no scientific tokens/labels/checkpoints."""
import hashlib
import itertools
import json
import platform
from pathlib import Path
import numpy as np
import ICC_KF_RB01_MODEL_V01 as rb
import NSI01_MODEL_V01 as nsi
from lc01 import model as lc

# All fixture rows deliberately outside CP192: nonconstant history values.
# Arbitrary output targets for gradient checking, not truth-table answers.
ROWS = np.array([
    [0,1,10,2,9,3,5,9,6,10,7,9,8,10,16,11,5,6,16,17],
    [0,2,10,1,10,3,8,9,6,9,5,10,7,10,16,12,7,5,16,17],
    [0,1,9,2,10,3,6,10,7,10,8,10,5,9,16,13,8,7,16,17],
    [0,2,9,1,10,3,7,10,8,9,5,10,6,9,16,14,6,8,16,17],
], dtype=np.int64)
Y = np.array([1, 1, 0, 1], dtype=np.int64)


def main():
    checks = {}
    def check(name, ok):
        if not bool(ok):
            raise AssertionError(name)
        checks[name] = True

    def rejects(fn, kind=ValueError):
        try:
            fn()
        except kind:
            return True
        return False

    def close(a, b, atol=3e-15):
        return np.allclose(a, b, rtol=0, atol=atol)

    t = rb.init(90817)
    c = nsi.frozen_copy(lc.initialize("B", 90818))
    before = rb.checkpoint(t, c)
    src = lc.checkpoint_bytes("B", c)
    check("180_plus_306_parameters", sum(a.size for a in t.values()) == 180
          and sum(a.size for a in c.values()) == 306 and len(before) == 3888)
    check("deterministic_init", all(np.array_equal(v, rb.init(90817)[k]) for k,v in t.items()))
    check("distinct_fixture_seed", any(not np.array_equal(v, rb.init(90819)[k]) for k,v in t.items()))
    check("core_frozen", all(not a.flags.writeable for a in c.values()))
    manifest = json.loads(Path(__file__).with_name("NSI01_SEPARATING_MANIFEST_V01.json").read_text())
    check("exact_historical_hash_binding", rb.B306_SHA256 == {
        seed: manifest["historical"]["parameters"][f"{seed}-1000"] for seed in (113,227,349)})
    check("reject_wrong_historical_bytes", rejects(lambda: rb.load_b306(113, src)))
    check("reject_nonhistorical_seed", rejects(lambda: rb.load_b306(90818, src)))
    check("reject_writeable_core", rejects(lambda: rb.predict(t, lc.initialize("B", 90818), ROWS)))
    check("checkpoint_core_tail", before[1440:] == src)
    t2, c2 = rb.decode(before)
    check("checkpoint_roundtrip", rb.checkpoint(t2,c2) == before)
    check("decode_frozen", all(not a.flags.writeable for a in c2.values()))
    check("reject_bad_checkpoint_size", rejects(lambda: rb.decode(before[:-1])))

    z,u,a = rb.predict(t,c,ROWS)
    log_s,x = rb.record_state(t,ROWS)
    # Independent scalar reference for normal-range formation and access.
    def soft(a):
        v = [np.exp(float(x)) for x in a]
        return np.array([x/sum(v) for x in v])
    def sig(a):
        return 1/(1+np.exp(-float(a)))
    ref_a, ref_s = [], []
    for row in ROWS:
        pp = [soft(t["E_id"][row[i]]) for i in (6,8,10,12)]
        bb = [sig(t["E_val"][row[i]]) for i in (7,9,11,13)]
        s = np.array([sum(p[k] for p in pp) for k in range(4)])
        m = np.array([sum(p[k]*b for p,b in zip(pp,bb)) for k in range(4)])
        ref_a.append(np.concatenate((m/s, soft(t["E_op"][row[15]]),
                                     soft(t["E_id"][row[16]]), soft(t["E_id"][row[17]]))))
        ref_s.append(np.log(s))
    check("independent_scalar_formation_access", close(a,ref_a) and close(log_s,ref_s))
    check("latent_shape_domain", a.shape == (4,16) and np.isfinite(a).all()
          and np.all((a>=0)&(a<=1)) and all(close(a[:,i:i+4].sum(axis=1),1) for i in (4,8,12)))
    zz,uu,_ = nsi.core_forward(c,a)
    check("native_core_exact_delegation", np.array_equal(z,zz) and np.array_equal(u,uu))
    # Compare existing continuous B306 with LC01 typed forward on one synthetic vector.
    typed = np.array([[0.,1.,1.,0., 0.,1.,0.,0., 0.,0.,1.,0., 1.,0.,0.,0.]])
    lz,lu = lc.forward("B",c,typed)
    nz,nu,_ = nsi.core_forward(c,typed)
    check("existing_core_typed_parity", close(lz,nz) and close(lu,nu))

    perm_err = 0.
    for perm in itertools.permutations(range(4)):
        other = ROWS.copy()
        other[:,6:14] = ROWS[:,6:14].reshape(-1,4,2)[:,perm,:].reshape(-1,8)
        zo,uo,ao = rb.predict(t,c,other)
        so,xo = rb.record_state(t,other)
        perm_err = max(perm_err, float(np.max(np.abs(ao-a))),
                       float(np.max(np.abs(so-log_s))), float(np.max(np.abs(zo-z))),
                       float(np.max(np.abs(uo-u))))
        if not (close(ao,a) and close(zo,z,1e-14) and close(uo,u)
                and close(so,log_s) and close(xo,x)):
            raise AssertionError(f"record permutation {perm}")
    check("24_record_permutations", True)
    other = ROWS.copy()
    other[:,15] = (12,13,14,11)
    other[:,16:18] = (7,8)
    so,xo = rb.record_state(t,other)
    check("record_state_query_independent", np.array_equal(so,log_s) and np.array_equal(xo,x))
    # Query the very same formed state twice, without passing record tokens.
    state = (log_s,x)
    rz,ru,ra = rb.query_state(t,c,state,ROWS[:,15:18])
    check("reusable_state_initial_query", np.array_equal(rz,z)
          and np.array_equal(ru,u) and np.array_equal(ra,a))
    rz,ru,ra = rb.query_state(t,c,state,other[:,15:18])
    zo,uo,ao = rb.predict(t,c,other)
    check("reusable_state_alternate_query", np.array_equal(rz,zo)
          and np.array_equal(ru,uo) and np.array_equal(ra,ao))
    invalid_query=ROWS[:,15:18].copy(); invalid_query[:,2]=invalid_query[:,1]
    check("reused_state_reject_invalid_query", rejects(lambda: rb.query_state(t,c,state,invalid_query)))
    history = ROWS.copy(); history[:,2] = 19-history[:,2]; history[:,4] = 19-history[:,4]
    check("history_content_not_consumed", np.array_equal(rb.encode(t,history)[0],a))
    other = ROWS.copy(); other[:,7:14:2] = 19-other[:,7:14:2]
    ao,_ = rb.encode(t,other)
    check("query_addresses_payload_independent", np.array_equal(ao[:,4:],a[:,4:]))
    check("payload_change_reaches_state", np.max(np.abs(ao[:,:4]-a[:,:4])) > 1e-6)
    swapped = ROWS.copy(); swapped[:,16:18] = ROWS[:,17:15:-1]
    zs,us,aswap = rb.predict(t,c,swapped)
    check("role_swap_latents_exact", np.array_equal(aswap[:,:8],a[:,:8])
          and np.array_equal(aswap[:,8:12],a[:,12:16])
          and np.array_equal(aswap[:,12:16],a[:,8:12]))
    check("role_swap_native_operands", close(us,u[:,::-1]))
    other = ROWS.copy(); other[:,16:18] = (7,8)
    ao,_ = rb.encode(t,other)
    check("operator_independent_of_roles", np.array_equal(ao[:,4:8],a[:,4:8]))
    other = ROWS.copy(); other[:,15] = (12,13,14,11)
    ao,_ = rb.encode(t,other)
    check("roles_independent_of_operator", np.array_equal(ao[:,8:],a[:,8:]))
    # Uniform addresses collide: this is explicitly not a guarantee of separation.
    degenerate = {k:v.copy() for k,v in t.items()}; degenerate["E_id"][:] = 0
    _,ud,ad = rb.predict(degenerate,c,ROWS)
    check("collision_limitation_retained", np.array_equal(ad[:,8:12],ad[:,12:16])
          and np.array_equal(ud[:,0],ud[:,1]))

    extreme = {k:v.copy() for k,v in t.items()}
    extreme["E_id"][:,3] = -1000.
    se,xe = rb.record_state(extreme,ROWS)
    ze,ue,ae = rb.predict(extreme,c,ROWS)
    le,ge = rb.loss_gradient(extreme,c,ROWS,Y)
    check("underflow_safe_slot", np.all(se[:,3]<-900) and np.exp(se[:,3]).sum()==0
          and all(np.isfinite(v).all() for v in (se,xe,ze,ue,ae,*ge.values()))
          and np.isfinite(le))

    def scalar_loss(t):
        z,_,_ = rb.predict(t,c,ROWS)
        return float(np.mean(np.logaddexp(z[:,0],z[:,1])-z[np.arange(len(Y)),Y]))
    loss,dt = rb.loss_gradient(t,c,ROWS,Y)
    check("unchanged_output_only_ce", abs(loss-scalar_loss(t)) < 3e-15)
    check("gradient_interface_only", set(dt)==set(rb.SHAPES)
          and all(np.isfinite(v).all() for v in dt.values()))
    check("active_gradient_every_table", all(np.linalg.norm(v)>1e-7 for v in dt.values()))
    eps=1e-5
    max_err = {}
    for k,v in t.items():
        errors=[]
        for ix in np.ndindex(v.shape):
            plus={n:w.copy() for n,w in t.items()}
            minus={n:w.copy() for n,w in t.items()}
            plus[k][ix]+=eps; minus[k][ix]-=eps
            fd=(scalar_loss(plus)-scalar_loss(minus))/(2*eps)
            errors.append(abs(fd-dt[k][ix]))
        max_err[k]=max(errors)
    check("all_180_end_to_end_gradient_coordinates", max(max_err.values())<2e-8)
    # Separate record and role VJPs to rule out hidden detach or independent maps.
    a,cache = rb.encode(t,ROWS)
    probe = np.linspace(-.7,.9,a.size).reshape(a.shape)
    record_probe=probe.copy(); record_probe[:,4:]=0
    access_probe=probe.copy(); access_probe[:,:4]=0
    dr=rb._encode_backward(t,cache,record_probe)
    dq=rb._encode_backward(t,cache,access_probe)
    ds=rb._encode_backward(t,cache,probe)
    check("shared_identity_two_paths", np.linalg.norm(dr["E_id"])>1e-7
          and np.linalg.norm(dq["E_id"])>1e-7 and close(ds["E_id"],dr["E_id"]+dq["E_id"]))
    check("no_cross_gradient_path", np.count_nonzero(dr["E_op"])==0
          and np.count_nonzero(dq["E_val"])==0)
    check("unreachable_rows_zero_gradient",
          np.count_nonzero(dt["E_id"][[i for i in range(20) if i not in range(5,9)]])==0
          and np.count_nonzero(dt["E_val"][[i for i in range(20) if i not in (9,10)]])==0
          and np.count_nonzero(dt["E_op"][[i for i in range(20) if i not in range(11,15)]])==0)
    for name,pos,val in (("bad_delimiter",14,19),("duplicate_record",6,6),
                         ("bad_value",7,6),("bad_role",16,6),("bad_operator",15,5)):
        bad=ROWS.copy(); bad[0,pos]=val
        check("reject_"+name,rejects(lambda: rb.encode(t,bad)))
    check("reject_bad_labels", rejects(lambda: rb.loss_gradient(t,c,ROWS,np.array([2,0,0,0]))))
    check("no_mutation_core_or_interface", rb.checkpoint(t,c)==before)
    check("all_fixtures_outside_cp192", np.all(np.any(ROWS[:,(2,4)]!=9,axis=1)))
    result = {
        "status":"PASS_SYNTHETIC_IMPLEMENTATION_ONLY",
        "python":platform.python_version(), "numpy":np.__version__,
        "checks":checks, "check_count":len(checks),
        "fixture_rows":len(ROWS), "record_permutations":24,
        "gradient_coordinates":180, "max_gradient_abs_error":max_err,
        "max_permutation_abs_error":perm_err,
        "core_fixture_sha256":hashlib.sha256(src).hexdigest(),
        "historical_core_bytes_exercised":False, "scientific_roster_rows":0,
        "scientific_model_calls":0,"optimizer_updates":0,"scientific_verdict":"NOT_ADJUDICATED",
    }
    print(json.dumps(result,sort_keys=True,indent=2))


if __name__ == "__main__":
    main()
