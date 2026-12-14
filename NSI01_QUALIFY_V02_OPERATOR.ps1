[CmdletBinding()]
param(
    [string]$Root = $PSScriptRoot,
    [switch]$AdmitOneShot
)
$ErrorActionPreference = 'Stop'
if (-not $AdmitOneShot) { throw 'Owner must explicitly invoke -AdmitOneShot for this synthetic V02 only.' }
$Root = (Resolve-Path -LiteralPath $Root).Path
if ($Root -notlike 'D:\WORK\RESEARCH\*') { throw "Root outside D:\WORK\RESEARCH: $Root" }
Set-Location -LiteralPath $Root
$Python = 'C:\Users\minht\AppData\Local\Programs\Python\Python312\python.exe'
$Pins = [ordered]@{
    'NSI01_QUALIFY_V02.py'       = '560288c2e387351f4982cb644d7a9cae684c07b1fd8cbd3bef2057f68ecefd90'
    'NSI01_QUALIFY_V01.py'       = '9699e1cf2f572e945df2d6b35121c53ae623a1b75e476e4d6e269fba8cc1af62'
    'NSI01_MODEL_V01.py'         = '750d93fa6824c266edf367cca9dd05e06b7654a8c23e08f1dad54702111e72f1'
    'NSI01_EVIDENCE_V01.py'      = '1c890ec283bce21669b40c79674b453058ae43f08c8393610493caefcefbdb59'
    'lc01/model.py'              = '78b7b0aec72821d0cad6e110e31abd910652611da3133d0da88810a9df5cfec5'
    'lc01/qualify_supervised.py' = '08d558d913cf1b60366ac5257274e48a8494604da5f8dcad16d25313cc0cb1c6'
    'lc01/control.py'            = '66f35817a09869ed1c41502865936a9b6d245822c11fa59ad7ba5dc9c539951d'
    'cc03/reference.py'          = '26bf3c5785a0c4674f6649e14a2d515cb38b8a754a0236aed3c7fc73d1d029a5'
    'cc03/evidence.py'           = '3818c033dd1c669fbde2cc7b0b77f9373760d3f4add2436b9638275cfaa4d854'
    'cc03/control.py'            = 'ef0ebafb1f87e52c28a235f3e73a4104d092e2c3da755f2fdcfc81068c857a18'
}
function Hash-File([string]$Path) {
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) { throw "Missing file: $Path" }
    $item = Get-Item -LiteralPath $Path
    if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Reparse point: $Path" }
    return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()
}
foreach ($name in $Pins.Keys) {
    if ((Hash-File (Join-Path $Root $name)) -ne $Pins[$name]) { throw "SOURCE_HASH_MISMATCH: $name" }
}
$PythonHash = '4d6f5f81a4bca11191c4c7c6b43632694d0a4ce74e068619d8fdc161d469859a'
if ((Hash-File $Python) -ne $PythonHash) { throw 'PYTHON_HASH_MISMATCH' }
$Evidence = Join-Path $Root 'diagnostics\ICC_F5_NSI01_QUALIFICATION_V02'
$Op = Join-Path $Root 'diagnostics\ICC_F5_NSI01_OPERATOR_V02'
if ((Test-Path -LiteralPath $Evidence) -or (Test-Path -LiteralPath $Op)) {
    throw 'ONE_SHOT_ALREADY_RESERVED_OR_EVIDENCE_EXISTS; NO RETRY'
}
# Reserve one shot exclusively, before starting the only fixture process.
New-Item -ItemType Directory -Path $Op -ErrorAction Stop | Out-Null
$Utf8 = New-Object System.Text.UTF8Encoding($false)
$Lock = Join-Path $Op 'one-shot.lock'
$startUtc = [DateTime]::UtcNow.ToString('o')
$lockRecord = [ordered]@{
    operation = 'ICC_F5_NSI01_MINIMAL_QUALIFICATION_RESOURCE_OBSERVATION_CORRECTION'
    parent_checkpoint = 105
    design_commit = '729d020176c172f35b00062b80c3fb2b0b3c0ebf'
    qualification_commit = 'd3726aa29e530c6c7a2dfb367d9e8b8a1bc84e62'
    owner_operator_one_shot = $true
    synthetic_only = $true
    scientific_roster = $false
    scientific_train = $false
    scientific_test = $false
    started_utc = $startUtc
    source_pins = $Pins
    python_sha256 = $PythonHash
    operator_sha256 = (Hash-File $PSCommandPath)
}
$lockBytes = $Utf8.GetBytes(($lockRecord | ConvertTo-Json -Depth 6 -Compress) + [Environment]::NewLine)
$fh = [IO.File]::Open($Lock, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::None)
try { $fh.Write($lockBytes, 0, $lockBytes.Length); $fh.Flush() } finally { $fh.Dispose() }
foreach ($name in @('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','BLIS_NUM_THREADS','NUMEXPR_NUM_THREADS','PYTHONDONTWRITEBYTECODE')) {
    Set-Item -LiteralPath "Env:$name" -Value '1'
}
$Stdout = Join-Path $Op 'stdout.log'
$Stderr = Join-Path $Op 'stderr.log'
$ExitCode = $null
$TimedOut = $false
$ProcessTerminal = $false
$Reason = $null
$Status = 'HOLD_TECHNICAL'
$Result = $null
$ResourceSamples = @()
$sw = [Diagnostics.Stopwatch]::StartNew()
try {
    $p = Start-Process -FilePath $Python -ArgumentList @('-B','-u','NSI01_QUALIFY_V02.py') -WorkingDirectory $Root -NoNewWindow -PassThru -RedirectStandardOutput $Stdout -RedirectStandardError $Stderr
    if (-not $p.WaitForExit(90000)) {
        $TimedOut = $true
        $Reason = 'OUTER_WALL_GUARD_90S'
        if (-not $p.HasExited) { $p.Kill() }
        $ProcessTerminal = $p.WaitForExit(5000)
    } else {
        $ProcessTerminal = $true
    }
    if ($ProcessTerminal) { $p.Refresh(); $ExitCode = $p.ExitCode }
    if (Test-Path -LiteralPath $Stdout -PathType Leaf) {
        $lines = @(Get-Content -LiteralPath $Stdout)
        $ResourceSamples = @($lines | Where-Object { $_ -like 'NSI01_RESOURCE *' } | ForEach-Object { $_.Substring('NSI01_RESOURCE '.Length) | ConvertFrom-Json })
        $terminalLines = @($lines | Where-Object { $_ -like 'NSI01_QUALIFICATION *' })
        if ($terminalLines.Count -eq 1) {
            $Result = $terminalLines[0].Substring('NSI01_QUALIFICATION '.Length) | ConvertFrom-Json
        }
    }
    $seal = Join-Path $Evidence 'seal.json'
    $sourceUnchanged = $true
    foreach ($name in $Pins.Keys) {
        if ((Hash-File (Join-Path $Root $name)) -ne $Pins[$name]) { $sourceUnchanged = $false }
    }
    $badSamples = @($ResourceSamples | Where-Object { @($_.failed_predicates).Count -gt 0 })
    if ($ProcessTerminal -and -not $TimedOut -and $ExitCode -eq 0 -and $sourceUnchanged -and
        $null -ne $Result -and $Result.status -eq 'PASS_SCOPED_SYNTHETIC' -and
        $Result.fixture_updates -eq 27 -and $Result.scientific_forwards -eq 0 -and
        $Result.scientific_updates -eq 0 -and $Result.scientific_roster -eq $false -and
        $ResourceSamples.Count -gt 0 -and $badSamples.Count -eq 0 -and
        (Test-Path -LiteralPath $seal -PathType Leaf) -and (Hash-File $seal) -eq $Result.fixture_evidence_sha256) {
        if ($Result.feasibility_indication -eq $true) {
            $Status = 'PASS_SCOPED_SYNTHETIC'
        } else {
            $Status = 'SYNTHETIC_PASS_FEASIBILITY_HOLD'
        }
    } elseif ($null -eq $Reason) {
        $Reason = 'NONZERO_EXIT_OR_INCOMPLETE_TERMINAL_EVIDENCE'
    }
} catch {
    $Reason = $_.Exception.Message
} finally {
    $sw.Stop()
    $hashes = [ordered]@{}
    foreach ($file in @($Lock,$Stdout,$Stderr,(Join-Path $Evidence 'seal.json'))) {
        if (Test-Path -LiteralPath $file -PathType Leaf) {
            $hashes[$file] = (Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash.ToLowerInvariant()
        }
    }
    $terminal = [ordered]@{
        operation = $lockRecord.operation
        status = $Status
        reason = $Reason
        execution_route = 'OWNER_LOCAL_POWERSHELL'
        owner_operator_one_shot_consumed = $true
        retry_authorized = $false
        started_utc = $startUtc
        ended_utc = [DateTime]::UtcNow.ToString('o')
        elapsed_seconds = $sw.Elapsed.TotalSeconds
        process_terminal = $ProcessTerminal
        timed_out = $TimedOut
        exit_code = $ExitCode
        source_pins = $Pins
        resource_samples = $ResourceSamples
        fixture_result = $Result
        scientific_roster = $false
        scientific_train = $false
        scientific_test = $false
        evidence_sha256 = $hashes
    }
    $terminalPath = Join-Path $Op 'terminal.json'
    [IO.File]::WriteAllText($terminalPath, ($terminal | ConvertTo-Json -Depth 12) + [Environment]::NewLine, $Utf8)
    if (Test-Path -LiteralPath $Stdout -PathType Leaf) { Get-Content -LiteralPath $Stdout }
    if (Test-Path -LiteralPath $Stderr -PathType Leaf) { Get-Content -LiteralPath $Stderr }
    Write-Output ('NSI01_OPERATOR_TERMINAL ' + ($terminal | ConvertTo-Json -Depth 12 -Compress))
    Write-Output ('NSI01_TERMINAL_SHA256 ' + (Hash-File $terminalPath))
    Write-Output ('NSI01_TERMINAL_PATH ' + $terminalPath)
}
if ($Status -eq 'PASS_SCOPED_SYNTHETIC') { exit 0 }
exit 1
