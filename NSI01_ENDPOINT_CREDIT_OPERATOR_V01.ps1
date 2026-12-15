[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$Root,[Parameter(Mandatory=$true)][string]$OwnerGrantSha256,[Parameter(Mandatory=$true)][string]$ExpectedManifestSha256,[switch]$AdmitOneShot)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
if (-not $AdmitOneShot) { throw 'EXPLICIT_OWNER_SCIENTIFIC_ONE_SHOT_REQUIRED' }
$Root = (Resolve-Path -LiteralPath $Root).Path
if (-not $Root.StartsWith('D:\WORK\RESEARCH\', [StringComparison]::OrdinalIgnoreCase)) { throw 'ROOT_OUTSIDE_RESEARCH_WORKSPACE' }
Set-Location -LiteralPath $Root
$Manifest = 'NSI01_ENDPOINT_CREDIT_MANIFEST_V01.json'
$ManifestHash = $ExpectedManifestSha256
function HashFile([string]$Path) { return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant() }
if ((HashFile $Manifest) -ne $ManifestHash) { throw 'MANIFEST_HASH_MISMATCH' }
$m = Get-Content -Raw -LiteralPath $Manifest | ConvertFrom-Json
if ($m.scientific_execution_authorized -ne $false -or $m.limits.panels -ne 6 -or $m.limits.encoder_rows -ne 2304 -or $m.limits.core_forward_rows -ne 2304 -or $m.limits.local_diagnostic_rows -ne 2304 -or $m.limits.local_reference_rows -ne 2304 -or $m.limits.split_rows -ne 6912 -or $m.limits.reference_rows -ne 2304 -or $m.limits.recurrent_row_time -ne 184320 -or $m.limits.updates -ne 0 -or $m.limits.test_rows -ne 0 -or $m.limits.invocations -ne 1 -or $m.limits.retry -ne 0 -or $m.profile.artifact -ne 33554432 -or $m.profile.terminal_bytes -ne 1048576 -or $m.profile.wall -ne 120 -or $m.profile.reserve -ne 15) { throw 'PROPOSAL_SCOPE_MISMATCH' }
$Grant = 'NSI01_ENDPOINT_CREDIT_GRANT_V01.json'
if ($OwnerGrantSha256 -cnotmatch '^[0-9a-f]{64}$' -or -not (Test-Path -LiteralPath $Grant -PathType Leaf)) { throw 'OWNER_SCIENTIFIC_GRANT_REQUIRED' }
if ((HashFile $Grant) -ne $OwnerGrantSha256) { throw 'GRANT_HASH_MISMATCH' }
$g = Get-Content -Raw -LiteralPath $Grant | ConvertFrom-Json
if ($g.schema -ne 'icc-nsi01-endpoint-credit-grant/1' -or $g.operation -ne 'ICC_F5_NSI01_TRAIN_ENDPOINT_CREDIT_OBSERVABILITY' -or $g.decision -ne 'OWNER_APPROVED' -or $g.manifest_sha256 -ne $ManifestHash -or $g.operator_sha256 -ne (HashFile $PSCommandPath) -or $g.design_commit -ne $m.design_commit -or $g.scope -ne 'TRAIN_ENDPOINT_CREDIT_ONLY' -or $g.train -ne $false -or $g.new_roster -ne $false -or $g.panels -ne 6 -or $g.encoder_rows -ne 2304 -or $g.core_forward_rows -ne 2304 -or $g.local_diagnostic_rows -ne 2304 -or $g.local_reference_rows -ne 2304 -or $g.split_rows -ne 6912 -or $g.reference_rows -ne 2304 -or $g.recurrent_row_time -ne 184320 -or $g.updates -ne 0 -or $g.test_rows -ne 0 -or $g.invocations -ne 1 -or $g.retry -ne 0) { throw 'GRANT_SCOPE_MISMATCH' }
foreach ($p in $m.source.PSObject.Properties) {
    if ((HashFile $p.Name) -ne $p.Value) { throw "SOURCE_HASH_MISMATCH: $($p.Name)" }
}
$Python = $m.runtime.python_exe
if ((HashFile $Python) -ne $m.runtime.python_exe_sha256) { throw 'PYTHON_HASH_MISMATCH' }
if ((HashFile (Join-Path 'diagnostics/ICC_F5_NSI01_SCIENTIFIC_V02' 'operator-terminal.json')) -ne $m.parent_terminal) { throw 'PARENT_TERMINAL_MISMATCH' }
$RunRel = 'diagnostics/ICC_F5_NSI01_ENDPOINT_CREDIT_V01'
$Run = Join-Path $Root $RunRel
if (Test-Path -LiteralPath $Run) { throw 'ONE_SHOT_ALREADY_RESERVED_OR_ARTIFACT_EXISTS; NO RETRY' }
$utf8 = [System.Text.UTF8Encoding]::new($false)
# Syntax-only preflight: compile source bytes without importing or invoking any model.
& $Python -B -c "import ast,json,pathlib,ctypes; assert ctypes.windll.kernel32.GetConsoleCP()!=0, 'OWNER_CONSOLE_REQUIRED'; m=json.loads(pathlib.Path('NSI01_ENDPOINT_CREDIT_MANIFEST_V01.json').read_bytes()); [ast.parse(pathlib.Path(p).read_bytes(),filename=p) for p in m['source'] if p.endswith('.py')]; print('NSI01_ENDPOINT_CREDIT_STATIC_AND_CONSOLE_PREFLIGHT_PASS')"
if ($LASTEXITCODE -ne 0) { throw 'STATIC_SYNTAX_PREFLIGHT_FAILED' }
# New directory and exclusive lock are created only once, before launching the worker.
New-Item -ItemType Directory -Path $Run -ErrorAction Stop | Out-Null
$Lock = Join-Path $Run 'one-shot.lock'
$lockRecord = [ordered]@{
    admission = 'OWNER_ADMITTED_ENDPOINT_CREDIT_ONE_SHOT'
    manifest_sha256 = $ManifestHash
    operator_sha256 = HashFile $PSCommandPath
    grant_sha256 = $OwnerGrantSha256
    scope = 'TRAIN_ENDPOINT_CREDIT_ONLY'
    retry = 0
    parent_terminal_sha256 = $m.parent_terminal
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
    $si.Arguments = "-B -u NSI01_ENDPOINT_CREDIT_RUNNER_V01.py execute $ManifestHash $RunRel $OwnerGrantSha256"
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
    $processTerminal = $proc.WaitForExit([int](($m.profile.wall - 15) * 1000))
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
    $lines = @(Get-Content -LiteralPath $Stdout | Where-Object { $_.StartsWith('NSI01_ENDPOINT_CREDIT_TERMINAL ') })
    if ($lines.Count -eq 1) { $worker = $lines[0].Substring('NSI01_ENDPOINT_CREDIT_TERMINAL '.Length) | ConvertFrom-Json }
    if (-not $processTerminal -or $timedOut -or $null -eq $exitCode -or $exitCode -ne 0 -or -not $streamsComplete) { throw 'PROCESS_TERMINAL_INCOMPLETE_OR_NONZERO' }
    if ($null -eq $worker -or $worker.status -ne 'COMPLETE_ENDPOINT_CREDIT_EXECUTION') { throw 'WORKER_RECEIPT_MISSING_OR_NOT_PASS' }
    if ($worker.panels -ne 6 -or $worker.encoder_rows -ne 2304 -or $worker.core_forward_rows -ne 2304 -or $worker.local_diagnostic_rows -ne 2304 -or $worker.local_reference_rows -ne 2304 -or $worker.split_rows -ne 6912 -or $worker.reference_rows -ne 2304 -or $worker.recurrent_row_time -ne 184320 -or $worker.updates -ne 0 -or $worker.test_rows -ne 0 -or $worker.invocations -ne 1 -or $worker.retry -ne 0 -or $worker.raw_bytes -ne 31217664 -or $worker.new_roster -ne $false -or $worker.historical_origin -ne 'UNRESOLVED') { throw 'WORK_SCOPE_MISMATCH' }
    $workerSeal = HashFile (Join-Path $Run 'worker-terminal\seal.json')
    if ($workerSeal -ne $worker.terminal_seal) { throw 'WORKER_SEAL_HASH_MISMATCH' }
    $seal = Get-Content -Raw -LiteralPath (Join-Path $Run 'worker-terminal\seal.json') | ConvertFrom-Json
    foreach ($member in $seal.members) {
        $f = Join-Path (Join-Path $Run 'worker-terminal') $member.name
        if ((HashFile $f) -ne $member.sha256 -or (Get-Item -LiteralPath $f).Length -ne $member.bytes) { throw 'WORKER_SEAL_MEMBER_MISMATCH' }
    }
    $sealedTerminal = Get-Content -Raw -LiteralPath (Join-Path $Run 'worker-terminal\terminal.json') | ConvertFrom-Json
    foreach ($p in $sealedTerminal.PSObject.Properties) {
        if (($p.Value | ConvertTo-Json -Depth 24 -Compress) -cne ($worker.($p.Name) | ConvertTo-Json -Depth 24 -Compress)) { throw 'WORKER_RECEIPT_MISMATCH' }
    }
    if ((HashFile (Join-Path $Run 'journal.jsonl')) -ne $worker.journal_sha256 -or (HashFile (Join-Path $Run 'verification-outcome\seal.json')) -ne $worker.outcome_seal) { throw 'OUTCOME_BINDING_MISMATCH' }
    if ((HashFile $Grant) -ne $OwnerGrantSha256) { throw 'GRANT_CHANGED' }
    if ($sw.Elapsed.TotalSeconds -ge $m.profile.wall) { throw 'OUTER_WALL_LIMIT' }
    foreach ($p in $m.source.PSObject.Properties) {
        if ((HashFile $p.Name) -ne $p.Value) { throw "SOURCE_CHANGED: $($p.Name)" }
    }
    $bytes = (Get-ChildItem -LiteralPath $Run -Recurse -File | Measure-Object -Property Length -Sum).Sum
    if ($bytes + 1048576 -gt $m.profile.artifact) { throw 'ARTIFACT_CAP_OR_TERMINAL_RESERVE' }
    $status = 'COMPLETE_ENDPOINT_CREDIT_EXECUTION'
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
    grant_sha256 = $OwnerGrantSha256
    journal_sha256 = $(if (Test-Path -LiteralPath (Join-Path $Run 'journal.jsonl')) { HashFile (Join-Path $Run 'journal.jsonl') } else { $null })
    historical_origin = $(if ($status -eq 'COMPLETE_ENDPOINT_CREDIT_EXECUTION') { $worker.historical_origin } else { $null })
    scope = 'TRAIN_ENDPOINT_CREDIT_ONLY'
}
$raw = $utf8.GetBytes(($result | ConvertTo-Json -Depth 24))
$tf = [System.IO.File]::Open($Outer,[System.IO.FileMode]::CreateNew,[System.IO.FileAccess]::Write,[System.IO.FileShare]::Read)
try { $tf.Write($raw,0,$raw.Length); $tf.Flush($true) } finally { $tf.Dispose() }
Write-Output "NSI01_ENDPOINT_CREDIT_OPERATOR_TERMINAL $($result | ConvertTo-Json -Depth 24 -Compress)"
Write-Output "NSI01_ENDPOINT_CREDIT_OPERATOR_SHA256 $(HashFile $Outer)"
if ($status -ne 'COMPLETE_ENDPOINT_CREDIT_EXECUTION') { exit 1 }
exit 0
