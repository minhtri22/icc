param(
    [Parameter(Mandatory=$true)]
    [ValidatePattern('^[0-9a-f]{64}$')]
    [string]$ManifestSHA256
)
$ErrorActionPreference = "Stop"
$Repo = "D:\WORK\RESEARCH\ICC"
Set-Location -LiteralPath $Repo
$ManifestFile = "docs/ICC_F5_DL01_D6_BOUNDARY_TRACE_OPERATOR_MANIFEST_V01.json"
$Launcher = "docs/ICC_F5_DL01_D6_BOUNDARY_TRACE_SCIENTIFIC_OPERATOR_V01.py"
$Confirm = "OWNER_ADMIT_ICC_D6_BOUNDARY_TRACE_V01"
$Root = Join-Path $Repo "diagnostics\ICC_F5_DL01_D6_BOUNDARY_TRACE_OPERATOR_V01"
function Assert-Pin([string]$Path,[string]$Expected) {
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) { throw "Missing: $Path" }
    $Actual = (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($Actual -cne $Expected) { throw "SHA256 mismatch: $Path" }
}
Assert-Pin $ManifestFile $ManifestSHA256
$M = Get-Content -LiteralPath $ManifestFile -Raw | ConvertFrom-Json
if ($M.scope -ne "D6_OWNER_LOCAL_ONE_SHOT" -or $M.qualification_terminal -ne 6820 -or
    $M.wall_s -ne 180 -or $M.inner_s -ne 150 -or $M.sampled_thread_cap -ne 4 -or
    $M.rss_cap -ne 2GB -or $M.evidence_cap -ne 16MB) { throw "Manifest contract" }
foreach ($p in $M.pins.PSObject.Properties) {
    Assert-Pin $p.Name $p.Value
    Write-Host "HASH PASS: $($p.Name)" -ForegroundColor Green
}
$Python = $M.runtime.python_exe
Assert-Pin $Python $M.runtime.python_exe_sha256
if (Test-Path -LiteralPath $Root) { throw "One-shot exists. NO RETRY." }
Write-Host "6 frozen models; 3072 prompt rows; 61440 transitions; no backward, TRAIN or TEST."
Write-Host "Type exactly: $Confirm" -ForegroundColor Yellow
if ((Read-Host "Owner admission") -cne $Confirm) { throw "NOT_ADMITTED" }
# Atomic directory creation, persistent even on failure.
New-Item -ItemType Directory -Path $Root -ErrorAction Stop | Out-Null
[IO.File]::WriteAllText((Join-Path $Root "owner_admission.txt"),
    $Confirm + "`n" + $ManifestSHA256,[Text.Encoding]::ASCII)
