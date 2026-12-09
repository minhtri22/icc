"""Bounded non-roster fixtures only. No actual seed, table draw, roster or science.
Run only on the approved Machine-1 with pinned runtime and pre-enforced limits.
"""
import hashlib
import math
import unittest
from struct import pack, unpack
from itertools import product
import numpy as np
from cc03.reference import adam_scalar, bias_divisors
from cc03.control import Work
from cc03.evidence import canonical, sha
from lc01 import model, custodian, verifier, adjudication, control

FIXTURE_SEED = 907  # disjoint from scientific seeds
KEYS = ((0,1,2,1,0,0,1),(1,3,4,0,1,1,0),(2,2,3,0,1,0,1))
X = np.array([unpack("<16d",custodian.encode(k)) for k in KEYS], dtype=np.float64)
Y = np.array([1,0,1],dtype=np.int64)  # artificial labels, not a truth-table draw


class SyntheticQualification(unittest.TestCase):
    def assert_array_equal(self,actual,expected):
        # Avoid numpy.testing's auxiliary runtime imports/OS threads.
        a,b=np.asarray(actual),np.asarray(expected)
        self.assertEqual(a.shape,b.shape)
        self.assertTrue(bool(np.array_equal(a,b)), "array equality")

    def assert_allclose(self,actual,expected,*,rtol,atol):
        a,b=np.asarray(actual),np.asarray(expected)
        self.assertEqual(a.shape,b.shape)
        self.assertTrue(bool(np.isfinite(a).all() and np.isfinite(b).all()),"nonfinite comparison")
        self.assertTrue(bool(np.all(np.abs(a-b)<=atol+rtol*np.abs(b))),"array tolerance")

    def test_encoder_and_illegal_input(self):
        for k in KEYS:
            _, enc = verifier.raw(k, ("0101",)*4)  # deliberately non-scientific unary dummy
            self.assertEqual(enc,custodian.encode(k))
        bad = X.copy()
        bad[0,8:12] = bad[0,12:16]
        with self.assertRaises(ValueError):
            model.validate_x(bad)

    def test_assignment_structure_without_roster(self):
        # Enumerate only abstract matching assignments, never a roster or actual table draw.
        assignments = [custodian.split_assignment(i) for i in range(36)]
        self.assertEqual(len(set(assignments)),36)
        for assignment in assignments:
            self.assertEqual(set(assignment),{0,1,2})
            train = test = 0
            swap = {"TRAIN":0,"TEST":0}
            flips = {"TRAIN":0,"TEST":0}
            for q,i,j in product(range(4),range(1,5),range(1,5)):
                if i == j:
                    continue
                part = custodian.partition((q,i,j),assignment)
                self.assertEqual(part,custodian.partition((q,j,i),assignment))
                self.assertEqual(part=="TEST",verifier.MATCH[tuple(sorted((i,j)))]==assignment[q])
                if i < j:
                    swap[part] += 16
                flips[part] += 2 * 8
                if part=="TEST":
                    test += 16
                else:
                    train += 16
            self.assertEqual((train,test),(512,256))
            self.assertEqual(swap,{"TRAIN":256,"TEST":128})
            self.assertEqual(flips,{"TRAIN":512,"TEST":256})
        self.assertEqual(custodian.unbiased_index(bytes([255,17]),36),(17,2))
        with self.assertRaises(ValueError):
            custodian.unbiased_index(bytes([255]),36)
        self.assertEqual(math.comb(6,2)*math.comb(4,2)*math.factorial(4),2160)

    def test_initialization_checkpoint_and_paired_forward(self):
        A = model.initialize("A",FIXTURE_SEED)
        B = model.initialize("B",FIXTURE_SEED)
        for arm,t in (("A",A),("B",B)):
            self.assertEqual(sum(a.size for a in t.values()),model.PARAMETERS[arm])
            b = model.checkpoint_bytes(arm,t)
            self.assertEqual(len(b),model.PARAMETERS[arm]*8)
            self.assertEqual(b,model.checkpoint_bytes(arm,model.decode_checkpoint(arm,b)))
        for name in B:
            self.assert_array_equal(A[name],B[name])
        self.assertTrue((A["C"]==0).all())
        za,ua = model.forward("A",A,X)
        zb,ub = model.forward("B",B,X)
        self.assert_allclose(za,zb,rtol=0,atol=2e-15)
        self.assert_array_equal(ua,ub)
        self.assertLess(math.exp(.2)/(math.exp(.2)+3),.5)

    def test_gradient_and_adam(self):
        # Three synthetic rows, no optimizer loop. Bias shift away from ReLU kinks.
        for arm in ("A","B"):
            t = model.initialize(arm,FIXTURE_SEED)
            t["b"][:] = 1.5
            loss,g = model.loss_gradient(arm,t,X,Y)
            self.assertTrue(math.isfinite(loss))
            # Full finite difference, at most 1736 perturbations across both arms.
            for name,a in t.items():
                for ix in np.ndindex(a.shape):
                    old = float(a[ix])
                    h = 1e-6
                    a[ix] = old+h
                    plus = model.loss_gradient(arm,t,X,Y)[0]
                    a[ix] = old-h
                    minus = model.loss_gradient(arm,t,X,Y)[0]
                    a[ix] = old
                    self.assertAlmostEqual(float(g[name][ix]),(plus-minus)/(2*h),delta=2e-7)
            m = {k:np.zeros_like(a) for k,a in t.items()}
            v = {k:np.zeros_like(a) for k,a in t.items()}
            w,am,av = model.adam(arm,t,m,v,g,1)
            for name,a in t.items():
                for ix in np.ndindex(a.shape):
                    expected = adam_scalar(float(a[ix]),0.,0.,float(g[name][ix]),bias_divisors(1))
                    self.assert_allclose([w[name][ix],am[name][ix],av[name][ix]],expected,atol=2e-15,rtol=0)

    def test_route_threshold_and_verifier(self):
        # Isolated synthetic route cases, no q/role roster.
        R = [[4. if i==j else -2. for j in range(4)] for i in range(4)]
        scored = {}
        for role in range(1,5):
            for bits in product(range(2),repeat=4):
                e = math.exp(-6.)
                u = (bits[role-1] + e*sum(b for k,b in enumerate(bits,1) if k!=role))/(1+3*e)
                scored[role,bits] = {"routes":((role,bits,u),)}
        self.assertEqual(verifier.route_summary(scored)["correct"],64)
        self.assertTrue(all(p>.5 for p in verifier.verify_route_binding(scored,R)["diagonal"]))
        # Single dummy row; one endpoint only, not a scientific roster.
        k=KEYS[0]
        target,encoded=verifier.raw(k,("0101",)*4)
        digest=hashlib.sha256(encoded).hexdigest()
        z=(1.,0.) if target==0 else (0.,1.)
        self.assertTrue(verifier.score_row(k,("0101",)*4,digest,pack("<4d",*z,.9,.1))["correct"])
        self.assertFalse(verifier.score_row(k,("0101",)*4,digest,pack("<4d",0.,0.,.9,.1))["correct"])
        with self.assertRaises(ValueError):
            verifier.score_row(k,("0101",)*4,digest,pack("<4d",float("nan"),0.,.9,.1))

    def test_decision_semantics(self):
        D=adjudication
        self.assertEqual(D.joint("EXACT","EXACT","NONEXACT"),"INVALID")
        self.assertEqual(D.seed("RECOMBINATION_FAILURE","EXACT","NONEXACT","EXACT")["full"],"PASS_SCOPED")
        self.assertEqual(D.seed("RECOMBINATION_FAILURE","EXACT","NONEXACT","NONEXACT")["full"],"FALSIFIED_SCOPED")
        def pair(train,test,b="PASS_SCOPED",state="VALID"):
            return {"B_full":b,"A_train":train,"A_test":test,"comparison_state":state}
        exact=pair("EXACT","EXACT")
        recomb=pair("EXACT","NONEXACT")
        acquisition=pair("NONEXACT","NONEXACT")
        self.assertEqual(D.adjudicate([exact,recomb,recomb])["comparative"],"SUPPORT_SCOPED")
        self.assertEqual(D.adjudicate([exact,recomb,acquisition])["comparative"],"NOT_SUPPORTED")
        self.assertEqual(D.adjudicate([exact]*3)["comparative"],"NOT_SUPPORTED")
        self.assertEqual(D.adjudicate([exact,exact,pair("EXACT","EXACT",state="RESOURCE_LIMIT_UNRESOLVED")])["comparative"],"RESOURCE_LIMIT_UNRESOLVED")
        self.assertEqual(D.adjudicate([exact,exact,pair("EXACT","EXACT",b="FALSIFIED_SCOPED")])["comparative"],"NOT_ESTABLISHED")
        self.assertEqual(D.adjudicate([exact]*3,assay_invalid=True)["sufficiency"],"INVALID")

    def test_budget_and_live_denial(self):
        b = control.new_budget()
        # Synthetic counter reservation, no wall-time consumption or live process.
        self.assertFalse(b.reserve("synthetic-oversize",Work(active_ns=1800*10**9),1,1))
        b.begin_cleanup()
        self.assertTrue(b.observe(Work(active_ns=1),True,1,1,0,0))
        self.assertEqual(b.status(True),"RESOURCE_LIMIT_UNRESOLVED")
        self.assertEqual(b.status(False),"INVALID")
        with self.assertRaises(PermissionError):
            control.admit_live()
        self.assertEqual(sha(canonical({"fixture":"non-roster"})),hashlib.sha256(canonical({"fixture":"non-roster"})).hexdigest())
        # Integration boundaries: no real scientific seed/roster is instantiated.
        from lc01 import learner, evaluator, verification_stage, runtime_order
        with self.assertRaises(PermissionError):
            learner.start_live(None,None,None,None,None,None)
        with self.assertRaises(PermissionError):
            evaluator.prediction_members(*([None]*8))
        with self.assertRaises(PermissionError):
            verification_stage.verify_panel(*([None]*13))
        order=runtime_order.AcquisitionOrder()
        first=order.current()
        with self.assertRaises(PermissionError):
            order.reserve_step(control.new_budget(),first,1,"0"*64,1,1,1,1)
        order.record_checkpoint(first,0,"1"*64,"2"*64)
        with self.assertRaises(PermissionError):
            order.record_checkpoint(first,0,"1"*64,"2"*64)
        with self.assertRaises(PermissionError):
            order.close("3"*64)
        with self.assertRaises(PermissionError):
            order.reserve_score(control.new_budget(),(*first,0),None,1,1,1,1)



if __name__ == "__main__":
    unittest.main(verbosity=2)
