"""One bounded LC01 synthetic fixture invocation on Windows. No scientific entrypoint.
Run with pinned Python: python -B -m lc01.qualify_supervised MANIFEST SHA256.
OS memory/process bounds, deadline, configured BLAS worker cap, sampled OS threads;
this does not attest adversarial isolation or scientific resource feasibility.
"""
import ctypes as C
from ctypes import wintypes as W
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import threading
import time

MEM = 1 << 30  # conservative sub-cap, approved worker RSS ceiling is 2 GiB
LOG = 1 << 20
LIMIT = 120
RESERVE = 15
THREAD_ENV = {k:"1" for k in (
    "OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS","BLIS_NUM_THREADS")}
THREAD_ENV["PYTHONDONTWRITEBYTECODE"]="1"


def require(ok, why):
    if not ok:
        raise RuntimeError(why)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def bind(manifest, expected):
    require(sha(manifest)==expected,"manifest SHA mismatch")
    m=json.loads(Path(manifest).read_text(encoding="utf-8"))
    require(m["qualification"]["fixture_seed"]==907,"fixture identity")
    require(m["scientific_envelope"]["authorized_execution"] is False,"science must remain locked")
    require(sha(sys.executable)==m["runtime"]["python_exe_sha256"],"interpreter hash mismatch")
    for f in m["source"]:
        p=Path(f["path"])
        require(p.is_file() and not p.is_symlink() and sha(p)==f["sha256"],"source mismatch: "+str(p))
    return m


class Basic(C.Structure):
    _fields_=[("PerProcessUserTimeLimit",C.c_longlong),("PerJobUserTimeLimit",C.c_longlong),
        ("LimitFlags",W.DWORD),("MinimumWorkingSetSize",C.c_size_t),
        ("MaximumWorkingSetSize",C.c_size_t),("ActiveProcessLimit",W.DWORD),
        ("Affinity",C.c_size_t),("PriorityClass",W.DWORD),("SchedulingClass",W.DWORD)]


class IO(C.Structure):
    _fields_=[(n,C.c_ulonglong) for n in ("ReadOperationCount","WriteOperationCount",
        "OtherOperationCount","ReadTransferCount","WriteTransferCount","OtherTransferCount")]


class Extended(C.Structure):
    _fields_=[("BasicLimitInformation",Basic),("IoInfo",IO),
        ("ProcessMemoryLimit",C.c_size_t),("JobMemoryLimit",C.c_size_t),
        ("PeakProcessMemoryUsed",C.c_size_t),("PeakJobMemoryUsed",C.c_size_t)]


def win_api():
    k=C.WinDLL("kernel32",use_last_error=True)
    specs={
        "CreateJobObjectW":([C.c_void_p,W.LPCWSTR],W.HANDLE),
        "SetInformationJobObject":([W.HANDLE,C.c_int,C.c_void_p,W.DWORD],W.BOOL),
        "QueryInformationJobObject":([W.HANDLE,C.c_int,C.c_void_p,W.DWORD,C.c_void_p],W.BOOL),
        "AssignProcessToJobObject":([W.HANDLE,W.HANDLE],W.BOOL),
        "IsProcessInJob":([W.HANDLE,W.HANDLE,C.POINTER(W.BOOL)],W.BOOL),
        "SetProcessWorkingSetSizeEx":([W.HANDLE,C.c_size_t,C.c_size_t,W.DWORD],W.BOOL),
        "GetProcessWorkingSetSizeEx":([W.HANDLE,C.POINTER(C.c_size_t),C.POINTER(C.c_size_t),C.POINTER(W.DWORD)],W.BOOL),
        "TerminateJobObject":([W.HANDLE,W.UINT],W.BOOL),
        "CloseHandle":([W.HANDLE],W.BOOL)}
    for name,(args,ret) in specs.items():
        f=getattr(k,name);f.argtypes=args;f.restype=ret
    return k


def win(ok, name):
    if not ok:
        raise OSError(C.get_last_error(),name)



class ProcessEntry(C.Structure):
    _fields_=[("dwSize",W.DWORD),("cntUsage",W.DWORD),("th32ProcessID",W.DWORD),
        ("th32DefaultHeapID",C.c_size_t),("th32ModuleID",W.DWORD),
        ("cntThreads",W.DWORD),("th32ParentProcessID",W.DWORD),
        ("pcPriClassBase",W.LONG),("dwFlags",W.DWORD),("szExeFile",W.WCHAR*260)]


