"""Windows bounded runtime assurance: synthetic physical qualification only.
The Owner accepts sampled thread observations, not a hard thread-count cap.
No role identity or science grant is minted by this module.
"""
import json
import os
import time
from pathlib import Path
from cc03.evidence import canonical, sha, publish, seal_bytes, readback

MAX_THREADS = 4
MAX_RSS = 2 << 30
MAX_ARTIFACTS = 64 << 20
MAX_ACTIVE_NS = 1800 * 10**9
TERMINAL_RESERVE_NS = 60 * 10**9
# Conservative local observation freshness bound, subject to fixture qualification.
MAX_SAMPLE_GAP_NS = 250_000_000

class ObservationInvalid(RuntimeError):
    pass

class DurableJournal:
    """Exclusive, fsync/readback-checked append-only evidence in a trusted root.
    OS write isolation of the root is a separate admission prerequisite.
    """
    def __init__(self, path, byte_limit):
        if not 0 < byte_limit <= MAX_ARTIFACTS:
            raise ValueError("invalid journal allocation")
        self.path = Path(path)
        self.limit = byte_limit
        self.length = self.sequence = 0
        self.tail = "0"*64
        self.closed = False
        self.handle = self.path.open("xb")

    def append(self, event, record):
        if self.closed:
            raise ObservationInvalid("journal closed")
        raw = canonical({"sequence":self.sequence,"previous":self.tail,
                         "event":event,"record":record})
        if self.length+len(raw)>self.limit:
            raise ObservationInvalid("journal byte allocation")
        if self.handle.write(raw)!=len(raw):
            raise ObservationInvalid("short journal write")
        self.handle.flush()
        os.fsync(self.handle.fileno())
        with self.path.open("rb") as reader:
            reader.seek(self.length)
            if reader.read(len(raw)+1)!=raw:
                raise ObservationInvalid("journal readback")
        self.length+=len(raw)
        self.sequence+=1
        self.tail=sha(raw)
        return self.tail

    def close(self):
        self.closed=True
        self.handle.close()
        raw=self.path.read_bytes()
        if len(raw)!=self.length:
            raise ObservationInvalid("journal length changed")
        previous="0"*64
        for i,line in enumerate(raw.splitlines(keepends=True)):
            r=json.loads(line)
            if canonical(r)!=line or r["sequence"]!=i or r["previous"]!=previous:
                raise ObservationInvalid("journal chain mismatch")
            previous=sha(line)
        if previous!=self.tail or len(raw.splitlines())!=self.sequence:
            raise ObservationInvalid("journal tail mismatch")
        return sha(raw)

class SampleGuard:
    """Trusted supervisor consumes actual samples; a fixture may inject values.
    No assertion that short-lived excess threads between samples are excluded.
    """
    def __init__(self, journal, started_ns, gap_ns=MAX_SAMPLE_GAP_NS):
        if not 0<gap_ns<=MAX_SAMPLE_GAP_NS:
            raise ValueError("sample gap")
        self.journal=journal
        self.started=started_ns
        self.gap=gap_ns
        self.last={}
        self.invalid=False
        self.peak_threads=self.peak_rss=0

    def fail(self, reason):
        self.invalid=True
        self.journal.append("INVALID",{"reason":reason})
        raise ObservationInvalid(reason)

    def observe(self, origin, now, rss, threads, children):
        if self.invalid:
            raise ObservationInvalid("observation already invalid")
        if origin not in ("worker","supervisor") or any(type(x) is not int for x in (now,rss,threads)):
            self.fail("malformed sample")
        if not self.started<=now or now-self.started>=MAX_ACTIVE_NS-TERMINAL_RESERVE_NS:
            self.fail("active deadline")
        prev=self.last.get(origin,self.started)
        if now<prev or now-prev>self.gap:
            self.fail("observation gap")
        if not 0<threads<=MAX_THREADS or not 0<=rss<=MAX_RSS or children is not False:
            self.fail("resource breach")
        self.last[origin]=now
        self.peak_threads=max(self.peak_threads,threads)
        self.peak_rss=max(self.peak_rss,rss)
        # Keep bounded summary instead of writing every polling sample.

    def check_fresh(self, now):
        if self.invalid:
            raise ObservationInvalid("observation already invalid")
        if any(now-self.last.get(k,self.started)>self.gap for k in ("worker","supervisor")):
            self.fail("monitor missing or stale")

    def summary(self):
        return {"invalid":self.invalid,"peak_threads":self.peak_threads,
                "peak_rss":self.peak_rss,"last_ns":self.last,
                "hard_thread_cap":False}

