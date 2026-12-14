[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$Root,[switch]$AdmitOneShot)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
if (-not $AdmitOneShot) { throw 'EXPLICIT_OWNER_SYNTHETIC_ONE_SHOT_REQUIRED' }
$Root = (Resolve-Path -LiteralPath $Root).Path
if (-not $Root.StartsWith('D:\WORK\RESEARCH\', [StringComparison]::OrdinalIgnoreCase)) { throw 'ROOT_OUTSIDE_RESEARCH_WORKSPACE' }
Set-Location -LiteralPath $Root
$Manifest = 'NSI01_I04_MANIFEST_V02.json'
$ManifestHash = '90f462b808211a2dfbce24ec91f6206b188f57fe882f2deec5ba25825f83d1d1'
function HashFile([string]$Path) { return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant() }
if ((HashFile $Manifest) -ne $ManifestHash) { throw 'MANIFEST_HASH_MISMATCH' }
$m = Get-Content -Raw -LiteralPath $Manifest | ConvertFrom-Json
if ($m.profile.mode -ne 'SYNTHETIC' -or $m.scientific_execution_authorized -ne $false -or $m.scientific_roster_locked -ne $true -or $m.train_locked -ne $true -or $m.test_locked -ne $true -or $m.limits.fixture_invocations -ne 1 -or $m.limits.retry -ne 0) { throw 'ADMISSION_SCOPE_MISMATCH' }
foreach ($p in $m.source.PSObject.Properties) {
    if ((HashFile $p.Name) -ne $p.Value) { throw "SOURCE_HASH_MISMATCH: $($p.Name)" }
}
$Python = $m.runtime.python_exe
if ((HashFile $Python) -ne $m.runtime.python_exe_sha256) { throw 'PYTHON_HASH_MISMATCH' }
# Verify prior attempt custody; never remove or reuse its allocation.
if ((HashFile 'NSI01_I04_MANIFEST_V01.json') -ne $m.successor.parent_manifest_sha256 -or (HashFile 'NSI01_I04_FLOW_V01.py') -ne $m.successor.parent_flow_sha256 -or (HashFile 'NSI01_I04_OPERATOR_V01.ps1') -ne $m.successor.parent_operator_sha256) { throw 'PARENT_SOURCE_CUSTODY_MISMATCH' }
$ParentTerminal = 'diagnostics\ICC_F5_NSI01_I04_E2E_V01\operator-terminal.json'
if ((HashFile $ParentTerminal) -ne $m.successor.parent_terminal_sha256) { throw 'PARENT_TERMINAL_CUSTODY_MISMATCH' }
$parent = Get-Content -Raw -LiteralPath $ParentTerminal | ConvertFrom-Json
if ($parent.one_shot_consumed -ne $true -or $parent.retry_authorized -ne $false) { throw 'PARENT_ATTEMPT_STATE_MISMATCH' }
$RunRel = 'diagnostics\ICC_F5_NSI01_I04_E2E_V02'
$Run = Join-Path $Root $RunRel
if (Test-Path -LiteralPath $Run) { throw 'ONE_SHOT_ALREADY_RESERVED_OR_ARTIFACT_EXISTS; NO RETRY' }
$utf8 = [System.Text.UTF8Encoding]::new($false)
# Syntax-only preflight: compile source bytes without importing or invoking any model.
& $Python -B -c "import ast,json,pathlib,ctypes; assert ctypes.windll.kernel32.GetConsoleCP()!=0, 'OWNER_CONSOLE_REQUIRED'; m=json.loads(pathlib.Path('NSI01_I04_MANIFEST_V02.json').read_bytes()); [ast.parse(pathlib.Path(p).read_bytes(),filename=p) for p in m['source'] if p.endswith('.py')]; print('I04_STATIC_SYNTAX_AND_CONSOLE_PREFLIGHT_PASS')"
if ($LASTEXITCODE -ne 0) { throw 'STATIC_SYNTAX_PREFLIGHT_FAILED' }
# New directory and exclusive lock are created only once, before launching the worker.
New-Item -ItemType Directory -Path $Run -ErrorAction Stop | Out-Null
$Lock = Join-Path $Run 'one-shot.lock'
$lockRecord = [ordered]@{
    admission = 'OWNER_ADMITTED_SYNTHETIC_I04_ONE_SHOT'
    manifest_sha256 = $ManifestHash
    operator_sha256 = HashFile $PSCommandPath
    scientific_roster = $false
    scientific_train = $false
    scientific_test = $false
    retry = 0
    parent_terminal_sha256 = $m.successor.parent_terminal_sha256
    console_inheritance = $true
    created_utc = [DateTime]::UtcNow.ToString('o')
}
$lockBytes = $utf8.GetBytes(($lockRecord | ConvertTo-Json -Depth 8 -Compress))
$lf = [System.IO.File]::Open($Lock,[System.IO.FileMode]::CreateNew,[System.IO.FileAccess]::Write,[System.IO.FileShare]::Read)
try { $lf.Write($lockBytes,0,$lockBytes.Length); $lf.Flush($true) } finally { $lf.Dispose() }
$Stdout = Join-Path $Run 'stdout.log'
$Stderr = Join-Path $Run 'stderr.log'
$Outer = Join-Path $Run 'operator-terminal.json'
$proc = $null; $outFile = $null; $errFile = $null; $outCopy = $null; $errCopy = $null
$exitCode = $null; $processTerminal = $false; $timedOut = $false; $streamsComplete = $false
$worker = $null; $status = 'HOLD_TECHNICAL'; $reason = 'NOT_STARTED'; $workerSeal = $null
$sw = [System.Diagnostics.Stopwatch]::StartNew()
try {
    $si = [System.Diagnostics.ProcessStartInfo]::new()
    $si.FileName = $Python
    $si.Arguments = "-B -u NSI01_I04_FLOW_V02.py $Manifest $ManifestHash $RunRel"
    $si.WorkingDirectory = $Root
    $si.UseShellExecute = $false
    $si.RedirectStandardOutput = $true
    $si.RedirectStandardError = $true
    $si.CreateNoWindow = $false
    foreach ($k in @('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','PYTHONDONTWRITEBYTECODE')) { $si.EnvironmentVariables[$k] = '1' }
    $outFile = [System.IO.File]::Open($Stdout,[System.IO.FileMode]::CreateNew,[System.IO.FileAccess]::Write,[System.IO.FileShare]::Read)
    $errFile = [System.IO.File]::Open($Stderr,[System.IO.FileMode]::CreateNew,[System.IO.FileAccess]::Write,[System.IO.FileShare]::Read)
    $proc = [System.Diagnostics.Process]::new()
    $proc.StartInfo = $si
    if (-not $proc.Start()) { throw 'PROCESS_START_FAILED' }
    # Force retention of the process handle before it can terminate. No Refresh().
    $processHandle = $proc.Handle
    $outCopy = $proc.StandardOutput.BaseStream.CopyToAsync($outFile)
    $errCopy = $proc.StandardError.BaseStream.CopyToAsync($errFile)
    $processTerminal = $proc.WaitForExit([int](($m.profile.wall - 5) * 1000))
    if (-not $processTerminal) {
        $timedOut = $true
        try { $proc.Kill() } catch {}
        $processTerminal = $proc.WaitForExit(5000)
    }
    if ($processTerminal) { $observedExit = $proc.ExitCode; if ($null -ne $observedExit) { $exitCode = [int]$observedExit } }
    $streamsComplete = $outCopy.Wait(5000) -and $errCopy.Wait(5000)
    $outFile.Flush($true); $errFile.Flush($true)
    $outFile.Dispose(); $outFile = $null
    $errFile.Dispose(); $errFile = $null
    $lines = @(Get-Content -LiteralPath $Stdout | Where-Object { $_.StartsWith('NSI01_I04_TERMINAL ') })
    if ($lines.Count -eq 1) { $worker = $lines[0].Substring('NSI01_I04_TERMINAL '.Length) | ConvertFrom-Json }
    if (-not $processTerminal -or $timedOut -or $null -eq $exitCode -or $exitCode -ne 0 -or -not $streamsComplete) { throw 'PROCESS_TERMINAL_INCOMPLETE_OR_NONZERO' }
    if ($null -eq $worker -or $worker.status -ne 'PASS_SCOPED_SYNTHETIC_INTEGRATION') { throw 'WORKER_RECEIPT_MISSING_OR_NOT_PASS' }
    if ($worker.mode -ne 'SYNTHETIC' -or $worker.scientific_roster -ne $false -or $worker.scientific_forwards -ne 0 -or $worker.scientific_updates -ne 0) { throw 'SCIENTIFIC_SCOPE_VIOLATION' }
    if ($worker.counts.updates -ne $m.limits.updates -or $worker.counts.train_rows -ne $m.limits.train_rows -or $worker.counts.native_rows -ne $m.limits.native_rows -or $worker.counts.hard_rows -gt $m.limits.hard_rows_max -or $worker.counts.reference_rows -ne $m.limits.reference_rows -or $worker.counts.score_passes -ne $m.limits.score_passes) { throw 'WORK_COUNTER_MISMATCH' }
    if ($worker.snapshots -ne 18 -or $worker.acquisition_terminals -ne 9 -or $worker.native_panels -ne 36 -or $worker.hard_panels -ne 18 -or $worker.reference_panels -ne 3 -or $worker.verified_panels -ne 36 -or @($worker.negative_controls.PSObject.Properties).Count -ne 10 -or $worker.fabricated_decision_checks -ne 5) { throw 'EVIDENCE_DENOMINATOR_MISMATCH' }
    $workerSeal = HashFile (Join-Path $Run 'worker-terminal\seal.json')
    if ($workerSeal -ne $worker.terminal_seal) { throw 'WORKER_SEAL_HASH_MISMATCH' }
    $seal = Get-Content -Raw -LiteralPath (Join-Path $Run 'worker-terminal\seal.json') | ConvertFrom-Json
    foreach ($member in $seal.members) {
        $f = Join-Path (Join-Path $Run 'worker-terminal') $member.name
        if ((HashFile $f) -ne $member.sha256 -or (Get-Item -LiteralPath $f).Length -ne $member.bytes) { throw 'WORKER_SEAL_MEMBER_MISMATCH' }
    }
    $sealedTerminal = Get-Content -Raw -LiteralPath (Join-Path $Run 'worker-terminal\terminal.json') | ConvertFrom-Json
    if ($sealedTerminal.status -ne $worker.status -or $sealedTerminal.journal_sha256 -ne $worker.journal_sha256 -or $sealedTerminal.verification_outcome_seal -ne $worker.verification_outcome_seal -or $sealedTerminal.closure_seal -ne $worker.closure_seal -or $sealedTerminal.test_release_seal -ne $worker.test_release_seal -or $sealedTerminal.counts.updates -ne $worker.counts.updates -or $sealedTerminal.counts.native_rows -ne $worker.counts.native_rows -or $sealedTerminal.counts.hard_rows -ne $worker.counts.hard_rows -or $sealedTerminal.scientific_updates -ne 0 -or $sealedTerminal.scientific_forwards -ne 0) { throw 'WORKER_STDOUT_SEALED_TERMINAL_MISMATCH' }
    if ((HashFile (Join-Path $Run 'journal.jsonl')) -ne $worker.journal_sha256) { throw 'JOURNAL_HASH_MISMATCH' }
    if ($sw.Elapsed.TotalSeconds -ge $m.profile.wall) { throw 'OUTER_WALL_LIMIT' }
    foreach ($p in $m.source.PSObject.Properties) {
        if ((HashFile $p.Name) -ne $p.Value) { throw "SOURCE_CHANGED: $($p.Name)" }
    }
    $bytes = (Get-ChildItem -LiteralPath $Run -Recurse -File | Measure-Object -Property Length -Sum).Sum
    if ($bytes + 65536 -gt $m.profile.artifact) { throw 'ARTIFACT_CAP_OR_TERMINAL_RESERVE' }
    $status = 'PASS_SCOPED_SYNTHETIC_INTEGRATION'
    $reason = $null
} catch {
    $reason = $_.Exception.Message
    if ($null -ne $proc) {
        try {
            if (-not $proc.HasExited) { $proc.Kill(); $processTerminal = $proc.WaitForExit(5000) }
            else { $processTerminal = $true }
            if ($processTerminal -and $null -eq $exitCode) { $observedExit = $proc.ExitCode; if ($null -ne $observedExit) { $exitCode = [int]$observedExit } }
        } catch {}
    }
} finally {
    if ($null -ne $outFile) { $outFile.Dispose() }
    if ($null -ne $errFile) { $errFile.Dispose() }
    if ($null -ne $proc) { $proc.Dispose() }
}
$result = [ordered]@{
    status = $status; reason = $reason; one_shot_consumed = $true; retry_authorized = $false
    process_terminal = $processTerminal; timed_out = $timedOut; streams_complete = $streamsComplete
    exit_code = $exitCode; elapsed_seconds = $sw.Elapsed.TotalSeconds
    manifest_sha256 = $ManifestHash; lock_sha256 = HashFile $Lock
    stdout_sha256 = $(if (Test-Path -LiteralPath $Stdout) { HashFile $Stdout } else { $null })
    stderr_sha256 = $(if (Test-Path -LiteralPath $Stderr) { HashFile $Stderr } else { $null })
    worker_terminal_seal = $workerSeal; worker = $worker
    scientific_roster = $false; scientific_train = $false; scientific_test = $false
}
$raw = $utf8.GetBytes(($result | ConvertTo-Json -Depth 24))
$tf = [System.IO.File]::Open($Outer,[System.IO.FileMode]::CreateNew,[System.IO.FileAccess]::Write,[System.IO.FileShare]::Read)
try { $tf.Write($raw,0,$raw.Length); $tf.Flush($true) } finally { $tf.Dispose() }
Write-Output "NSI01_I04_OPERATOR_TERMINAL $($result | ConvertTo-Json -Depth 24 -Compress)"
Write-Output "NSI01_I04_OPERATOR_SHA256 $(HashFile $Outer)"
if ($status -ne 'PASS_SCOPED_SYNTHETIC_INTEGRATION') { exit 1 }
exit 0