class ProcessMemory(C.Structure):
    _fields_=[("cb",W.DWORD),("PageFaultCount",W.DWORD),
        *[(name,C.c_size_t) for name in ("PeakWorkingSetSize","WorkingSetSize",
            "QuotaPeakPagedPoolUsage","QuotaPagedPoolUsage","QuotaPeakNonPagedPoolUsage",
            "QuotaNonPagedPoolUsage","PagefileUsage","PeakPagefileUsage")]]


class WorkerResourceProbe:
    """Read current worker RSS/thread count via Win32, without importing psutil.
    Child-process cap is enforced by the existing Job Object and supervisor.
    This is sampled observation, not a hard OS thread-count cap.
    """
    def __init__(self):
        self.k=win_api()
        k=self.k
        specs={
            "GetCurrentProcess":([],W.HANDLE),
            "K32GetProcessMemoryInfo":([W.HANDLE,C.POINTER(ProcessMemory),W.DWORD],W.BOOL),
            "CreateToolhelp32Snapshot":([W.DWORD,W.DWORD],W.HANDLE),
            "Process32FirstW":([W.HANDLE,C.POINTER(ProcessEntry)],W.BOOL),
            "Process32NextW":([W.HANDLE,C.POINTER(ProcessEntry)],W.BOOL)}
        for name,(args,ret) in specs.items():
            f=getattr(k,name);f.argtypes=args;f.restype=ret
        self.handle=k.GetCurrentProcess()
        self.pid=os.getpid()

    def read(self):
        k=self.k
        mem=ProcessMemory();mem.cb=C.sizeof(mem)
        win(k.K32GetProcessMemoryInfo(self.handle,C.byref(mem),C.sizeof(mem)),"K32GetProcessMemoryInfo")
        snap=k.CreateToolhelp32Snapshot(0x2,0)
        win(snap not in (None,C.c_void_p(-1).value),"CreateToolhelp32Snapshot")
        found=None;children=False
        try:
            entry=ProcessEntry();entry.dwSize=C.sizeof(entry)
            ok=k.Process32FirstW(snap,C.byref(entry))
            win(ok,"Process32FirstW")
            while ok:
                if entry.th32ProcessID==self.pid:
                    found=int(entry.cntThreads)
                if entry.th32ParentProcessID==self.pid:
                    children=True
                ok=k.Process32NextW(snap,C.byref(entry))
            require(C.get_last_error()==18,"incomplete process snapshot")
        finally:
            win(k.CloseHandle(snap),"CloseHandle snapshot")
        require(found is not None and found>0,"worker absent from process snapshot")
        return int(mem.WorkingSetSize),found,children


