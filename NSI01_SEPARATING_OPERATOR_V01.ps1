[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$Root,
    [Parameter(Mandatory=$true)][string]$PackageCommit,
    [string]$OwnerGrantSha256,
    [switch]$PreflightOnly,
    [switch]$AdmitOneShot
)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
function Need([bool]$Ok,[string]$Reason) { if (-not $Ok) { throw $Reason } }
function HashFile([string]$Path) {
    return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()
}
function WriteNewJson([string]$Path,$Value) {
    $raw = [System.Text.UTF8Encoding]::new($false).GetBytes(($Value | ConvertTo-Json -Depth 32 -Compress))
    $f = [System.IO.File]::Open($Path,[System.IO.FileMode]::CreateNew,[System.IO.FileAccess]::Write,[System.IO.FileShare]::Read)
    try { $f.Write($raw,0,$raw.Length); $f.Flush($true) } finally { $f.Dispose() }
}
function BytesUnder([string]$Path) {
    if (-not (Test-Path -LiteralPath $Path)) { return [long]0 }
    $total = (Get-ChildItem -LiteralPath $Path -File -Recurse -Force | Measure-Object -Property Length -Sum).Sum
    if ($null -eq $total) { return [long]0 }
    return [long]$total
}
Need (($PreflightOnly.IsPresent -xor $AdmitOneShot.IsPresent)) 'SELECT_PREFLIGHT_ONLY_OR_EXPLICIT_OWNER_ONE_SHOT'
$Root = (Resolve-Path -LiteralPath $Root).Path
Need ($Root.StartsWith('D:\WORK\RESEARCH\',[StringComparison]::OrdinalIgnoreCase)) 'ROOT_OUTSIDE_RESEARCH'
Set-Location -LiteralPath $Root
$Manifest = 'NSI01_SEPARATING_MANIFEST_V01.json'
$ManifestHash = '0902ecb278eea718ecc09f28b883cb1b2e192e5e14f9428995456d96bb684ada'
$Operator = 'NSI01_SEPARATING_OPERATOR_V01.ps1'
$Grant = 'NSI01_SEPARATING_GRANT_V01.json'
Need ((Resolve-Path -LiteralPath $Operator).Path -eq (Resolve-Path -LiteralPath $PSCommandPath).Path) 'OPERATOR_PATH_MISMATCH'
Need ($PackageCommit -cmatch '^[0-9a-f]{40}$') 'PACKAGE_COMMIT_REQUIRED'
$Head = (git rev-parse HEAD).Trim()
Need ($LASTEXITCODE -eq 0 -and $Head -ceq $PackageCommit) 'PACKAGE_HEAD_MISMATCH'
$dirty = @(git status --porcelain --untracked-files=no)
Need ($LASTEXITCODE -eq 0 -and $dirty.Count -eq 0) 'TRACKED_SOURCE_DIRTY'
foreach ($p in @($Manifest,$Operator)) {
    $actual = (git hash-object --no-filters -- $p).Trim()
    Need ($LASTEXITCODE -eq 0) "PACKAGE_HASH_ERROR: $p"
    $expected = (git rev-parse "HEAD:$p").Trim()
    Need ($LASTEXITCODE -eq 0 -and $actual -ceq $expected) "PACKAGE_BYTES_MISMATCH: $p"
}
$OperatorHash = HashFile $Operator
Need ((HashFile $Manifest) -ceq $ManifestHash) 'MANIFEST_HASH_MISMATCH'
$m = Get-Content -LiteralPath $Manifest -Raw | ConvertFrom-Json
Need ($m.schema -ceq 'icc-nsi01-separating-proposal/1' -and
      $m.operation -ceq 'ICC_F5_NSI01_SEPARATING_CONTRACT_V01' -and
      $m.package_state -ceq 'PROPOSAL_LOCKED_NO_GRANT' -and
      $m.scientific_execution_authorized -eq $false -and
      $m.scientific_roster_locked -eq $true -and $m.train_locked -eq $true -and $m.test_locked -eq $true -and
      $m.limits.invocations -eq 1 -and $m.limits.retry -eq 0) 'PROPOSAL_SCOPE_MISMATCH'
foreach ($p in $m.source.PSObject.Properties) {
    Need ((HashFile $p.Name) -ceq $p.Value) "SOURCE_HASH_MISMATCH: $($p.Name)"
}
$lineage = (git hash-object --no-filters -- lineage.md).Trim()
Need ($LASTEXITCODE -eq 0 -and $lineage -ceq $m.lineage.blob) 'LINEAGE_MISMATCH'
$Python = $m.runtime.python_exe
Need ((HashFile $Python) -ceq $m.runtime.python_exe_sha256) 'PYTHON_HASH_MISMATCH'
$History = $m.historical.root
foreach ($p in $m.historical.files.PSObject.Properties) {
    Need ((HashFile (Join-Path $History $p.Name)) -ceq $p.Value) "HISTORICAL_CUSTODY_MISMATCH: $($p.Name)"
}
foreach ($p in $m.historical.parameters.PSObject.Properties) {
    $f = Join-Path $History ("checkpoint-B-" + $p.Name + "\parameters.bin")
    Need ((HashFile $f) -ceq $p.Value -and (Get-Item -LiteralPath $f).Length -eq 2448) "B306_MISMATCH: $($p.Name)"
}
$Run = Join-Path $Root $m.output.worker_root
$Outer = Join-Path $Root $m.output.operator_root
Need (-not (Test-Path -LiteralPath $Run) -and -not (Test-Path -LiteralPath $Outer)) 'ONE_SHOT_ALREADY_RESERVED_OR_ARTIFACT_EXISTS_NO_RETRY'
# Static/runtime identity preflight: no native model import, no roster, no forward.
# Environment variables are set before Python imports NumPy.
foreach ($k in @('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','PYTHONDONTWRITEBYTECODE')) {
    Set-Item -LiteralPath "Env:$k" -Value '1'
}
$probe = @'
import ast,hashlib,json,pathlib,platform,sys,struct,math
from pathlib import Path
def need(x,msg):
    if not x: raise RuntimeError(msg)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
m=json.loads(Path("NSI01_SEPARATING_MANIFEST_V01.json").read_bytes())
for p,h in m["source"].items():
    raw=Path(p).read_bytes()
    need(hashlib.sha256(raw).hexdigest()==h,p)
    ast.parse(raw,filename=p)
    compile(raw,p,"exec")
r=m["runtime"]
need(sha(sys.executable)==r["python_exe_sha256"],"Python hash")
need(platform.python_version()==r["python_version"],"Python version")
import numpy as np
import threadpoolctl as tc
from numpy._core import _multiarray_umath as ext
need(np.__version__==r["numpy_version"] and sha(ext.__file__)==r["numpy_extension_sha256"],"NumPy")
need(tc.__version__==r["threadpoolctl_version"] and sha(tc.__file__)==r["threadpoolctl_sha256"],"threadpoolctl")
for f in r["blas_libraries"]:
    need(sha(Path(np.__file__).parent.parent/"numpy.libs"/f["name"])==f["sha256"],"BLAS library")
with tc.threadpool_limits(limits=1):
    pools=tc.threadpool_info()
    need(bool(pools) and all(p["num_threads"]==1 for p in pools),"BLAS threads")
for key,digest in m["historical"]["parameters"].items():
    raw=(Path(m["historical"]["root"])/("checkpoint-B-"+key)/"parameters.bin").read_bytes()
    need(len(raw)==2448 and hashlib.sha256(raw).hexdigest()==digest and all(math.isfinite(v) for v in struct.unpack("<306d",raw)),"B306")
need("NSI01_MODEL_V01" not in sys.modules,"native model imported")
need("NSI01_SEPARATING_FLOW_V01" not in sys.modules,"worker imported")
print("SEPARATING_STATIC_RUNTIME_HISTORY_PREFLIGHT_PASS")
'@
$probe | & $Python -B -
Need ($LASTEXITCODE -eq 0) 'STATIC_RUNTIME_HISTORY_PREFLIGHT_FAILED'
if ($PreflightOnly) {
    Need (-not (Test-Path -LiteralPath $Grant)) 'PREFLIGHT_PROPOSAL_EXPECTS_NO_GRANT'
    Write-Output "SEPARATING_PACKAGE_PREFLIGHT_PASS COMMIT=$Head MANIFEST=$ManifestHash OPERATOR=$OperatorHash"
    Write-Output 'SCIENTIFIC_EXECUTION_LOCKED; MODEL_CALLS=0; UPDATES=0; ROSTER_ROWS=0'
    return
}
Need ($OwnerGrantSha256 -cmatch '^[0-9a-f]{64}$' -and (Test-Path -LiteralPath $Grant -PathType Leaf)) 'OWNER_GRANT_REQUIRED'
Need ((HashFile $Grant) -ceq $OwnerGrantSha256) 'OWNER_GRANT_HASH_MISMATCH'
$g = Get-Content -LiteralPath $Grant -Raw | ConvertFrom-Json
Need ($g.PSObject.Properties.Name.Count -eq 10 -and
      $g.schema -ceq 'icc-nsi01-separating-grant/1' -and $g.operation -ceq $m.operation -and
      $g.decision -ceq 'OWNER_APPROVED' -and
      $g.manifest_sha256 -ceq $ManifestHash -and $g.operator_sha256 -ceq $OperatorHash -and
      $g.roster -eq $true -and $g.train -eq $true -and $g.test_after_acquisition_closure -eq $true -and
      $g.invocations -eq 1 -and $g.retry -eq 0) 'OWNER_GRANT_SCOPE_MISMATCH'
# Outer one-shot reservation is distinct from the worker-owned directory.
# Never create the worker root here: run_scientific creates it exclusively.
$sw = [System.Diagnostics.Stopwatch]::StartNew()
New-Item -ItemType Directory -Path $Outer -ErrorAction Stop | Out-Null
$Lock = Join-Path $Outer 'one-shot.lock'
WriteNewJson $Lock ([ordered]@{package_commit=$Head; manifest_sha256=$ManifestHash; operator_sha256=$OperatorHash;
    grant_sha256=$OwnerGrantSha256; operation=$m.operation; invocations=1; retry=0})
$Stdout = Join-Path $Outer 'stdout.log'
$Stderr = Join-Path $Outer 'stderr.log'
$Terminal = Join-Path $Outer 'operator-terminal.json'
$proc=$null; $outFile=$null; $errFile=$null; $outCopy=$null; $errCopy=$null
$processTerminal=$false; $streamsComplete=$false; $timedOut=$false
$exitCode=$null; $worker=$null; $workerSeal=$null; $status='HOLD_TECHNICAL'; $reason='NOT_STARTED'
$peakRSS=[long]0; $peakThreads=0; $observations=0
try {
    $si=[System.Diagnostics.ProcessStartInfo]::new()
    $si.FileName=$Python
    $si.Arguments="-B -u NSI01_SEPARATING_FLOW_V01.py $ManifestHash $OwnerGrantSha256 $OperatorHash"
    $si.WorkingDirectory=$Root
    $si.UseShellExecute=$false
    $si.RedirectStandardOutput=$true
    $si.RedirectStandardError=$true
    $si.CreateNoWindow=$false
    foreach ($k in @('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','PYTHONDONTWRITEBYTECODE')) { $si.EnvironmentVariables[$k]='1' }
    $outFile=[System.IO.File]::Open($Stdout,[System.IO.FileMode]::CreateNew,[System.IO.FileAccess]::Write,[System.IO.FileShare]::Read)
    $errFile=[System.IO.File]::Open($Stderr,[System.IO.FileMode]::CreateNew,[System.IO.FileAccess]::Write,[System.IO.FileShare]::Read)
    $proc=[System.Diagnostics.Process]::new(); $proc.StartInfo=$si
    Need ($proc.Start()) 'PROCESS_START_FAILED'
    $retainedHandle=$proc.Handle
    $outCopy=$proc.StandardOutput.BaseStream.CopyToAsync($outFile)
    $errCopy=$proc.StandardError.BaseStream.CopyToAsync($errFile)
    while (-not $proc.WaitForExit(100)) {
        if ($sw.Elapsed.TotalSeconds -ge ($m.profile.wall - $m.profile.reserve)) {
            $timedOut=$true; throw 'OUTER_PRETERMINAL_WALL_LIMIT'
        }
        $observations++
        $peakRSS=[Math]::Max($peakRSS,[long]$proc.PeakWorkingSet64)
        $peakThreads=[Math]::Max($peakThreads,$proc.Threads.Count)
        Need ($peakRSS -le $m.limits.rss_bytes -and $peakThreads -le $m.limits.worker_threads) 'OUTER_RESOURCE_SAMPLE_LIMIT'
        Need (((BytesUnder $Run)+(BytesUnder $Outer)) -le ($m.profile.artifact-$m.profile.terminal_bytes)) 'COMBINED_ARTIFACT_LIMIT'
    }
    $processTerminal=$true
    $observedExit=$proc.ExitCode
    if ($null -ne $observedExit) { $exitCode=[int]$observedExit }
    $a=$outCopy.Wait(5000); $b=$errCopy.Wait(5000); $streamsComplete=$a -and $b
    $outFile.Flush($true); $errFile.Flush($true)
    $outFile.Dispose(); $outFile=$null; $errFile.Dispose(); $errFile=$null
    Need ($processTerminal -and -not $timedOut -and $null -ne $exitCode -and $exitCode -eq 0 -and $streamsComplete) 'INCOMPLETE_OR_NONZERO_WORKER_TERMINAL'
    Need ((Get-Item -LiteralPath $Stderr).Length -eq 0) 'UNEXPECTED_STDERR'
    $lines=@(Get-Content -LiteralPath $Stdout | Where-Object { $_.TrimStart().StartsWith('{') })
    Need ($lines.Count -eq 1) 'WORKER_JSON_RECEIPT_MISSING_OR_AMBIGUOUS'
    $worker=$lines[0] | ConvertFrom-Json
    Need ($worker.mode -ceq 'SCIENTIFIC') 'WRONG_WORKER_MODE'
    foreach ($key in @('updates','train_rows','native_rows','score_passes','hard_rows','reference_rows')) {
        Need ($worker.counts.$key -eq $m.limits.$key) "WORK_COUNTER_MISMATCH: $key"
    }
    Need ($worker.acquisitions -eq 6 -and $worker.snapshots -eq 12 -and
          $worker.verified_panels -eq 24 -and $worker.joins -eq 64080 -and
          $worker.peak_rss_bytes -le $m.limits.rss_bytes -and
          $worker.peak_threads -le $m.limits.worker_threads -and $worker.samples -eq 7322) 'WORKER_DENOMINATORS_OR_RESOURCE_MISMATCH'
    $workerLock=Get-Content -LiteralPath (Join-Path $Run 'one-shot.lock') -Raw | ConvertFrom-Json
    Need ($workerLock.manifest_sha256 -ceq $ManifestHash -and $workerLock.operator_sha256 -ceq $OperatorHash -and
          $workerLock.grant_sha256 -ceq $OwnerGrantSha256 -and $workerLock.retry -eq 0) 'WORKER_LOCK_BINDING'
    $WorkerTerminal=Join-Path $Run 'worker-terminal'
    $workerSeal=HashFile (Join-Path $WorkerTerminal 'seal.json')
    $seal=Get-Content -LiteralPath (Join-Path $WorkerTerminal 'seal.json') -Raw | ConvertFrom-Json
    Need ($seal.schema -ceq 'icc-cc03/seal/1' -and $seal.role -ceq 'control' -and $seal.principal -ceq 'procedural-control') 'WORKER_TERMINAL_SEAL_SCHEMA'
    foreach ($member in $seal.members) {
        Need ([System.IO.Path]::GetFileName($member.name) -ceq $member.name) 'WORKER_TERMINAL_MEMBER_NAME'
        $f=Join-Path $WorkerTerminal $member.name
        Need ((HashFile $f) -ceq $member.sha256 -and (Get-Item -LiteralPath $f).Length -eq $member.bytes) 'WORKER_TERMINAL_MEMBER_MISMATCH'
    }
    $sealed=Get-Content -LiteralPath (Join-Path $WorkerTerminal 'terminal.json') -Raw | ConvertFrom-Json
    Need (($sealed | ConvertTo-Json -Depth 32 -Compress) -ceq ($worker | ConvertTo-Json -Depth 32 -Compress)) 'STDOUT_SEALED_TERMINAL_MISMATCH'
    Need ((HashFile (Join-Path $Run 'journal.jsonl')) -ceq $worker.journal_sha256) 'JOURNAL_HASH_MISMATCH'
    Need ((HashFile (Join-Path $Run 'acquisition-closure\seal.json')) -ceq $worker.closure) 'CLOSURE_SEAL_MISMATCH'
    Need ((HashFile (Join-Path $Run 'test-release\seal.json')) -ceq $worker.test_release) 'TEST_RELEASE_SEAL_MISMATCH'
    Need ((HashFile (Join-Path $Run 'verification-outcome\seal.json')) -ceq $worker.outcome) 'OUTCOME_SEAL_MISMATCH'
    Need (@(Get-ChildItem -LiteralPath $Run -Directory -Force).Count -eq 75) 'ARTIFACT_INVENTORY_MISMATCH'
    foreach ($p in $m.source.PSObject.Properties) { Need ((HashFile $p.Name) -ceq $p.Value) "SOURCE_CHANGED: $($p.Name)" }
    Need ((HashFile $Manifest) -ceq $ManifestHash -and (HashFile $Operator) -ceq $OperatorHash -and (HashFile $Grant) -ceq $OwnerGrantSha256) 'PACKAGE_CHANGED'
    Need ($sw.Elapsed.TotalSeconds -lt $m.profile.wall -and ((BytesUnder $Run)+(BytesUnder $Outer)+65536) -le $m.profile.artifact) 'TERMINAL_RESERVE_EXCEEDED'
    $status='COMPLETE_SCIENTIFIC_EXECUTION'; $reason=$null
} catch {
    $reason=$_.Exception.Message
} finally {
    if ($null -ne $proc) {
        try {
            if (-not $proc.HasExited) { $proc.Kill() }
            $processTerminal=$proc.WaitForExit(5000)
            if ($processTerminal -and $null -eq $exitCode) {
                $observedExit=$proc.ExitCode
                if ($null -ne $observedExit) { $exitCode=[int]$observedExit }
            }
        } catch { $processTerminal=$false }
    }
    if ($null -ne $outCopy -and $null -ne $errCopy -and -not $streamsComplete) {
        try { $a=$outCopy.Wait(2000); $b=$errCopy.Wait(2000); $streamsComplete=$a -and $b } catch {}
    }
    if ($null -ne $outFile) { $outFile.Dispose() }
    if ($null -ne $errFile) { $errFile.Dispose() }
    if ($null -ne $proc) { $proc.Dispose() }
}
if (-not $processTerminal -or -not $streamsComplete -or $null -eq $exitCode -or $exitCode -ne 0 -or $timedOut -or $sw.Elapsed.TotalSeconds -ge $m.profile.wall) {
    $status='HOLD_TECHNICAL'
    if ($null -eq $reason) { $reason='OUTER_TERMINAL_INCOMPLETE' }
}
$receipt=[ordered]@{
    status=$status; reason=$reason; one_shot_consumed=$true; retry_authorized=$false
    package_commit=$Head; manifest_sha256=$ManifestHash; operator_sha256=$OperatorHash; grant_sha256=$OwnerGrantSha256
    outer_lock_sha256=(HashFile $Lock); process_terminal=$processTerminal; streams_complete=$streamsComplete
    timed_out=$timedOut; exit_code=$exitCode; elapsed_seconds=$sw.Elapsed.TotalSeconds
    outer_sample_count=$observations; outer_peak_rss_bytes=$peakRSS; outer_peak_threads=$peakThreads
    stdout_sha256=$(if (Test-Path -LiteralPath $Stdout) { HashFile $Stdout } else { $null })
    stderr_sha256=$(if (Test-Path -LiteralPath $Stderr) { HashFile $Stderr } else { $null })
    worker_terminal_seal=$workerSeal; worker=$worker
    combined_artifact_bytes_before_terminal=((BytesUnder $Run)+(BytesUnder $Outer))
}
WriteNewJson $Terminal $receipt
Write-Output "NSI01_SEPARATING_OPERATOR_TERMINAL $($receipt | ConvertTo-Json -Depth 32 -Compress)"
Write-Output "NSI01_SEPARATING_OPERATOR_SHA256 $(HashFile $Terminal)"
if ($status -ne 'COMPLETE_SCIENTIFIC_EXECUTION') { exit 1 }
exit 0
