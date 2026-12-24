[CmdletBinding()]
param(
 [Parameter(Mandatory=$true)][ValidateSet('Install','Check','Remove')][string]$Mode,
 [string]$GameRoot,
 [switch]$Prompted
)
$ErrorActionPreference='Stop'
Set-StrictMode -Version 2
$interactiveSetup=[string]::IsNullOrWhiteSpace($GameRoot)
try {
 $identity=[Security.Principal.WindowsIdentity]::GetCurrent()
 $principal=[Security.Principal.WindowsPrincipal]::new($identity)
 if(!$principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)){
  if($Prompted -or !$interactiveSetup){throw 'Right-click the CMD file and choose Run as administrator.'}
  Write-Host "Trinity United | $Mode requires administrator access. Waiting for Windows permission..."
  $launchArgs='-NoProfile -ExecutionPolicy Bypass -File "' + $PSCommandPath + '" -Mode ' + $Mode + ' -Prompted'
  $child=Start-Process -FilePath (Join-Path $PSHOME 'powershell.exe') -ArgumentList $launchArgs -Verb RunAs -Wait -PassThru
  exit $child.ExitCode
 }
} catch {
 Write-Host "STOP | Administrator access required. $($_.Exception.Message)" -ForegroundColor Red
 if($interactiveSetup){[void](Read-Host 'Press Enter to close')}
 exit 1
}