def worker(manifest,digest):
    # Wait for parent to configure and read back OS resource limits.
    require(sys.stdin.buffer.read(1)==b"G","worker not released")
    m=bind(manifest,digest)
    require(all(os.environ.get(k)==v for k,v in THREAD_ENV.items()),"thread environment")
    require("psutil" not in sys.modules,"psutil forbidden in worker")
    import numpy as np
    from numpy._core import _multiarray_umath as ext
    from threadpoolctl import threadpool_limits,threadpool_info
    require(np.__version__==m["runtime"]["numpy_version"],"NumPy version")
    require(sha(ext.__file__)==m["runtime"]["numpy_extension_sha256"],"NumPy extension hash")
    lib_dir=Path(np.__file__).parent.parent/"numpy.libs"
    for f in m["runtime"]["blas_libraries"]:
        require(sha(lib_dir/f["name"])==f["sha256"],"library hash")
    proc=WorkerResourceProbe()
    counts={"rows":0,"gradient_batches":0,"adam_transitions":0,"initializations":0,
            "scientific_seeds_instantiated":0,"scientific_rosters":0,
            "scientific_forwards":0,"scientific_updates":0}
    peak={"rss":0,"threads":0}
    def progress(stage):
        print("LC01_PROGRESS "+json.dumps({"stage":stage,"counts":counts,"peak_observed":peak}),flush=True)
    def observe():
        require("psutil" not in sys.modules,"psutil forbidden in worker")
        rss,n,children=proc.read()
        peak["rss"]=max(peak["rss"],rss);peak["threads"]=max(peak["threads"],n)
        require(rss<=MEM and n<=4 and not children,"worker resource violation")
    with threadpool_limits(limits=1):
        pools=threadpool_info()
        require(bool(pools) and all(x.get("num_threads")==1 for x in pools),"BLAS thread cap not verified")
        observe()
        progress("runtime_ready")
        from lc01 import model,custodian
        old_forward=model._forward
        old_gradient=model.loss_gradient
        old_adam=model.adam
        old_init=model.initialize
        def forward(arm,theta,X):
            observe()
            require(len(X)==3 and counts["rows"]+len(X)<=5220,"synthetic row cap")
            counts["rows"]+=len(X)
            if counts["rows"]%300==0:progress("forward_reserved")
            return old_forward(arm,theta,X)
        def gradient(arm,theta,X,y):
            require(counts["gradient_batches"]<1738,"synthetic gradient cap")
            counts["gradient_batches"]+=1
            return old_gradient(arm,theta,X,y)
        def adam(*args,**kwargs):
            require(counts["adam_transitions"]<2,"synthetic transition cap")
            counts["adam_transitions"]+=1
            return old_adam(*args,**kwargs)
        def init(arm,seed):
            require(seed==907,"scientific seed forbidden")
            counts["initializations"]+=1
            return old_init(arm,seed)
        def deny(*args,**kwargs):
            raise PermissionError("scientific roster or draw forbidden")
        model._forward=forward;model.loss_gradient=gradient
        model.adam=adam;model.initialize=init
        for name in ("roster","commitment","table_assignment","train_payload"):
            setattr(custodian,name,deny)
        import unittest
        from lc01 import qualify
        suite=unittest.defaultTestLoader.loadTestsFromTestCase(qualify.SyntheticQualification)
        require(suite.countTestCases()==7,"fixture group count")
        class JournalResult(unittest.TextTestResult):
            def startTest(self,test):
                progress("begin:"+test.id())
                super().startTest(test)
            def stopTest(self,test):
                super().stopTest(test)
                progress("end:"+test.id())
        result=unittest.TextTestRunner(stream=sys.stdout,verbosity=2,resultclass=JournalResult).run(suite)
        observe()
        ok=result.wasSuccessful() and result.testsRun==7 and counts["rows"]==5220 and counts["gradient_batches"]==1738 and counts["adam_transitions"]==2
        print("LC01_WORKER_TERMINAL "+json.dumps({"tests_run":result.testsRun,
            "failures":len(result.failures),"errors":len(result.errors),"skipped":len(result.skipped),
            "ok":ok,"counts":counts,"peak_observed":peak,
            "blas_pools":[{"internal_api":x.get("internal_api"),"num_threads":x.get("num_threads")} for x in pools]}),flush=True)
        return 0 if ok else 1


