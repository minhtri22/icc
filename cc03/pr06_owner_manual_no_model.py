"""Only newly added PR06 binding checks; no old qualification rerun."""
import json
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).absolute().parents[1]))
from cc03 import pr06_owner_manual as m

class BindingChecks(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(dir=m.REPO)
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.marker=self.root/"unused-marker.json"
        self.seen={}

    def test_exact_source_and_runtime(self):
        _,p,v=m.load_source(m.REPO,MANIFEST_SHA)
        self.assertEqual(p["allocation"]["logical_forwards"],864)
        self.assertEqual(p["allocation"]["evaluation_seconds"],210)
        self.assertEqual(p["allocation"]["evaluation_artifact_bytes"],60*m.MIB)
        for stage in ("custodian","eval-17-0","verify"):
            m.load_source(m.REPO,MANIFEST_SHA,stage=stage)
        with self.assertRaises(PermissionError):m.load_source(m.REPO,"0"*64)

    def test_single_use_and_role_order(self):
        run=self.root/"run"
        m.ensure_unused(run,self.marker)
        m.write(self.marker,b"synthetic")
        with self.assertRaises(PermissionError):m.ensure_unused(run,self.marker)
        run.mkdir()
        with self.assertRaises(PermissionError):m.stage_enter(run,"eval-17-0")
        m.stage_enter(run,"custodian")
        with self.assertRaises(PermissionError):m.stage_enter(run,"custodian")
        m.stage_result(run,"custodian",{"stage":"custodian"})
        m.stage_enter(run,"eval-17-0")
        with self.assertRaises(PermissionError):m.stage_enter(run,"verify")
        with self.assertRaises(FileExistsError):m.write(self.marker,b"overwrite")
        self.assertEqual(self.marker.read_bytes(),b"synthetic")

    def test_predecessor_only_metadata_and_digests(self):
        repo=self.root/"repo";private=self.root/"private"
        (repo/"docs").mkdir(parents=True)
        for n in ("control-pr05","learner-pr05","audit","roster"):(private/n).mkdir(parents=True)
        pins={}
        c=private/"control-pr05";l=private/"learner-pr05"
        roster=m.canonical({"dummy":"sealed metadata"})
        (private/"roster/seal.json").write_bytes(roster)
        a=m.canonical({"roster":m.sha(roster)})
        audit=m.canonical({"binding":m.sha(roster)})
        (private/"audit/seal.json").write_bytes(audit)
        for folder,name in ((private/"roster","roster.json"),(private/"audit","audit.json")):
            (folder/name).write_bytes(b"FORBIDDEN SYNTHETIC PAYLOAD")
        for folder,name,key,data in (
            (c,"verified-acquisition.json","verified_acquisition_sha256",b"{}"),
            (c,"admission.json","admission_sha256",a),
            (c,"control-terminal.json","terminal_sha256",b"terminal"),
            (l,"worker-terminal.json","worker_terminal_sha256",b"worker"),
            (l,"permit.json","permit_sha256",b"permit"),
            (l,"journal.jsonl","journal_snapshot_sha256",b"journal"),
            (c,"acquisition-closure.json","closure_sha256",b"closure")):
            (folder/name).write_bytes(data);pins[key]=m.sha(data)
        close=b"dummy closeout";(repo/m.CLOSEOUT).write_bytes(close)
        seeds=[];seals=[]
        for s in (17,42,91):
            (c/f"seed-{s}-terminal.json").write_bytes(b"seed")
            seeds.append({"seed":s,"receipt_sha256":m.sha(b"seed")})
            for u in (0,2000):
                ck=bytes(15376);rec=b"seal"
                (l/f"seed-{s}-u{u}.bin").write_bytes(ck)
                (l/f"seed-{s}-u{u}.json").write_bytes(rec)
                seals.append({"seed":s,"update":u,"checkpoint_sha256":m.sha(ck),"receipt_sha256":m.sha(rec)})
        p={"pr05_closeout_sha256":m.sha(close),"release_predecessor":{"pr05_pins":pins,
            "seed_terminal_receipts":seeds,"checkpoint_seals":seals}}
        orig=m.read;seen=[]
        def checked(path,*a,**kw):
            self.assertNotIn(path.name,("roster.json","audit.json","draw.json","x.bin","y.bin"))
            seen.append(path.name)
            if path.suffix==".bin":self.assertFalse(kw.get("content",True))
            return orig(path,*a,**kw)
        with patch.object(m,"AUDIT_SHA",m.sha(audit)),patch.object(m,"read",side_effect=checked):
            self.assertEqual(m.predecessor(repo,private,p),(close,b"{}",a))
            self.assertEqual(sum(n.endswith(".bin") for n in seen),6)
            (l/"seed-17-u0.bin").write_bytes(b"broken")
            with self.assertRaises(PermissionError):m.predecessor(repo,private,p)

    def test_release_plan_stable_and_observed_scope(self):
        p=json.loads((m.REPO/m.PROPOSAL).read_bytes())
        v04=json.loads((m.REPO/m.V04).read_bytes())
        v={"journal_identity":"a"*64,"journal_snapshot":"b"*64,
           "closure":{"receipt":"c"*64,"sequence":18020}}
        a={"roster":"d"*64}
        release,role,res=m.release_plan(p,v04,MANIFEST_SHA,"e"*64,m.canonical(v),m.canonical(a))
        self.assertEqual(release["sequence"],18022)
        self.assertEqual(release["role_receipt"],m.sha(m.canonical(role)))
        self.assertEqual(release["resource_receipt"],m.sha(m.canonical(res)))
        self.assertEqual(len(set(release["principals"].values())),4)
        self.assertTrue(all(role[k] is False and res[k] is False for k in m.FLAGS))
        self.assertEqual(res["io_scope"],"OBSERVED_NEW_FILE_HIGH_WATER_DELTA_NOT_EXACT_IO")
        v["closure"]["sequence"]=18021
        with self.assertRaises(PermissionError):m.release_plan(p,v04,MANIFEST_SHA,"e"*64,m.canonical(v),m.canonical(a))

    def test_prior_preflight_bytes_charged_once(self):
        run=self.root/"control-pr06"
        sup=m.OwnerSupervisor(m.REPO,self.root,run,MANIFEST_SHA,"a"*64,{}, {},time.monotonic_ns(),1234)
        live,high=sup._measure()
        self.assertEqual((live,high),(0,1234))
        run.mkdir()
        m.write(run/"new.bin",b"abc")
        self.assertEqual(sup._measure(),(3,1237))
        self.assertEqual(sup._measure(),(3,1237))
        with self.assertRaises(PermissionError):
            m.OwnerSupervisor(m.REPO,self.root,run,MANIFEST_SHA,"a"*64,{}, {},time.monotonic_ns(),0)

    def monitor(self,stage,code,wall=3*m.NS,byte_bound=m.MIB):
        return m.monitor_stage([sys.executable,"-I","-S","-B","-c",code],os.environ.copy(),
            self.root,self.marker,self.seen,stage,wall,byte_bound,time.monotonic_ns(),sum(self.seen.values()))

    def test_observed_direct_process_and_post_exit_bytes(self):
        rss,th=m.observe(os.getpid())
        self.assertGreater(rss,0);self.assertGreater(th,0)
        r=self.monitor("synthetic_ok","from pathlib import Path; import time; Path('fixture.bin').write_bytes(b'x'*2048); time.sleep(.4)")
        self.assertEqual(r["status"],"COMPLETE")
        self.assertTrue(r["direct_process_exited"])
        self.assertGreater(r["samples"],0);self.assertGreaterEqual(r["high_water"],2048)
        self.assertEqual(r["exit_code"],0)
        self.assertEqual(len(r["log_sha256"]),3)
        live,high=m.measure(self.root,self.marker,self.seen)
        self.assertGreaterEqual(high,live)
        self.assertEqual(json.loads((self.root/"synthetic_ok.monitor.json").read_bytes()),r)

    def test_timeout_and_observed_output_breach_retained(self):
        r=self.monitor("synthetic_stop","import time; time.sleep(5)",wall=300_000_000)
        self.assertEqual(r["status"],"INVALID")
        self.assertTrue(r["direct_process_exited"])
        self.assertTrue((self.root/"synthetic_stop.monitor.json").is_file())
        r=self.monitor("synthetic_bytes","from pathlib import Path; import time; Path('oversize.bin').write_bytes(b'x'*4096); time.sleep(.4)",byte_bound=2048)
        self.assertEqual(r["status"],"INVALID")
        self.assertTrue(r["direct_process_exited"])
        self.assertTrue((self.root/"oversize.bin").is_file())

if __name__=="__main__":
    MANIFEST_SHA=sys.argv.pop(1)
    print("NO_MODEL NO_PRIVATE_CUSTODY NO_TEST",flush=True)
    unittest.main(verbosity=2)