$files=[ordered]@{
 'SimCity\d3d9.dll'='5b4d509a5a6cabda138db1ae47ae83453c3b6b84c1f9326825d6a7c2409ef0ae'
 'SimCity\OpenSCP-map-runtime.ini'='4bf3ca1e54160c4cd31e0548a993d3b87540068b78825993e7fb96f52a9af6d8'
 'SimCityData\000_00000_000_000_OpenSCP_MapUI.package'='2b67e77ac16b0906d0583897205ec1ac6029a5d767bcbd91163f070e55dcf962'
 'SimCityData\003_LandPlan_Camera44.package'='da337776bc451d8858db2459c11cfb730dc7a045be8f3c98fa24a127505c3051'
 'SimCityData\OpenSCP_c52f0a2f6c51c7961e80f952c6bc6382f2580e60f4577d40fa727269a32a5129.package'='c52f0a2f6c51c7961e80f952c6bc6382f2580e60f4577d40fa727269a32a5129'
 'SimCityData\000_TrinityUnited_Sewage01.package'='4fa64bcb604960287e7a257e0ef728d4c0446764592fa3e8bf689fd95fa2c606'
 'SimCityData\001_TrinityUnited_Roads02.package'='91d42f1a77ae99898876fd6c96ede553176ac65bcc58282386c5e38ab078c8e6'
 'SimCityData\002_TrinityUnited_Towers100.package'='775cc1b44744c93d43d1383c55c0bd877c22da23232d715a897f7f5271e2ff60'
}
$required=[ordered]@{
 'SimCity\SimCity.exe'='4e5f136a7bf58a52c4b97ed9c9a615a118d4a696e13aa8caa6a0a51fd4516d35'
 'SimCityData\SimCity_App.package'='95b21473b9692c48a879366af226c0768150dbbfd762274b3e01addea7216de0'
 'SimCityData\SimCity_DLC0.package'='7bae9222763752a6cbd8a9c240eb72cf8bc17c2cc86821ca60cb6759c0ef36a1'
 'SimCityData\SimCity_Game.package'='0663accdc5bd2930583604615f7a2c9440e3182b656e31b58f4617ae83344a53'
 'SimCityData\SimCity_Graphics.package'='2ed0d29c1f4856ba6215353ed8d84acb99c79fc952b19ec2ef26f92331d5d4a8'
 'SimCityData\SimCityDataEP1.package'='75464126214762822fa132e21211ba0772cde20a7470422a24544285ea9b9231'
 'SimCityUserData\EcoGame\SimCityDLCEP1-Scripts_287520926.package'='0a3f66804d9a99a626509b42c76d3c308a53f9fb2d84529f621a88bf85043ff9'
 'SimCityUserData\EcoGame\SimCity-Scripts_287520926.package'='77ddced4a23a818673e44c19649732390d8771bc5a1434583032e5841baedd04'
}
$known=@(
 'SimCity_App.package'
 'SimCity_Audio_Banks.package'
 'SimCity_Audio_MusicStreams.package'
 'SimCity_Audio_SpeechBanks.package'
 'SimCity_Audio_Streams.package'
 'SimCity_DLC0.package'
 'SimCity_Game.package'
 'SimCity_Graphics.package'
 'SimCity_RegionTerrain0.package'
 'SimCity_RegionTerrain1.package'
 'SimCityDataEP1.package'
)
function Assert-PlainPath([string]$Path,[bool]$Folder){
 $entry=Get-Item -LiteralPath $Path -Force -ErrorAction Stop
 if($entry.PSIsContainer -ne $Folder -or ($entry.Attributes -band [IO.FileAttributes]::ReparsePoint)){
  throw "Expected a normal file or folder at $Path. Links are unsupported."
 }
}
function Assert-Match([string]$Path,[string]$Hash){
 if(!(Test-Path -LiteralPath $Path -PathType Leaf)){throw "Missing file $Path"}
 Assert-PlainPath $Path $false
 $sha=[Security.Cryptography.SHA256]::Create()
 $stream=[IO.File]::OpenRead($Path)
 try{$digest=[BitConverter]::ToString($sha.ComputeHash($stream)).Replace('-','')}finally{$stream.Dispose();$sha.Dispose()}
 if($digest -ne $Hash){
  throw "Unexpected file version or contents at $Path. Keep the existing file. Check the README."
 }
}
function Assert-Idle {
 if(Get-Process -Name SimCity -ErrorAction SilentlyContinue){throw 'Exit SimCity completely and try again.'}
}
$guard=$null
$held=$false
$exitCode=0
try{
 Write-Host "Trinity United 8 km | RC2 | $Mode" -ForegroundColor Cyan
 if(!$GameRoot){
  Write-Host 'EA app > SimCity properties > Install location > Open folder.'
  Write-Host 'In File Explorer press Ctrl+L, then Ctrl+C. Paste here with Ctrl+V and press Enter.'
  $GameRoot=Read-Host 'Game folder'
 }
 $GameRoot=$GameRoot.Trim().Trim('"')
 if(!$GameRoot){throw 'Cancelled.'}
 if(![IO.Path]::IsPathRooted($GameRoot)){throw 'Use an absolute drive path.'}
 $root=(Get-Item -LiteralPath $GameRoot -Force).FullName
 if([IO.Path]::GetFileName($root) -eq 'SimCity.exe'){$root=Split-Path -LiteralPath $root}
 if(Test-Path -LiteralPath (Join-Path $root 'SimCity.exe')){$root=Split-Path -LiteralPath $root}
 if((Split-Path -Leaf $root) -eq 'SimCityData'){$root=Split-Path -LiteralPath $root}
 $exe=Join-Path $root 'SimCity\SimCity.exe'
 $data=Join-Path $root 'SimCityData'
 foreach($p in @($root,(Join-Path $root 'SimCity'),$data)){Assert-PlainPath $p $true}
 Assert-PlainPath $exe $false
 $guard=New-Object System.Threading.Mutex($false,'Local\TrinityUnitedRC1Setup')
 try{$held=$guard.WaitOne(0)}catch [System.Threading.AbandonedMutexException]{$held=$true}
 if(!$held){throw 'Another copy of Setup is running.'}
 Write-Host "Target: $root"
 if($Mode -ne 'Check'){Assert-Idle}
 $src=Join-Path $PSScriptRoot 'Payload'
 $existing=@()
 if($Mode -ne 'Remove'){
  Write-Host 'Verifying EA build, expansion, offline scripts and package conflicts...'
  foreach($n in $required.Keys){Assert-Match (Join-Path $root $n) $required[$n]}
  foreach($item in Get-ChildItem -LiteralPath $data -File -Filter '*.package' -Force){
   $n='SimCityData\'+$item.Name
   if($item.Name -notin $known -and !$files.Contains($n)){throw "Additional mod or unknown package: $($item.Name). Use a clean game installation."}
  }
 }
 foreach($n in $files.Keys){
  if($Mode -eq 'Install'){Assert-Match (Join-Path $src $n) $files[$n]}
  $path=Join-Path $root $n
  if(Test-Path -LiteralPath $path){
   Assert-Match $path $files[$n]
   $existing+=$n
  }elseif($Mode -eq 'Check'){throw "RC2 file missing: $n"}
 }
 $status=Join-Path $root 'SimCity\OpenSCP-map-runtime.status.json'
 if($Mode -eq 'Check'){
  Write-Host 'PASS | All eight installed mod files match RC2.' -ForegroundColor Green
  $game=@(Get-Process -Name SimCity -ErrorAction SilentlyContinue)
  if($game.Count -eq 0){Write-Host 'File check only. Run Check runtime again at the single-player menu.'}
  else{
   if($game.Count -ne 1){throw 'More than one SimCity process is running.'}
   if($game[0].Path -and $game[0].Path -ne $exe){throw 'EA launched a different installation.'}
   Assert-PlainPath $status $false
   if((Get-Item -LiteralPath $status).LastWriteTimeUtc -lt $game[0].StartTime.ToUniversalTime()){throw 'The runtime report is from an earlier launch.'}
   $r=Get-Content -LiteralPath $status -Raw | ConvertFrom-Json
   if($r.contract -ne 'openscp.native-8k/2026-12-14-r12' -or $r.state -ne 'active' -or !$r.hooksInstalled -or !$r.contourEnabled -or $r.discoveredMaps -ne 1 -or $r.configuredEnvironment -ne '0x0b3f9631'){throw 'Runtime is not active for Trinity United. Do not open a city.'}
   Write-Host 'PASS | OpenSCP R12 is active for this launch. One map detected.' -ForegroundColor Green
  }
 }elseif($Mode -eq 'Install'){
  if($existing.Count -eq $files.Count){Write-Host 'Already installed and verified.' -ForegroundColor Green}
  elseif($existing.Count){throw 'Partial installation. Run Uninstall first, then Install.'}
  else{
   Write-Host 'Adds eight files, including the OpenSCP d3d9.dll runtime. Use offline only.'
   $added=@()
   try{
    foreach($n in $files.Keys){
     Assert-Idle
     $path=Join-Path $root $n
     [IO.File]::Copy((Join-Path $src $n),$path,$false)
     $added+=$n
     Assert-Match $path $files[$n]
    }
   }catch{
    $reason=$_
    foreach($n in $added){
     $path=Join-Path $root $n
     try{Assert-Match $path $files[$n];[IO.File]::Delete($path)}catch{Write-Warning "Inspect $path"}
    }
    throw $reason
   }
   Write-Host 'PASS | Installed and verified eight files. Start through EA, then run Check runtime at the menu.' -ForegroundColor Green
  }
 }else{
  [array]::Reverse($existing)
  foreach($n in $existing){
   Assert-Idle
   $path=Join-Path $root $n
   Assert-Match $path $files[$n]
   [IO.File]::Delete($path)
  }
  Write-Host "Removed $($existing.Count) matching mod files. Saves and runtime diagnostic logs were left alone." -ForegroundColor Green
 }
}catch{
 Write-Host "STOP | $($_.Exception.Message)" -ForegroundColor Red
 Write-Host 'See README.html and Setup/Details.txt.'
 $exitCode=1
}finally{
 if($held){$guard.ReleaseMutex()}
 if($null -ne $guard){$guard.Dispose()}
}
if($interactiveSetup){[void](Read-Host 'Press Enter to close')}
exit $exitCode