def supervise(manifest,digest):
    start=time.monotonic()
    released=False;proc=None;job=None;k=None;reader=None;chunks=[];size=0;overflow=False
    observations=0;peak_rss=0;peak_threads=0;receipt={}
    try:
        require(os.name=="nt","Windows qualification only")
        bind(manifest,digest)
        import psutil
        k=win_api()
        job=k.CreateJobObjectW(None,None);win(job,"CreateJobObjectW")
        limits=Extended()
        # Active process cap 1, process/job commit cap, kill on last handle close.
        flags=0x8|0x100|0x200|0x2000
        limits.BasicLimitInformation.LimitFlags=flags
        limits.BasicLimitInformation.ActiveProcessLimit=1
        limits.ProcessMemoryLimit=limits.JobMemoryLimit=MEM
        win(k.SetInformationJobObject(job,9,C.byref(limits),C.sizeof(limits)),"SetInformationJobObject")
        read=Extended()
        win(k.QueryInformationJobObject(job,9,C.byref(read),C.sizeof(read),None),"QueryInformationJobObject")
        require(read.BasicLimitInformation.LimitFlags&flags==flags and
            read.BasicLimitInformation.ActiveProcessLimit==1 and read.ProcessMemoryLimit==MEM
            and read.JobMemoryLimit==MEM,"job limit readback")
        env=os.environ.copy();env.update(THREAD_ENV)
        proc=subprocess.Popen([sys.executable,"-B","-u","-m","lc01.qualify_supervised",
            manifest,digest,"--worker"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,env=env,shell=False)
        handle=W.HANDLE(int(proc._handle))
        win(k.AssignProcessToJobObject(job,handle),"AssignProcessToJobObject")
        member=W.BOOL()
        win(k.IsProcessInJob(handle,job,C.byref(member)),"IsProcessInJob")
        require(bool(member.value),"worker not contained")
        win(k.SetProcessWorkingSetSizeEx(handle,1<<20,MEM,0x4),"SetProcessWorkingSetSizeEx")
        low=C.c_size_t();high=C.c_size_t();ws_flags=W.DWORD()
        win(k.GetProcessWorkingSetSizeEx(handle,C.byref(low),C.byref(high),C.byref(ws_flags)),"GetProcessWorkingSetSizeEx")
        require(high.value==MEM and ws_flags.value&0x4,"hard WS cap readback")
        child=psutil.Process(proc.pid)
        require(child.num_threads()<=4 and child.memory_info().rss<=MEM,"worker prelaunch resource bound")
        def drain():
            nonlocal size,overflow
            while True:
                data=proc.stdout.read(4096)
                if not data:break
                if size+len(data)>LOG:
                    overflow=True
                else:
                    chunks.append(data);size+=len(data)
        reader=threading.Thread(target=drain,daemon=True);reader.start()
        receipt["configured_limits"]={"memory_commit_bytes":MEM,"hard_working_set_bytes":MEM,
            "active_processes":1,"worker_blas_threads":1,"wall_seconds":LIMIT-RESERVE,
            "log_bytes":LOG,"hard_os_thread_count_limit":False}
        require(time.monotonic()-start<LIMIT-RESERVE,"prelaunch deadline")
        proc.stdin.write(b"G");proc.stdin.flush();proc.stdin.close();released=True
        while proc.poll() is None:
            require(time.monotonic()-start<LIMIT-RESERVE and not overflow,"preventive terminal stop")
            try:
                info=child.memory_info()
                peak_rss=max(peak_rss,info.rss,getattr(info,"peak_wset",info.rss))
                peak_threads=max(peak_threads,child.num_threads())
                observations+=1
                require(peak_rss<=MEM and peak_threads<=4 and not child.children(),"worker resource breach")
            except psutil.NoSuchProcess:
                if proc.poll() is None:raise
            time.sleep(.01)
        reader.join(timeout=5)
        require(not reader.is_alive() and not overflow,"log drain or bound")
        result=b"".join(chunks).decode("utf-8",errors="replace")
        marker=[line[len("LC01_WORKER_TERMINAL "):] for line in result.splitlines() if line.startswith("LC01_WORKER_TERMINAL ")]
        worker_result=json.loads(marker[0]) if len(marker)==1 else None
        receipt.update(exit_code=proc.returncode,worker_terminal=worker_result,
            status="PASS_SCOPED" if proc.returncode==0 and worker_result and worker_result["ok"] and observations>0 else "FAIL_OR_INVALID")
        # All captured bytes are emitted exactly once in finally, including failure.
    except BaseException as exc:
        receipt.update(status="HOLD_PRELAUNCH" if not released else "INVALID_OR_STOP",reason=f"{type(exc).__name__}: {exc}")
    finally:
        if proc is not None and proc.poll() is None:
            if job and k:k.TerminateJobObject(job,125)
            if proc.poll() is None:proc.kill()
            try:proc.wait(timeout=5)
            except subprocess.TimeoutExpired:receipt["status"]="TERMINAL_UNVERIFIED"
        if job and k:k.CloseHandle(job)
        if reader is not None:reader.join(timeout=2)
        captured=b"".join(chunks)
        result=captured.decode("utf-8",errors="replace")
        if result:print(result,end="" if result.endswith("\n") else "\n",flush=True)
        progress_lines=[line[len("LC01_PROGRESS "):] for line in result.splitlines() if line.startswith("LC01_PROGRESS ")]
        last_progress=None
        for line in progress_lines:
            try:last_progress=json.loads(line)
            except ValueError:pass
        receipt.update(captured_log_sha256=hashlib.sha256(captured).hexdigest(),
            captured_log_complete=(reader is not None and not reader.is_alive() and not overflow),
            last_worker_progress=last_progress,counts_authoritative=("worker_terminal" in receipt and receipt["worker_terminal"] is not None),
            released=released,elapsed_seconds=time.monotonic()-start,
            direct_worker_terminal=proc is None or proc.poll() is not None,
            observed_peak_rss=peak_rss,observed_peak_threads=peak_threads,
            observations=observations,captured_log_bytes=size,
            scientific_train_authorized=False,scientific_test_authorized=False,
            full_scientific_physical_assurance=False)
        if receipt["elapsed_seconds"]>LIMIT or not receipt["direct_worker_terminal"] or (released and not receipt["captured_log_complete"]):
            receipt["status"]="INVALID"
        print("LC01_SUPERVISOR_TERMINAL "+json.dumps(receipt,sort_keys=True),flush=True)
    return 0 if receipt["status"]=="PASS_SCOPED" else 2


if __name__=="__main__":
    if len(sys.argv)==4 and sys.argv[3]=="--worker":
        sys.exit(worker(sys.argv[1],sys.argv[2]))
    if len(sys.argv)==3:
        sys.exit(supervise(sys.argv[1],sys.argv[2]))
    raise SystemExit("exact manifest path and SHA256 required")
