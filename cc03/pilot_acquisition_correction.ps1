# CC03 PR05 one-shot pre-acquisition correction controller. Original controller stays frozen.
# Scientific Pilot B; observations are not hard-enforcement proofs.
# The terminal file is a PRECOMMIT: only a matching post-write witness is usable.
param(
    [Parameter(Mandatory=$true)][string]$GrantPath,
    [Parameter(Mandatory=$true)][string]$GrantSHA256,
    [Parameter(Mandatory=$true)][string]$CorrectionReceiptPath,
    [Parameter(Mandatory=$true)][string]$CorrectionReceiptSHA256
)
$ErrorActionPreference='Stop'
$Watch=[Diagnostics.Stopwatch]::StartNew()
$Repo=Split-Path $PSScriptRoot -Parent
$Root=Join-Path $env:LOCALAPPDATA 'ICC_CC03_PILOT_PR04_V01'
$Python=Join-Path $env:LOCALAPPDATA 'Programs\Python\Python312\python.exe'
$Control=Join-Path $Root 'control-pr05'
$Learner=Join-Path $Root 'learner-pr05'
$PriorArchive=Join-Path $Root 'control-pr05-invalid-8d31f7d6'
$CorrectionMarker=Join-Path $Root 'pr05-correction-consumed.json'
$PriorSeconds=0.7695128
$PriorControlBytes=6111L
$PriorFloorDelta=0L
function ActiveSeconds { $PriorSeconds+$Watch.Elapsed.TotalSeconds }
$Utf8=[Text.UTF8Encoding]::new($false)
$Records=@();$D=$null;$Verified=$null;$Reason=$null;$ControlCreated=$false
$Status='PILOT_INVALID';$Stage='PRECHECK';$Observed=@{}
$QpcFrequency=[Diagnostics.Stopwatch]::Frequency
function Need([bool]$ok,[string]$message){if(-not $ok){throw $message}}
function HashFile([string]$path){(Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant()}
function Q([string]$v){
    Need (-not $v.Contains('"') -and -not $v.EndsWith('\')) 'Invalid process argument'
    return '"'+$v+'"'
}
function NewFile([string]$path,[byte[]]$data){
    $f=[IO.File]::Open($path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
    try{$f.Write($data,0,$data.Length);$f.Flush($true)}finally{$f.Dispose()}
    Need ((Get-Item -LiteralPath $path).Length -eq $data.Length) 'Receipt size mismatch'
}
$Sid=[Security.Principal.WindowsIdentity]::GetCurrent().User.Value
$Allowed=@($Sid,'S-1-5-18','S-1-5-32-544')
function CheckPrivate([string]$p){
    $item=Get-Item -LiteralPath $p -Force
    Need ($item.PSIsContainer -and -not ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) 'Private directory identity'
    $a=Get-Acl -LiteralPath $p
    Need ($a.GetOwner([Security.Principal.SecurityIdentifier]).Value -in $Allowed) 'Private owner mismatch'
    foreach($ace in $a.GetAccessRules($true,$true,[Security.Principal.SecurityIdentifier])){
        if($ace.AccessControlType -eq 'Allow'){Need ($ace.IdentityReference.Value -in $Allowed) 'Unexpected private allow principal'}
    }
}
function MeasurePilotArtifacts {
    $live=0L;$learnerLive=0L;$controlLive=0L
    foreach($r in @($Control,$Learner,$PriorArchive)){
        if(-not (Test-Path -LiteralPath $r)){continue}
        foreach($f in Get-ChildItem -LiteralPath $r -Recurse -Force){
            Need (-not ($f.Attributes -band [IO.FileAttributes]::ReparsePoint)) 'Unexpected output link'
            if($f.PSIsContainer){continue}
            $live+=[long]$f.Length
            if($r -eq $Learner){$learnerLive+=[long]$f.Length}else{$controlLive+=[long]$f.Length}
            if(-not $Observed.ContainsKey($f.FullName) -or $Observed[$f.FullName] -lt $f.Length){$Observed[$f.FullName]=[long]$f.Length}
        }
    }
    if(Test-Path -LiteralPath $CorrectionMarker){
        $m=Get-Item -LiteralPath $CorrectionMarker -Force
        Need (-not $m.PSIsContainer -and -not ($m.Attributes -band [IO.FileAttributes]::ReparsePoint)) 'Correction marker identity'
        $live+=[long]$m.Length;$controlLive+=[long]$m.Length
        if(-not $Observed.ContainsKey($m.FullName) -or $Observed[$m.FullName] -lt $m.Length){$Observed[$m.FullName]=[long]$m.Length}
    }
    $high=$PriorFloorDelta;$lhigh=0L;$chigh=$PriorFloorDelta
    foreach($k in $Observed.Keys){
        $n=[long]$Observed[$k];$high+=$n
        if($k.StartsWith($Learner+'\',[StringComparison]::OrdinalIgnoreCase)){$lhigh+=$n}else{$chigh+=$n}
    }
    [PSCustomObject]@{Live=$live;HighWaterSum=$high;LearnerLive=$learnerLive;ControlLive=$controlLive;LearnerHigh=$lhigh;ControlHigh=$chigh}
}
function CheckRoom($u,[long]$reserve){
    Need ($u.LearnerHigh -le 167772160 -and $u.ControlHigh+$reserve -le 33554432 -and $u.HighWaterSum+$reserve -le 201326592) 'Observed artifact limit'
}
# One sequential stage monitor, reused for clock/admission/learner/readback.
# Logs stay in private control allocation; no raw TRAIN data is printed.
function RunStage([string]$Name,[string[]]$Arguments,[string]$Working,[double]$Limit,[double]$GlobalDeadline){
    Need ((ActiveSeconds) -lt $GlobalDeadline) 'No stage time remains'
    CheckRoom (MeasurePilotArtifacts) 1048576
    $info=[Diagnostics.ProcessStartInfo]::new()
    $info.FileName=$Python
    $info.Arguments=(($Arguments | ForEach-Object {Q $_}) -join ' ')
    $info.WorkingDirectory=$Working
    $info.UseShellExecute=$false;$info.CreateNoWindow=$true
    $info.RedirectStandardOutput=$true;$info.RedirectStandardError=$true
    $info.EnvironmentVariables.Clear()
    $info.EnvironmentVariables['SystemRoot']=$env:SystemRoot
    $info.EnvironmentVariables['WINDIR']=$env:SystemRoot
    $info.EnvironmentVariables['TEMP']=$Working
    $info.EnvironmentVariables['TMP']=$Working
    $info.EnvironmentVariables['PATH']=(Split-Path $Python -Parent)+';'+$env:SystemRoot+'\System32'
    $out=Join-Path $Control "$Name.stdout"
    $err=Join-Path $Control "$Name.stderr"
    $obs=Join-Path $Control "$Name.observations.jsonl"
    $p=[Diagnostics.Process]::new();$p.StartInfo=$info
    $o=$null;$e=$null;$log=$null;$tasks=@();$started=$false;$exited=$false
    $pidRecorded=$null;$exit=$null;$samples=0;$peak=0L;$threads=0;$fault=$null
    $begin=(ActiveSeconds);$beginQpc=[Diagnostics.Stopwatch]::GetTimestamp()
    $firstSample=$null;$lastSample=$null;$maxGap=0.0
    try{
        $o=[IO.File]::Open($out,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::ReadWrite)
        $e=[IO.File]::Open($err,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::ReadWrite)
        $log=[IO.StreamWriter]::new([IO.File]::Open($obs,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read),$Utf8)
        $log.AutoFlush=$true
        Need ($p.Start()) 'Process launch failed'
        $started=$true;$pidRecorded=$p.Id
        $tasks=[Threading.Tasks.Task[]]@($p.StandardOutput.BaseStream.CopyToAsync($o),$p.StandardError.BaseStream.CopyToAsync($e))
        while(-not $p.HasExited){
            $now=(ActiveSeconds)
            Need (($now-$begin) -lt $Limit -and $now -lt $GlobalDeadline) 'Stage deadline; no verified preventive terminal'
            try{
                $p.Refresh();$rss=[long]$p.WorkingSet64;$pk=[long]$p.PeakWorkingSet64;$th=[int]$p.Threads.Count
                $peak=[Math]::Max($peak,$pk);$threads=[Math]::Max($threads,$th)
            }catch{if($p.HasExited){break}else{throw}}
            $u=MeasurePilotArtifacts
            $qpc=[Diagnostics.Stopwatch]::GetTimestamp()
            if($samples -eq 0){$firstSample=$now;$maxGap=$now-$begin}else{$maxGap=[Math]::Max($maxGap,$now-$lastSample)}
            $lastSample=$now;$samples++
            $j=Join-Path $Learner 'journal.jsonl'
            $jb=if(Test-Path -LiteralPath $j){(Get-Item -LiteralPath $j).Length}else{0}
            $sample=[ordered]@{Stage=$Name;PID=$pidRecorded;Seq=$samples;ActiveSeconds=$now;QpcTicks=$qpc;RSS=$rss;PeakRSS=$pk;Threads=$th;LiveBytes=$u.Live;ObservedFileHighWater=$u.HighWaterSum;LearnerJournalBytes=$jb}
            $log.WriteLine(($sample | ConvertTo-Json -Compress))
            Need ($peak -le 2147483648L -and $threads -le 4) 'Observed worker resource breach'
            CheckRoom $u 1048576
            Start-Sleep -Milliseconds 50
        }
    }catch{$fault=$_.Exception.Message}
    finally{
        if($started){
            try{
                if(-not $p.HasExited){$p.Kill()}
                $exited=$p.WaitForExit(1000)
                Need $exited 'Direct process exit not confirmed'
                $exit=$p.ExitCode
                if($tasks.Count -gt 0){Need ([Threading.Tasks.Task]::WaitAll($tasks,500)) 'Stream drain incomplete'}
            }catch{$fault=$_.Exception.Message}
        }
        if($null -ne $log){$log.Dispose()}
        if($null -ne $o){$o.Dispose()}
        if($null -ne $e){$e.Dispose()}
        $p.Dispose()
    }
    $end=(ActiveSeconds)
    $endQpc=[Diagnostics.Stopwatch]::GetTimestamp()
    try{
        Need ($started -and $exited -and $exit -eq 0 -and $samples -gt 0) 'Missing successful process terminal or observations'
        Need ($end-$begin -le $Limit -and $end -le $GlobalDeadline) 'Stage terminal deadline exceeded'
        CheckRoom (MeasurePilotArtifacts) 1048576
        Need ((Get-Item -LiteralPath $out).Length -le 65536) 'Unexpected process summary size'
    }catch{if($null -eq $fault){$fault=$_.Exception.Message}}
    if($null -ne $lastSample){$maxGap=[Math]::Max($maxGap,$end-$lastSample)}
    $record=[ordered]@{Stage=$Name;Launched=$started;PID=$pidRecorded;ExitCode=$exit;DirectProcessExited=$exited;BeginSeconds=$begin;EndSeconds=$end;ElapsedSeconds=$end-$begin;BeginQpc=$beginQpc;EndQpc=$endQpc;QpcFrequency=$QpcFrequency;Samples=$samples;FirstSampleSeconds=$firstSample;LastSampleSeconds=$lastSample;MaxObservationGapSeconds=$maxGap;PeakRSSObserved=$peak;MaxThreadsObserved=$threads;ObservationSHA256=if(Test-Path -LiteralPath $obs){HashFile $obs}else{$null};StdoutSHA256=if(Test-Path -LiteralPath $out){HashFile $out}else{$null};StderrSHA256=if(Test-Path -LiteralPath $err){HashFile $err}else{$null};Reason=$fault}
    [PSCustomObject]@{Record=$record;Fault=$fault;OutputPath=$out}
}
try{
    Need ([IO.Path]::IsPathRooted($GrantPath) -and [IO.Path]::IsPathRooted($CorrectionReceiptPath)) 'Absolute authority paths required'
    $GrantPath=(Resolve-Path -LiteralPath $GrantPath).ProviderPath
    $CorrectionReceiptPath=(Resolve-Path -LiteralPath $CorrectionReceiptPath).ProviderPath
    Need ($GrantSHA256 -ceq '6694be3503d27c6a12c4dc841bd843a7e6d37646e933f6c969c2a530bd745b17') 'Frozen Owner grant required'
    Need ((HashFile $CorrectionReceiptPath) -ceq $CorrectionReceiptSHA256) 'Exact correction disposition required'
    $CorrectionRaw=[IO.File]::ReadAllBytes($CorrectionReceiptPath)
    Need ($CorrectionRaw.Length -le 65536) 'Correction disposition size'
    $Correction=$Utf8.GetString($CorrectionRaw) | ConvertFrom-Json
    Need ($Correction.schema -ceq 'icc-pr05-preacquisition-correction/1' -and $Correction.decision -ceq 'OWNER_CORRECTION_APPROVED' -and $Correction.owner_grant_sha256 -ceq $GrantSHA256 -and $Correction.controller_sha256 -ceq (HashFile $PSCommandPath) -and $Correction.prior_terminal_sha256 -ceq '8d31f7d69dab7f0d9aff96bc4814617517f27dfd9c9f8c9fdae261e8f23621b6' -and $Correction.prior_stderr_sha256 -ceq 'de5cd04c34ffc3bcefdf5266ac312353c0f03474a79164cc4c48af6099533ae6' -and $Correction.prior_seconds -eq $PriorSeconds -and $Correction.prior_control_bytes -eq $PriorControlBytes -and $Correction.scientific_runs_started -eq 0 -and $Correction.scientific_retry -eq 0 -and $Correction.test -ceq 'LOCKED' -and $Correction.heldout_release_authorized -eq $false) 'Correction scope mismatch'
    Need ((HashFile $GrantPath) -ceq $GrantSHA256) 'Exact Owner grant required'
    $Grant=Get-Content -LiteralPath $GrantPath -Raw | ConvertFrom-Json
    Need ($Grant.schema -ceq 'icc-cc03/pilot-pr05-owner-grant/1' -and $Grant.decision -ceq 'APPROVED' -and $Grant.phase -ceq 'PR05' -and $Grant.acquisition_authorized -eq $true -and $Grant.learner_delivery_authorized -eq $true -and $Grant.test -ceq 'LOCKED') 'PR05 remains locked'
    Need ($Grant.authority -ceq '4c836df97ff1fbc352791038a9cd643759906084' -and $Grant.candidate -ceq '7f68e91b74ae18301844fbcf10648035f69cec18' -and $Grant.public_receipt -ceq '8f964e0e80e2731c51b6a2fab3a6cb19892318478ee6f6e5a4ae32ca94fa18a4' -and $Grant.train_seal -ceq '0426e942acc9c8628b21859e2e38a79da3aa6de16227bad488dd49b5810e8079' -and $Grant.audit_seal -ceq '8419fce5c5cfb95a0e8814e8d9d05226ec5728b5332db56fa263b6cf480c8800') 'Authority/data binding mismatch'
    Need ($Grant.integration_acceptance -cmatch '^[0-9a-f]{64}$' -and $Grant.integration_candidate -cmatch '^[0-9a-f]{40}$') 'Distinct acceptance pin required'
    Need ($Grant.integration_source.'cc03/pilot_acquisition.ps1' -ceq (HashFile (Join-Path $PSScriptRoot 'pilot_acquisition.ps1'))) 'Control source mismatch'
    foreach($n in @('pilot_admission.py','pilot_learner.py')){
        Need ($Grant.integration_source.PSObject.Properties["cc03/$n"].Value -ceq (HashFile (Join-Path $PSScriptRoot $n))) 'Integration source drift'
    }
    Need ($Grant.preparation_charge_seconds -eq 90 -and $Grant.acquisition_cap_seconds -eq 1500 -and $Grant.evaluation_reserve_seconds -eq 210 -and $Grant.preparation_byte_charge -eq 4194304 -and $Grant.acquisition_byte_cap -eq 201326592 -and $Grant.evaluation_byte_reserve -eq 62914560 -and $Grant.terminal_reserve_ns -eq 15000000000 -and $Grant.terminal_byte_reserve -eq 1048576 -and $Grant.step_reserve_ns -gt 0 -and $Grant.step_reserve_ns -lt 1470000000000) 'Exact prospective allocation required'
    CheckPrivate $Root
    Need ((Get-Acl -LiteralPath $Root).AreAccessRulesProtected) 'Private root inheritance not protected'
    CheckPrivate (Join-Path $Root 'train-prepared')
    CheckPrivate (Join-Path $Root 'audit')
    Need (-not (Test-Path -LiteralPath $Learner) -and -not (Test-Path -LiteralPath $PriorArchive) -and -not (Test-Path -LiteralPath $CorrectionMarker)) 'Correction already consumed or learner exists; no retry'
    CheckPrivate $Control
    $OldTerminal=Join-Path $Control 'control-terminal.json'
    Need ((HashFile $OldTerminal) -ceq $Correction.prior_terminal_sha256) 'Prior terminal hash mismatch'
    $Old=Get-Content -LiteralPath $OldTerminal -Raw | ConvertFrom-Json
    Need ($Old.Schema -ceq 'icc-pr05-pilot-control-terminal/2' -and $Old.Status -ceq 'PENDING_POSTWRITE_WITNESS' -and $Old.ProposedStatus -ceq 'PILOT_INVALID' -and $Old.Stage -ceq 'ADMISSION' -and $Old.Reason -ceq 'ADMISSION failed' -and $Old.GrantSHA256 -ceq $GrantSHA256 -and $null -eq $Old.PermitSHA256 -and $null -eq $Old.AdmissionSHA256 -and $null -eq $Old.WorkerTerminalSHA256 -and $null -eq $Old.VerifiedAcquisition -and $Old.Test -ceq 'LOCKED' -and $Old.HeldoutReleaseAuthorized -eq $false) 'Prior terminal not eligible'
    Need ($Old.ProcessRecords.Count -eq 2 -and $Old.ProcessRecords[0].Stage -ceq 'CLOCK' -and $Old.ProcessRecords[0].ExitCode -eq 0 -and $Old.ProcessRecords[1].Stage -ceq 'ADMISSION' -and $Old.ProcessRecords[1].ExitCode -eq 1 -and $Old.ProcessRecords[1].StderrSHA256 -ceq $Correction.prior_stderr_sha256) 'Prior process roster mismatch'
    $OldPins=@{'control-terminal.json'=$Correction.prior_terminal_sha256}
    foreach($pr in $Old.ProcessRecords){
        Need ($pr.Launched -eq $true -and $pr.DirectProcessExited -eq $true) 'Prior process exit not verified'
        $OldPins[($pr.Stage+'.stdout')]=$pr.StdoutSHA256
        $OldPins[($pr.Stage+'.stderr')]=$pr.StderrSHA256
        $OldPins[($pr.Stage+'.observations.jsonl')]=$pr.ObservationSHA256
    }
    $OldFiles=@(Get-ChildItem -LiteralPath $Control -Force)
    Need ($OldFiles.Count -eq $OldPins.Count -and $OldPins.Count -eq 7) 'Prior artifact roster mismatch'
    $OldBytes=0L
    foreach($f in $OldFiles){
        Need (-not $f.PSIsContainer -and -not ($f.Attributes -band [IO.FileAttributes]::ReparsePoint) -and $OldPins.ContainsKey($f.Name)) 'Prior artifact identity'
        Need ((HashFile $f.FullName) -ceq $OldPins[$f.Name]) 'Prior artifact drift'
        $OldBytes+=[long]$f.Length
    }
    Need ($OldBytes -le $PriorControlBytes) 'Prior high-water mismatch'
    $PriorFloorDelta=$PriorControlBytes-$OldBytes
    Need ($PriorControlBytes+$CorrectionRaw.Length+1048576 -le 33554432) 'Correction reserve unavailable'
    Need ((ActiveSeconds)+20 -lt 1460) 'Correction time reserve unavailable'
    Need ((HashFile $Python) -ceq '4d6f5f81a4bca11191c4c7c6b43632694d0a4ce74e068619d8fdc161d469859a') 'Interpreter mismatch'
    Need ((HashFile (Join-Path $Root 'public-receipt.json')) -ceq $Grant.public_receipt) 'Public receipt mismatch'
    Need ($env:PROCESSOR_ARCHITECTURE -ceq 'AMD64' -and $env:PROCESSOR_IDENTIFIER -ceq 'Intel64 Family 6 Model 189 Stepping 1, GenuineIntel') 'CPU identity mismatch'
    $os=Get-ItemProperty -LiteralPath 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion'
    Need ($os.CurrentBuildNumber -eq '26300' -and $os.UBR -eq 9974) 'Windows identity mismatch'
    # Owner-authorized, single-use lifecycle transition: preserve every byte.
    # The marker is committed before the move. Any interruption is fail-closed.
    NewFile $CorrectionMarker $CorrectionRaw
    Need ((HashFile $CorrectionMarker) -ceq $CorrectionReceiptSHA256) 'Correction marker readback'
    [IO.Directory]::Move($Control,$PriorArchive)
    CheckPrivate $PriorArchive
    foreach($name in $OldPins.Keys){Need ((HashFile (Join-Path $PriorArchive $name)) -ceq $OldPins[$name]) 'Archived evidence drift'}
    New-Item -ItemType Directory -Path $Control | Out-Null
    $ControlCreated=$true;CheckPrivate $Control
    CheckRoom (MeasurePilotArtifacts) 1048576
    $Stage='CLOCK'
    $r=RunStage 'CLOCK' @('-I','-S','-B','-c','import time; print(time.monotonic_ns())') $Control 5 1460
    $Records+=@($r.Record);Need ($null -eq $r.Fault) 'CLOCK failed'
    $ClockNs=[long](Get-Content -LiteralPath $r.OutputPath -Raw)
    Need ($ClockNs -gt 0) 'Clock observation invalid'
    # End observation gives conservative shared deadline. Learner ends by 1460 s;
    # readback ends by 1480 s; 5 s control overhead and 15 s terminal reserve remain.
    # The learner's own 15 s terminal reserve is inside its deadline.
    $Deadline=$ClockNs+[long]((1460-(ActiveSeconds))*1000000000)
    $Stage='ADMISSION'
    $r=RunStage 'ADMISSION' @('-I','-S','-B',(Join-Path $PSScriptRoot 'pilot_admission.py'),$Repo,$Root,$GrantPath,$GrantSHA256,([string]$Deadline)) $Control 15 1460
    $Records+=@($r.Record);Need ($null -eq $r.Fault) 'ADMISSION failed'
    $D=Get-Content -LiteralPath $r.OutputPath -Raw | ConvertFrom-Json
    Need ($D.learner_root -eq $Learner -and $D.delivery_bytes -eq 9312 -and $D.test -ceq 'LOCKED') 'TRAIN delivery binding mismatch'
    CheckPrivate $Learner;CheckPrivate (Join-Path $Learner 'cc03')
    Need ((HashFile (Join-Path $Learner 'permit.json')) -ceq $D.permit_sha256) 'Permit readback'
    Need (Test-Path -LiteralPath (Join-Path $Control 'admission.json') -PathType Leaf) 'Admission receipt absent'
    Need ((ActiveSeconds)+15+($Grant.step_reserve_ns/1000000000) -lt 1460) 'Insufficient learner reserve'
    $Stage='LEARNER'
    $r=RunStage 'LEARNER' @('-I','-S','-B',(Join-Path $Learner 'pilot_learner.py'),$D.permit_sha256) $Learner 1460 1460
    $Records+=@($r.Record);Need ($null -eq $r.Fault) 'LEARNER failed; preserve reached work'
    $Stage='READBACK'
    Need ((ActiveSeconds) -lt 1460) 'Readback reserve exhausted'
    $r=RunStage 'READBACK' @('-I','-S','-B',(Join-Path $PSScriptRoot 'pilot_admission.py'),'verify',$Repo,$Learner,$Control,$GrantSHA256,$D.permit_sha256) $Control 20 1480
    $Records+=@($r.Record);Need ($null -eq $r.Fault) 'READBACK failed'
    $Verified=Get-Content -LiteralPath $r.OutputPath -Raw | ConvertFrom-Json
    Need ($Verified.test -ceq 'LOCKED' -and $Verified.verified_sha256 -ceq (HashFile (Join-Path $Control 'verified-acquisition.json'))) 'Verified acquisition binding'
    if($Verified.status -ceq 'COMPLETE' -and $Verified.completed_updates -eq 6000){
        $Status='ACQUISITION_COMPLETE_PENDING_DISTINCT_ACCEPTANCE'
    }elseif($Verified.status -ceq 'PREVENTIVE_STOP'){
        $Status='PILOT_RESOURCE_LIMIT_UNRESOLVED_PENDING_DISTINCT_ACCEPTANCE'
    }else{throw 'Invalid acquisition outcome'}
    $Stage='TERMINAL'
}catch{
    $Reason=$_.Exception.Message
    $Status=if($ControlCreated){'PILOT_INVALID'}else{'PILOT_UNRESOLVED_NO_ADMISSION'}
}
# Receipt alone is deliberately never a successful disposition. The receiving
# gate must bind the exact receipt SHA to the observed post-write witness.
try{
    if(-not $ControlCreated){throw 'No authorized control allocation; no work launched'}
    $u=MeasurePilotArtifacts
    CheckRoom $u 1048576
    Need ((ActiveSeconds) -le 1485) 'Terminal reserve exhausted'
    $workerPath=Join-Path $Learner 'worker-terminal.json'
    $workerHash=if(Test-Path -LiteralPath $workerPath){HashFile $workerPath}else{$null}
    $admissionPath=Join-Path $Control 'admission.json'
    $admissionHash=if(Test-Path -LiteralPath $admissionPath){HashFile $admissionPath}else{$null}
    $receipt=[ordered]@{Schema='icc-pr05-pilot-control-terminal/2';Status='PENDING_POSTWRITE_WITNESS';ProposedStatus=$Status;Stage=$Stage;Reason=$Reason;GrantSHA256=$GrantSHA256;CorrectionReceiptSHA256=$CorrectionReceiptSHA256;PriorTerminalSHA256=$Correction.prior_terminal_sha256;PriorSecondsCharged=$PriorSeconds;PriorControlBytesCharged=$PriorControlBytes;PermitSHA256=if($null -ne $D){$D.permit_sha256}else{$null};AdmissionSHA256=$admissionHash;WorkerTerminalSHA256=$workerHash;VerifiedAcquisition=$Verified;ProcessRecords=$Records;ElapsedBeforeReceiptSeconds=(ActiveSeconds);ObservedFilesBeforeReceipt=$u;AbsentWork=if($null -eq $Verified){'Unverified; inspect retained worker journal/terminal, do not infer zero'}else{$null};HardEnforcementProven=$false;FullProcessTreeObservation=$false;ExactCumulativeWritesProven=$false;SameWorkerFPFlagsProven=$false;NetworkEnforced=$false;OSRoleIsolationProven=$false;ObservationScope='DIRECT_SEQUENTIAL_PROCESSES_AND_FILE_HIGH_WATER';Test='LOCKED';HeldoutReleaseAuthorized=$false}
    $path=Join-Path $Control 'control-terminal.json'
    $data=$Utf8.GetBytes(($receipt | ConvertTo-Json -Depth 16))
    Need ($data.Length -le 1048576) 'Terminal evidence reserve exceeded'
    CheckRoom $u $data.Length
    NewFile $path $data
    $hash=HashFile $path
    $actual=[IO.File]::ReadAllBytes($path)
    Need ([Convert]::ToBase64String($actual) -ceq [Convert]::ToBase64String($data)) 'Terminal readback mismatch'
    $final=MeasurePilotArtifacts;CheckRoom $final 0
    $elapsed=(ActiveSeconds)
    Need ($elapsed -le 1500) 'Terminal time cap exceeded'
    # Mandatory separate observation, emitted only after receipt and accounting.
    # No TEST grant or successful closure can be inferred from the precommit.
    $witness=[ordered]@{Schema='icc-pr05-postwrite-witness/1';TerminalSHA256=$hash;Status=$Status;CorrectionReceiptSHA256=$CorrectionReceiptSHA256;PriorTerminalSHA256=$Correction.prior_terminal_sha256;PriorSecondsCharged=$PriorSeconds;PriorControlBytesCharged=$PriorControlBytes;ElapsedSeconds=$elapsed;ObservedFileHighWater=$final.HighWaterSum;LearnerHigh=$final.LearnerHigh;ControlHigh=$final.ControlHigh;Test='LOCKED';HeldoutReleaseAuthorized=$false}
    Write-Host ('PR05 POSTWRITE WITNESS: '+($witness | ConvertTo-Json -Compress))
}catch{
    Write-Host ('PR05 FINAL DISPOSITION: '+$(if($ControlCreated){'PILOT_INVALID'}else{'PILOT_UNRESOLVED_NO_ADMISSION'}))
    Write-Host 'Postwrite witness absent; retained receipt cannot authorize acceptance.'
    Write-Host 'TEST LOCKED'
    throw
}
Write-Host 'TEST LOCKED'