def fixture(root):
    """Small synthetic data publication and resource-observation fault checks."""
    root=Path(root)
    root.mkdir()
    j=DurableJournal(root/"journal.jsonl",1<<20)
    j.append("START",{"fixture_only":True})
    g=SampleGuard(j,0)
    g.observe("worker",1,1024,4,False)
    g.observe("supervisor",2,2048,4,False)
    g.check_fresh(3)
    j.append("OBSERVED",g.summary())
    members={"dummy.bin":b"LC01 SYNTHETIC ONLY"}
    seal=seal_bytes(members,"fixture","fixture-not-os-principal",2,3,"fixture-only")
    publish(root/"seal",members,seal,4096)
    assert readback(root/"seal",seal,4096)==members
    j.append("SEALED",{"sha256":sha(seal)})
    digest=j.close()
    failures=[]
    for mode in ("breach","stale","malformed"):
        q=DurableJournal(root/(mode+".jsonl"),4096)
        guard=SampleGuard(q,0)
        try:
            if mode=="breach":
                guard.observe("worker",1,1024,5,False)
            elif mode=="stale":
                guard.check_fresh(MAX_SAMPLE_GAP_NS+1)
            else:
                guard.observe("supervisor",1,None,4,False)
        except ObservationInvalid:
            assert guard.invalid
            failures.append(mode)
        finally:
            q.close()
    assert len(failures)==3
    return {"fixture_only":True,"journal_sha256":digest,"seal_readback":True,
            "fault_paths_invalid":failures,"os_role_isolation":False,
            "live_transport_admitted":False,"scientific_forwards":0,
            "scientific_updates":0,"scientific_rosters":0}