foreach ($p in $M.runtime.thread_environment.PSObject.Properties) {
    [Environment]::SetEnvironmentVariable($p.Name,[string]$p.Value,"Process")
}
$P = New-Object System.Diagnostics.Process
$P.StartInfo.FileName = $Python
$P.StartInfo.Arguments = "-B -u $Launcher $Confirm $ManifestSHA256"
$P.StartInfo.WorkingDirectory = $Repo
$P.StartInfo.UseShellExecute = $false
$P.StartInfo.RedirectStandardOutput = $true
$P.StartInfo.RedirectStandardError = $true
$P.StartInfo.CreateNoWindow = $true
$Watch = [Diagnostics.Stopwatch]::StartNew()
$Started = $false; $ExitCode = $null; $Failure = $null
$OutTask = $null; $ErrTask = $null; $Samples = 0
$PeakThreads = 0; $PeakRSS = [long]0; $PeakEvidence = [long]0
$LastSample = 0.0; $MaxGap = 0.0
function Evidence-Bytes {
    return [long](Get-ChildItem -LiteralPath $Root -Recurse -File |
        Measure-Object -Property Length -Sum).Sum
}
try {
    if (-not $P.Start()) { throw "Process start failed" }
    $Started = $true
    # Retain the native process handle; use one .NET object to reap exit status.
    $null = $P.Handle
    $OutTask = $P.StandardOutput.ReadToEndAsync()
    $ErrTask = $P.StandardError.ReadToEndAsync()
    while ($true) {
        $P.Refresh()
        if ($P.HasExited) { break }
        if ($Watch.Elapsed.TotalSeconds -ge 180) { throw "WALL_LIMIT" }
        try {
            $Threads = $P.Threads.Count
            $RSS = [long]$P.WorkingSet64
        } catch {
            $P.Refresh()
            if ($P.HasExited) { break }
            throw "RESOURCE_MONITOR_LOST"
        }
        $Now = $Watch.Elapsed.TotalSeconds
        $MaxGap = [Math]::Max($MaxGap,$Now-$LastSample)
        $LastSample = $Now
        $Samples++
        $PeakThreads = [Math]::Max($PeakThreads,$Threads)
        $PeakRSS = [Math]::Max($PeakRSS,$RSS)
        $PeakEvidence = [Math]::Max($PeakEvidence,(Evidence-Bytes))
        if ($Threads -lt 1 -or $Threads -gt 4) { throw "THREAD_LIMIT" }
        if ($RSS -gt 2GB) { throw "RSS_LIMIT" }
        if ($PeakEvidence -gt 16MB) { throw "EVIDENCE_LIMIT" }
        Start-Sleep -Milliseconds 100
    }
    $P.WaitForExit()
    $ExitCode = $P.ExitCode
    if ($null -eq $ExitCode -or $ExitCode -ne 0) { throw "EXIT_CODE: $ExitCode" }
    if ($Samples -eq 0) { throw "NO_RESOURCE_SAMPLES" }
    if ($Watch.Elapsed.TotalSeconds -gt 180) { throw "FINAL_WALL_LIMIT" }
} catch {
    $Failure = $_.Exception.Message
    if ($Started) {
        try {
            if (-not $P.HasExited) { $P.Kill() }
            if ($P.WaitForExit(5000)) { $ExitCode = $P.ExitCode }
            else { $Failure += "; PROCESS_REAP_UNRESOLVED" }
        } catch { $Failure += "; PROCESS_REAP_FAILED" }
    }
} finally {
    $Watch.Stop()
    if ($Started -and $P.HasExited) {
        try {
            if ($null -ne $OutTask) {
                if (-not $OutTask.Wait(5000)) { throw "STDOUT drain timeout" }
                [IO.File]::WriteAllText((Join-Path $Root "stdout.log"),$OutTask.Result,(New-Object Text.UTF8Encoding($false)))
            }
            if ($null -ne $ErrTask) {
                if (-not $ErrTask.Wait(5000)) { throw "STDERR drain timeout" }
                [IO.File]::WriteAllText((Join-Path $Root "stderr.log"),$ErrTask.Result,(New-Object Text.UTF8Encoding($false)))
            }
        } catch { $Failure = "LOG_CAPTURE: " + $_.Exception.Message }
    }
    $P.Dispose()
}
# Terminal verification is separate from process supervision. No second invocation.
$TerminalFile = Join-Path $Root "evidence\terminal.json"
$TerminalHash = $null
try {
    if ($null -ne $Failure) { throw $Failure }
    if ((Get-Item -LiteralPath (Join-Path $Root "stderr.log")).Length -ne 0) { throw "STDERR not empty" }
    $T = Get-Content -LiteralPath $TerminalFile -Raw | ConvertFrom-Json
    $TerminalHash = (Get-FileHash -LiteralPath $TerminalFile -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($T.status -ne "COMPLETE" -or $T.models -ne 6 -or
        $T.manifest_sha256 -cne $ManifestSHA256 -or $T.historical_parity -ne "PASS" -or
        $T.postrun_seals -ne "PASS") { throw "TERMINAL_CONTRACT" }
    foreach ($c in $M.counts.PSObject.Properties) {
        if ($T.counts.($c.Name) -ne $c.Value) { throw "COUNT: $($c.Name)" }
    }
    foreach ($k in @("advance_batch_calls","head_batch_calls","recurrent_transitions","head_rows")) {
        if ($T.observed_kernel_counts.$k -ne $M.counts.$k) { throw "OBSERVED_COUNT: $k" }
    }
    if (@($T.results.PSObject.Properties).Count -ne 6) { throw "RESULT_ROSTER" }
    foreach ($Name in $M.order) {
        Assert-Pin (Join-Path $Root "evidence\$Name.json") $T.results.$Name
    }
    Assert-Pin (Join-Path $Root "evidence\intent.json") $T.intent_sha256
    foreach ($p in $M.pins.PSObject.Properties) { Assert-Pin $p.Name $p.Value }
    $Lines = @(Get-Content -LiteralPath (Join-Path $Root "stdout.log"))
    if ($Lines.Count -ne 7) { throw "STDOUT_RECORD_COUNT" }
    $Final = $Lines[-1] | ConvertFrom-Json
    if ($Final.D6_TERMINAL -ne "COMPLETE" -or $Final.sha256 -cne $TerminalHash) { throw "STDOUT_TERMINAL_BINDING" }
} catch {
    if ($null -eq $Failure) { $Failure = $_.Exception.Message }
}
$PeakEvidence = [Math]::Max($PeakEvidence,(Evidence-Bytes))
if ($PeakEvidence -gt 16MB) { $Failure = "FINAL_EVIDENCE_LIMIT" }
$MonitorFile = Join-Path $Root "monitor.json"
$Monitor = [ordered]@{
    status = $(if ($null -eq $Failure) {"PASS_SCOPED"} else {"NOT_ACCEPTED"})
    failure = $Failure; exit_code = $ExitCode; elapsed_s = $Watch.Elapsed.TotalSeconds
    samples = $Samples; sampled_peak_threads = $PeakThreads; sampled_peak_rss_bytes = $PeakRSS
    peak_evidence_bytes_before_monitor = $PeakEvidence; max_observed_sample_gap_s = $MaxGap
    final_unsampled_interval_s = [Math]::Max(0.,$Watch.Elapsed.TotalSeconds-$LastSample)
    requested_sample_interval_ms = 100; hard_thread_cap_claimed = $false
    manifest_sha256 = $ManifestSHA256; terminal_sha256 = $TerminalHash
    retry_authorized = $false
}
[IO.File]::WriteAllText($MonitorFile,($Monitor | ConvertTo-Json -Depth 6),(New-Object Text.UTF8Encoding($false)))
if ((Evidence-Bytes) -gt 16MB) { throw "FINAL_EVIDENCE_CAP_WITH_MONITOR; NO RETRY" }
Get-Content -LiteralPath $MonitorFile
Get-FileHash -LiteralPath $MonitorFile -Algorithm SHA256 | Format-List
if (Test-Path -LiteralPath $TerminalFile) {
    Get-Content -LiteralPath $TerminalFile
    Get-FileHash -LiteralPath $TerminalFile -Algorithm SHA256 | Format-List
}
if ($null -ne $Failure) { throw "NOT_ACCEPTED: $Failure. Preserve evidence. NO RETRY." }
Write-Host "D6 COMPUTATION COMPLETE — pending scientific evidence adjudication" -ForegroundColor Green
