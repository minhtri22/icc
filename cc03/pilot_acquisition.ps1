# CC03-only prospective PR05 Owner-manual control. No default grant.
# Candidate only: actual use requires distinct acceptance and separate Owner
# grant. Existing PR03 admit_live remains fail-closed.
param(
    [Parameter(Mandatory=$true)][string]$GrantPath,
    [Parameter(Mandatory=$true)][string]$GrantSHA256
)
$ErrorActionPreference='Stop'
$Repo=Split-Path $PSScriptRoot -Parent
$Root=Join-Path $env:LOCALAPPDATA 'ICC_CC03_PILOT_PR04_V01'
$Python=Join-Path $env:LOCALAPPDATA 'Programs\Python\Python312\python.exe'
$Watch=[Diagnostics.Stopwatch]::StartNew()
function Need([bool]$ok,[string]$message){if(-not $ok){throw $message}}
function HashFile([string]$path){(Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant()}
Need ((HashFile $GrantPath) -ceq $GrantSHA256) 'Exact Owner grant required'
$Grant=Get-Content -LiteralPath $GrantPath -Raw | ConvertFrom-Json
Need ($Grant.schema -ceq 'icc-cc03/pilot-pr05-owner-grant/1' -and $Grant.decision -ceq 'APPROVED' -and $Grant.phase -ceq 'PR05' -and $Grant.acquisition_authorized -eq $true -and $Grant.learner_delivery_authorized -eq $true -and $Grant.test -ceq 'LOCKED') 'PR05 remains locked'
Need ($Grant.integration_source.'cc03/pilot_acquisition.ps1' -ceq (HashFile $PSCommandPath)) 'Control source mismatch'
foreach($n in @('pilot_admission.py','pilot_learner.py')){
    Need ($Grant.integration_source.PSObject.Properties["cc03/$n"].Value -ceq (HashFile (Join-Path $PSScriptRoot $n))) 'Integration source drift before any Python invocation'
}
Need ($Grant.preparation_charge_seconds -ge 90 -and $Grant.evaluation_reserve_seconds -gt 15 -and $Grant.acquisition_cap_seconds -gt 30 -and ($Grant.preparation_charge_seconds+$Grant.evaluation_reserve_seconds+$Grant.acquisition_cap_seconds) -le 1800) 'Aggregate time allocation; no reset'
Need ($Grant.acquisition_byte_cap -gt 1048576 -and $Grant.evaluation_byte_reserve -gt 1048576 -and ($Grant.acquisition_byte_cap+$Grant.evaluation_byte_reserve+4194304) -le 268435456) 'Aggregate output allocation'
Need ($Grant.terminal_reserve_ns -ge 15000000000 -and $Grant.step_reserve_ns -gt 0 -and ($Grant.terminal_reserve_ns+$Grant.step_reserve_ns)/1000000000 -lt $Grant.acquisition_cap_seconds) 'Missing unit/terminal reserve'
$Sid=[Security.Principal.WindowsIdentity]::GetCurrent().User.Value
$allowed=@($Sid,'S-1-5-18','S-1-5-32-544')
function CheckPrivate([string]$p){
    $item=Get-Item -LiteralPath $p -Force
    Need ($item.PSIsContainer -and -not ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) 'Private directory identity'
    $a=Get-Acl -LiteralPath $p
    Need ($a.GetOwner([Security.Principal.SecurityIdentifier]).Value -in $allowed) 'Private owner mismatch'
    foreach($ace in $a.GetAccessRules($true,$true,[Security.Principal.SecurityIdentifier])){
        if($ace.AccessControlType -eq 'Allow'){Need ($ace.IdentityReference.Value -in $allowed) 'Unexpected private allow principal'}
    }
}
CheckPrivate $Root
Need ((Get-Acl -LiteralPath $Root).AreAccessRulesProtected) 'Private root inheritance not protected'
CheckPrivate (Join-Path $Root 'train-prepared')
Need (-not (Test-Path -LiteralPath (Join-Path $Root 'learner-pr05'))) 'No retry or replacement'
Need ((HashFile $Python) -ceq '4d6f5f81a4bca11191c4c7c6b43632694d0a4ce74e068619d8fdc161d469859a') 'Interpreter mismatch'
Need ((HashFile (Join-Path $Root 'public-receipt.json')) -ceq '8f964e0e80e2731c51b6a2fab3a6cb19892318478ee6f6e5a4ae32ca94fa18a4') 'Receipt mismatch'
# Compute a common Windows monotonic deadline using the exact pinned Python.
# This probe does not initialize a model. Count all elapsed controller time.
$ClockNs = & $Python -I -S -B -c 'import time; print(time.monotonic_ns())'
Need ($LASTEXITCODE -eq 0) 'Clock probe failed'
$Deadline=[long]$ClockNs+[long](($Grant.acquisition_cap_seconds-$Watch.Elapsed.TotalSeconds)*1000000000)
$Delivery = & $Python -I -S -B (Join-Path $PSScriptRoot 'pilot_admission.py') $Repo $Root $GrantPath $GrantSHA256 $Deadline
Need ($LASTEXITCODE -eq 0) 'Admission/delivery failed; no retry'
$D=$Delivery | ConvertFrom-Json
$Learner=Join-Path $Root 'learner-pr05'
Need ($D.learner_root -eq $Learner -and $D.delivery_bytes -eq 9312 -and $D.test -eq 'LOCKED') 'Delivery mismatch'
CheckPrivate $Learner
CheckPrivate (Join-Path $Learner 'cc03')
Need ($Watch.Elapsed.TotalSeconds + ($Grant.terminal_reserve_ns/1000000000) -lt $Grant.acquisition_cap_seconds) 'Insufficient remaining time'
$info=[Diagnostics.ProcessStartInfo]::new()
$info.FileName=$Python
$info.Arguments='-I -S -B "'+(Join-Path $Learner 'pilot_learner.py')+'" '+$D.permit_sha256
$info.WorkingDirectory=$Learner
$info.UseShellExecute=$false
$info.CreateNoWindow=$true
$info.EnvironmentVariables.Clear()
$info.EnvironmentVariables['SystemRoot']=$env:SystemRoot
$info.EnvironmentVariables['WINDIR']=$env:SystemRoot
$info.EnvironmentVariables['TEMP']=$Learner
$info.EnvironmentVariables['TMP']=$Learner
$info.EnvironmentVariables['PATH']=(Split-Path $Python -Parent)+';'+$env:SystemRoot+'\System32'
$p=[Diagnostics.Process]::new();$p.StartInfo=$info
$peak=0L;$threads=0;$samples=0;$observed=@{};$reason=$null;$exited=$false;$exit=$null;$pidRecorded=$null
function MeasureLearner {
    foreach($f in Get-ChildItem -LiteralPath $Learner -Recurse -File -Force){
        Need (-not ($f.Attributes -band [IO.FileAttributes]::ReparsePoint)) 'Unexpected output link'
        if(-not $observed.ContainsKey($f.FullName) -or $observed[$f.FullName] -lt $f.Length){$observed[$f.FullName]=[long]$f.Length}
    }
    $sum=0L;foreach($n in $observed.Values){$sum+=$n};return $sum
}
try {
    Need ($p.Start()) 'Worker launch failure'
    $pidRecorded=$p.Id
    while(-not $p.HasExited){
        Need ($Watch.Elapsed.TotalSeconds -lt ($Grant.acquisition_cap_seconds-5)) 'Controller cleanup deadline; incomplete terminal invalid'
        try {$p.Refresh();$peak=[Math]::Max($peak,[long]$p.PeakWorkingSet64);$threads=[Math]::Max($threads,[int]$p.Threads.Count);$samples++} catch {if(-not $p.HasExited){throw}}
        Need ($peak -le 2147483648L -and $threads -le 4) 'Observed worker cap breach'
        Need ((MeasureLearner)+1048576L -le $Grant.acquisition_byte_cap) 'Observed output cap'
        Start-Sleep -Milliseconds 50
    }
} catch {$reason=$_.Exception.Message}
finally {
    if($null -ne $pidRecorded){
        try {if(-not $p.HasExited){$p.Kill()};$exited=$p.WaitForExit(1000);if($exited){$exit=$p.ExitCode}} catch {$reason=$_.Exception.Message}
    }
    $p.Dispose()
}
$worker=$null;$status='PILOT_INVALID';$bytes=$null
try{
    $bytes=MeasureLearner
    Need ($null -eq $reason -and $exited -and $exit -eq 0 -and $samples -gt 0) 'Worker terminal/observations incomplete'
    $terminal=Join-Path $Learner 'worker-terminal.json'
    $worker=Get-Content -LiteralPath $terminal -Raw | ConvertFrom-Json
    Need ($worker.test -ceq 'LOCKED' -and $worker.heldout_forwards -eq 0 -and $worker.score_forwards -eq 0 -and $worker.attempted_updates -le 6000 -and $worker.completed_updates -le $worker.attempted_updates -and $worker.attempted_train_rows -eq ($worker.attempted_updates*96) -and $worker.completed_train_rows -eq ($worker.completed_updates*96)) 'Worker accounting mismatch'
    Need ($worker.journal_snapshot -ceq (HashFile (Join-Path $Learner 'journal.jsonl'))) 'Journal mismatch'
    Need ($Watch.Elapsed.TotalSeconds -lt $Grant.acquisition_cap_seconds -and $bytes+1048576L -le $Grant.acquisition_byte_cap) 'Final observed cap'
    # Do not accept a reported seal without actual checkpoint readback.
    $seen=@{}
    foreach($s in $worker.seals){
        Need ($s.seed -in @(17,42,91) -and $s.update -in @(0,2000)) 'Checkpoint scope mismatch'
        $key="seed-$($s.seed)-u$($s.update)"
        Need (-not $seen.ContainsKey($key)) 'Duplicate checkpoint'
        $seen[$key]=$true
        $bin=Join-Path $Learner "$key.bin"
        $meta=Join-Path $Learner "$key.json"
        Need ((Get-Item -LiteralPath $bin).Length -eq 15376 -and (HashFile $bin) -ceq $s.parameters -and (HashFile $meta) -ceq $s.receipt) 'Checkpoint readback mismatch'
        $m=Get-Content -LiteralPath $meta -Raw | ConvertFrom-Json
        Need ($m.schema -ceq 'icc-cc03/checkpoint/2' -and $m.seed -eq $s.seed -and $m.update -eq $s.update -and $m.parameters -ceq $s.parameters -and $m.journal -ceq $worker.journal -and $m.config -ceq $GrantSHA256 -and $m.train_release -ceq '0426e942acc9c8628b21859e2e38a79da3aa6de16227bad488dd49b5810e8079') 'Checkpoint metadata binding'
    }
    if($worker.status -ceq 'COMPLETE'){
        Need ($worker.completed_updates -eq 6000 -and $worker.attempted_updates -eq 6000 -and $worker.seals.Count -eq 6 -and $seen.Count -eq 6) 'Incomplete all-seed closure'
        $status='ACQUISITION_COMPLETE_PENDING_DISTINCT_ACCEPTANCE'
    }elseif($worker.status -ceq 'PREVENTIVE_STOP'){
        $status='PILOT_RESOURCE_LIMIT_UNRESOLVED_PENDING_DISTINCT_ACCEPTANCE'
    }else{throw 'Worker invalid'}
}catch{$reason=$_.Exception.Message;$status='PILOT_INVALID'}
$receipt=[ordered]@{Schema='icc-pr05-pilot-control-terminal/1';Status=$status;Reason=$reason;GrantSHA256=$GrantSHA256;PermitSHA256=$D.permit_sha256;PID=$pidRecorded;ExitCode=$exit;DirectProcessExited=$exited;PeakRSSObserved=$peak;MaxThreadsObserved=$threads;Samples=$samples;ElapsedBeforeReceiptSeconds=$Watch.Elapsed.TotalSeconds;ObservedLearnerBytes=$bytes;WorkerTerminal=$worker;HardEnforcementProven=$false;FullProcessTreeObservation=$false;ExactCumulativeWritesProven=$false;SameWorkerFPFlagsProven=$false;ObservedScope='DIRECT_LEARNER_PROCESS_AND_LEARNER_FILE_HIGH_WATER';AdmissionAndClockProbeResourceObservation='NOT_ESTABLISHED';Test='LOCKED';HeldoutReleaseAuthorized=$false}
$path=Join-Path $Learner 'control-terminal.json'
$data=[Text.UTF8Encoding]::new($false).GetBytes(($receipt | ConvertTo-Json -Depth 15))
$f=[IO.File]::Open($path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
try{$f.Write($data,0,$data.Length);$f.Flush($true)}finally{$f.Dispose()}
Need ((MeasureLearner) -le $Grant.acquisition_byte_cap -and $Watch.Elapsed.TotalSeconds -le $Grant.acquisition_cap_seconds) 'Terminal cap exceeded; INVALID'
Write-Host "PR05 CONTROL TERMINAL SHA256: $(HashFile $path)"
Write-Host "STATUS: $status"
Write-Host 'TEST LOCKED'