def monitored_worker_fixture(root, mode):
    """Real contained no-model worker, dual observation, bounded terminal.
    Same Windows identity: no role isolation claim. The deliberate silence case
    tests loss of worker observations, not actual OS thread overrun.
    """
    import ctypes as C
    from ctypes import wintypes as W
    import queue
    import subprocess
    import sys
    import threading
    import psutil
    from lc01.qualify_supervised import win_api, win, Extended, MEM, THREAD_ENV
    if mode not in ("normal","silence"):
        raise ValueError("fixture mode")
    root=Path(root);root.mkdir()
    j=DurableJournal(root/"monitor.jsonl",1<<20)
    k=win_api();job=None;p=None;reader=None;released=False
    guard=None;status="INVALID";reason=None;outer=inner=0
    out=queue.Queue(maxsize=64)
    start=time.monotonic_ns()
    child_code = """
import sys,time,json
from lc01.qualify_supervised import WorkerResourceProbe
probe=WorkerResourceProbe()
print('READY',flush=True)
if sys.stdin.buffer.read(1)!=b'G':raise SystemExit(2)
for i in range(12):
 rss,n,children=probe.read()
 print(json.dumps([time.monotonic_ns(),rss,n,children]),flush=True)
 if sys.argv[1]=='silence' and i==2:
  time.sleep(2)
 time.sleep(.04)
print('DONE',flush=True)
"""
    def drain():
        try:
            for raw in iter(p.stdout.readline,b""):
                if len(raw)>512:
                    out.put_nowait(("ERROR","oversize line"));return
                out.put_nowait(("LINE",raw.decode("ascii").strip()))
            out.put_nowait(("EOF",None))
        except Exception:
            try:out.put_nowait(("ERROR","reader lost"))
            except queue.Full:pass

    try:
        job=k.CreateJobObjectW(None,None);win(job,"job create")
        lim=Extended();flags=0x8|0x100|0x200|0x2000
        lim.BasicLimitInformation.LimitFlags=flags
        lim.BasicLimitInformation.ActiveProcessLimit=1
        lim.ProcessMemoryLimit=lim.JobMemoryLimit=MEM
        win(k.SetInformationJobObject(job,9,C.byref(lim),C.sizeof(lim)),"job limits")
        check=Extended()
        win(k.QueryInformationJobObject(job,9,C.byref(check),C.sizeof(check),None),"job readback")
        if not (check.BasicLimitInformation.LimitFlags&flags==flags and check.BasicLimitInformation.ActiveProcessLimit==1 and check.JobMemoryLimit==MEM and check.ProcessMemoryLimit==MEM):
            raise ObservationInvalid("job readback mismatch")
        env=os.environ.copy();env.update(THREAD_ENV)
        p=subprocess.Popen([sys.executable,"-B","-u","-c",child_code,mode],
            stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=env)
        h=W.HANDLE(int(p._handle));win(k.AssignProcessToJobObject(job,h),"job assign")
        member=W.BOOL();win(k.IsProcessInJob(h,job,C.byref(member)),"job member")
        if not member.value:raise ObservationInvalid("job membership")
        win(k.SetProcessWorkingSetSizeEx(h,1<<20,MEM,4),"working set cap")
        low=C.c_size_t();high=C.c_size_t();ws=W.DWORD()
        win(k.GetProcessWorkingSetSizeEx(h,C.byref(low),C.byref(high),C.byref(ws)),"working set readback")
        if high.value!=MEM or not ws.value&4:raise ObservationInvalid("working set readback")
        q=psutil.Process(p.pid)
        reader=threading.Thread(target=drain,daemon=True);reader.start()
        kind,line=out.get(timeout=3)
        if (kind,line)!=("LINE","READY"):raise ObservationInvalid("worker readiness")
        j.append("CONTAINMENT",{"pid":p.pid,"active_processes":1,"commit_bytes":MEM,"working_set_bytes":MEM})
        guard=SampleGuard(j,time.monotonic_ns())
        info=q.memory_info()
        guard.observe("supervisor",time.monotonic_ns(),max(info.rss,getattr(info,"peak_wset",info.rss)),q.num_threads(),bool(q.children()))
        outer+=1
        p.stdin.write(b"G");p.stdin.flush();p.stdin.close();released=True
        done=False
        while not done:
            now=time.monotonic_ns()
            if now-start>6*10**9:guard.fail("fixture deadline")
            if p.poll() is None:
                try:
                    info=q.memory_info()
                    guard.observe("supervisor",time.monotonic_ns(),max(info.rss,getattr(info,"peak_wset",info.rss)),q.num_threads(),bool(q.children()))
                    outer+=1
                except psutil.NoSuchProcess:
                    if p.poll() is None:raise
            while True:
                try:kind,line=out.get_nowait()
                except queue.Empty:break
                if kind=="ERROR":guard.fail("reader lost")
                if kind=="EOF":
                    if not done:guard.fail("missing worker terminal")
                    break
                if line=="DONE":
                    guard.check_fresh(time.monotonic_ns())
                    done=True;break
                stamp,rss,n,children=json.loads(line)
                guard.observe("worker",stamp,rss,n,children)
                inner+=1
            guard.check_fresh(time.monotonic_ns())
            if not done:time.sleep(.01)
        if p.wait(timeout=1)!=0 or inner!=12 or outer==0:guard.fail("worker terminal mismatch")
        status="PASS_SCOPED"
    except Exception as exc:
        reason=str(exc)
        status="INVALID"
        if guard and not guard.invalid:
            guard.invalid=True
            j.append("INVALID",{"reason":reason})
    finally:
        if p is not None and p.poll() is None:
            win(k.TerminateJobObject(job,125),"fixture stop")
            p.wait(timeout=3)
        if job:win(k.CloseHandle(job),"job close")
        if reader:reader.join(timeout=1)
        terminal={"status":status,"reason":reason,"mode":mode,"released":released,
                  "direct_worker_terminal":p is not None and p.poll() is not None,
                  "worker_exit":p.returncode if p else None,"worker_samples":inner,
                  "supervisor_samples":outer,"observations":guard.summary() if guard else None,
                  "os_role_isolation":False,"no_model":True}
        j.append("TERMINAL",terminal)
        terminal["journal_sha256"]=j.close()
    return terminal
