[CmdletBinding()]
param([Parameter(Mandatory=$true)][ValidateSet('Install','Check','Remove')][string]$Mode,[string]$GameRoot)
$ErrorActionPreference='Stop'
Set-StrictMode -Version 2
$files=[ordered]@{
 'SimCityData\003_LandPlan_Camera44.package'='da337776bc451d8858db2459c11cfb730dc7a045be8f3c98fa24a127505c3051'
 'SimCity\OpenSCP-map-runtime.ini'='4bf3ca1e54160c4cd31e0548a993d3b87540068b78825993e7fb96f52a9af6d8'
 'SimCityData\OpenSCP_7169352f184589604f777b361677b31ec264c83247f531506face9c95b279a84.package'='7169352f184589604f777b361677b31ec264c83247f531506face9c95b279a84'
 'SimCityData\OpenSCP_74c5d188e7bee4fd03acf2e444543f22d35adf769450289e7b9e49f5df1c026d.package'='74c5d188e7bee4fd03acf2e444543f22d35adf769450289e7b9e49f5df1c026d'
 'SimCityData\OpenSCP_c52f0a2f6c51c7961e80f952c6bc6382f2580e60f4577d40fa727269a32a5129.package'='c52f0a2f6c51c7961e80f952c6bc6382f2580e60f4577d40fa727269a32a5129'
 'SimCityData\000_00000_000_000_OpenSCP_MapUI.package'='acb6457ae32dacd402f494287d8f16ee3415cce19fff0f37342f882fa47f49ec'
 'SimCityData\000_TrinityUnited_Sewage01.package'='a9655fcd913394da9eb4a9f7321599b6ff84a4bdd21156723879eeb1ea1460ec'
 'SimCityData\OpenSCP_1d1243d86c3f7858f31eebb2e0438b690f9da6bd95aaaaf9a1fe56044e23af4c.package'='1d1243d86c3f7858f31eebb2e0438b690f9da6bd95aaaaf9a1fe56044e23af4c'
 'SimCityData\OpenSCP_554a0f858fac9c28c407b2359f8f11cbcd2a00b679c0e3e1f70fd0d10c329b17.package'='554a0f858fac9c28c407b2359f8f11cbcd2a00b679c0e3e1f70fd0d10c329b17'
 'SimCityData\OpenSCP_21d60f6011ba1a5f2430f40cdaebc83ca663549bce4ae44ba4dd1ec18d3518ec.package'='21d60f6011ba1a5f2430f40cdaebc83ca663549bce4ae44ba4dd1ec18d3518ec'
 'SimCityData\OpenSCP_9e590ab7ecdb62eee11d8f2ea8c298ecda0ce69a8268abdd00f099e4589ffe5b.package'='9e590ab7ecdb62eee11d8f2ea8c298ecda0ce69a8268abdd00f099e4589ffe5b'
 'SimCityData\001_TrinityUnited_Roads02.package'='8dd1085d70e30a52e3eb571402933a977960cfbda8438ab20cff8fe779839269'
 'SimCityData\002_TrinityUnited_Counts.package'='5a346f9b3342679526d52a80001c008c71d31deb797f1ed44430a2d4e4ae13de'
 'SimCity\d3d9.dll'='5b4d509a5a6cabda138db1ae47ae83453c3b6b84c1f9326825d6a7c2409ef0ae'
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
$known=@('SimCity_App.package','SimCity_Audio_Banks.package','SimCity_Audio_MusicStreams.package','SimCity_Audio_SpeechBanks.package','SimCity_Audio_Streams.package','SimCity_DLC0.package','SimCity_Game.package','SimCity_Graphics.package','SimCity_RegionTerrain0.package','SimCity_RegionTerrain1.package','SimCityDataEP1.package')
$ep=Join-Path ([Environment]::GetFolderPath('ApplicationData')) 'SimCity\EcoGame\SimCityDLCEP1-Scripts_287520926.package'
$original='0a3f66804d9a99a626509b42c76d3c308a53f9fb2d84529f621a88bf85043ff9'
$patched='e72f163fec245d418b0c7b11328f9b46b6a0662cf4c8e3320982d4d8d53ad7ea'
function Set-Expansion([bool]$Enable){
 $backup=$ep+'.Trinity-RC3.original'
 if(!(Test-Path -LiteralPath $ep)){throw 'Launch Cities of Tomorrow in single-player once under this Windows account and quit.'}
 $hash=Read-Hash $ep
 if($hash -notin @($original,$patched)){throw 'Unknown Cities of Tomorrow version. No expansion changes made.'}
 if(!$Enable -and $hash -eq $original){return}
 if($hash -eq $original -and !(Test-Path -LiteralPath $backup)){[IO.File]::Copy($ep,$backup,$false)}
 Confirm-File $backup $original
 $target=if($Enable){$patched}else{$original}
 if($hash -eq $target){return}
 $bytes=[IO.File]::ReadAllBytes($backup)
 if($Enable){
  foreach($d in @(7851237,7851314,7851524,7851932,7852098,7852434,7852629,7853109,7853559,7853692,7854079,7854335,7854581,7854624,7854975,7855356,7855420,7855803,7856110,7856272,7856387,7856832,7856996,7857209,7857435,7857729,7857940,7858354,7858643,7858825,7859009,7859223,7859570,7859918,7860120,7860378,7860728,7860835,7861007,7861455,7861659,7862009,7862144,7862501,7862619,7863028,7863045,7863353,7863797,7863831,7864137,7864550,7864902,7865304,7865573,7865844,7865905,7866168,7866480,7866816,7867059,7867188,7867547,7867827,7868057,7868327,7868479)){
   $i=$d -shr 8
   $bytes[$i]=$bytes[$i] -bxor ($d -band 255)
  }
 }
 $tmp=$ep+'.'+[guid]::NewGuid().ToString('N')
 $prior=$tmp+'.old'
 try{
  [IO.File]::WriteAllBytes($tmp,$bytes)
  Confirm-File $tmp $target
  Confirm-File $ep $hash
  Confirm-Idle
  [IO.File]::Replace($tmp,$ep,$prior)
  try{Confirm-File $prior $hash; Confirm-File $ep $target}
  catch{[IO.File]::Replace($prior,$ep,$tmp);throw}
  [IO.File]::Delete($prior)
 }finally{if([IO.File]::Exists($tmp)){[IO.File]::Delete($tmp)}}
}

$receipt='Trinity-United-8km-RC3.installed'
$version='Trinity United RC3 '+'8dd1085d70e30a52'
$interactive=[string]::IsNullOrWhiteSpace($GameRoot)
$mutex=$null
$held=$false
$rc=0
function Confirm-Directory([string]$Path) {
 $it=Get-Item -LiteralPath $Path -Force
 if(!$it.PSIsContainer -or ($it.Attributes -band [IO.FileAttributes]::ReparsePoint)){throw "A regular folder is required at $Path"}
}
function Read-Hash([string]$Path) {
 $it=Get-Item -LiteralPath $Path -Force
 if($it.PSIsContainer -or ($it.Attributes -band [IO.FileAttributes]::ReparsePoint)){throw "A regular file is required at $Path"}
 $sha=[Security.Cryptography.SHA256]::Create()
 $stream=[IO.File]::OpenRead($Path)
 try{[BitConverter]::ToString($sha.ComputeHash($stream)).Replace('-','')}
 finally{$stream.Dispose();$sha.Dispose()}
}
function Confirm-File([string]$Path,[string]$Expected) {
 if((Read-Hash $Path) -ne $Expected){throw "Different version or damaged file at $Path. Keep the existing file."}
}
function Confirm-Idle {
 if(Get-Process -Name SimCity,EALaunchHelper -ErrorAction SilentlyContinue){throw 'Exit SimCity completely and try again.'}
}
function Confirm-Running([string]$RootPath) {
 $games=@(Get-Process -Name SimCity -ErrorAction SilentlyContinue)
 if(!$games.Count){Write-Host 'File check only. Run Check runtime again at the single-player menu.';return}
 if($games.Count -ne 1 -or $games[0].Path -ne (Join-Path $RootPath 'SimCity\SimCity.exe')){throw 'Check that EA has launched the correct game.'}
 $file=Join-Path $RootPath 'SimCity\OpenSCP-map-runtime.status.json'
 [void](Read-Hash $file)
 if((Get-Item -LiteralPath $file).LastWriteTimeUtc -lt $games[0].StartTime.ToUniversalTime()){throw 'The runtime report is from an earlier session.'}
 $r=Get-Content -LiteralPath $file -Raw | ConvertFrom-Json
 if($r.contract -ne 'openscp.native-8k/2026-12-14-r12' -or $r.state -ne 'active' -or !$r.hooksInstalled -or !$r.contourEnabled -or $r.discoveredMaps -ne 7 -or $r.configuredEnvironment -ne '0x0b3f9631'){throw 'OpenSCP R12 is inactive or missing maps. Exit before opening a city.'}
 Write-Host 'PASS | OpenSCP R12 active. All seven city environments detected.' -ForegroundColor Green
}
try {
 $admin=[Security.Principal.WindowsPrincipal]::new([Security.Principal.WindowsIdentity]::GetCurrent())
 if(!$admin.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)){throw 'Right-click the CMD file and choose Run as administrator.'}
 Write-Host "Trinity United RC3 | $Mode | Offline only" -ForegroundColor Cyan
 if($interactive){
  Write-Host 'EA app > SimCity > Properties > Install location > Open folder'
  Write-Host 'In Explorer press Ctrl+L then Ctrl+C. Paste here with Ctrl+V and press Enter.'
  $GameRoot=Read-Host 'Game folder'
 }
 $GameRoot=$GameRoot.Trim().Trim('"')
 if($GameRoot -notmatch '^[a-zA-Z]:[\\/]'){throw 'Paste the full local drive path.'}
 $root=(Get-Item -LiteralPath $GameRoot -Force).FullName
 if([IO.Path]::GetFileName($root) -eq 'SimCity.exe'){$root=Split-Path -LiteralPath $root}
 if((Test-Path -LiteralPath (Join-Path $root 'SimCity.exe')) -or (Split-Path -Leaf $root) -eq 'SimCityData'){$root=Split-Path -LiteralPath $root}
 $data=Join-Path $root 'SimCityData'
 $bin=Join-Path $root 'SimCity'
 foreach($p in @($root,$data,$bin)){Confirm-Directory $p}
 if(!(Test-Path -LiteralPath (Join-Path $bin 'SimCity.exe') -PathType Leaf)){throw 'Select the game folder containing SimCity and SimCityData.'}
 $mutex=[Threading.Mutex]::new($false,'Local\TrinityUnitedRC1Setup')
 try{$held=$mutex.WaitOne(0)}catch [Threading.AbandonedMutexException]{$held=$true}
 if(!$held){throw 'Another setup is running.'}
 Write-Host "Checking $root"
 if($Mode -ne 'Check'){Confirm-Idle}
 if(Test-Path -LiteralPath (Join-Path $bin 'OpenSCP-d3d9-backend.dll')){throw 'A separate backend is active. Keep that installation separate from this kit.'}
 if($Mode -ne 'Remove'){
  foreach($n in $required.Keys){Confirm-File (Join-Path $root $n) $required[$n]}
  foreach($entry in Get-ChildItem -LiteralPath $data -Filter '*.package' -File -Force){
   if($entry.Name -notin $known -and !$files.Contains('SimCityData\'+$entry.Name)){throw "Extra mod or unknown package $($entry.Name). Use a clean installation."}
  }
 }
 $marker=Join-Path $root $receipt
 $installed=Test-Path -LiteralPath $marker
 if($installed){
  [void](Read-Hash $marker)
  if([IO.File]::ReadAllText($marker) -cne $version){throw 'Different installation receipt.'}
 }
 $payload=Join-Path $PSScriptRoot 'Payload'

 $old=@{}
 foreach($n in $files.Keys){
  $path=Join-Path $root $n
  if(Test-Path -LiteralPath $path){
   $h=Read-Hash $path
   if($h -ne $files[$n]){throw "Unknown version of $n. Leaving it alone."}
   $old[$n]=$h
  }
  if($Mode -eq 'Install'){Confirm-File (Join-Path $payload $n) $files[$n]}
 }
 if(!$installed -and $old.Count){throw 'Pre-existing files detected without the RC3 receipt. Use a clean game folder.'}
 if($installed -and $old.Count -ne $files.Count -and $Mode -ne 'Remove'){throw 'Incomplete installation. Use Uninstall then Install.'}
 if(!$installed -and $Mode -notin @('Install','Remove')){throw 'Install RC3 before running this command.'}
 $tag=[guid]::NewGuid().ToString('N')
 if($Mode -eq 'Check'){
  Confirm-File $ep $patched
  Write-Host "PASS | All $($files.Count) files verified. Expansion counters verified." -ForegroundColor Green
  Confirm-Running $root
 }elseif($Mode -eq 'Install'){
  Confirm-Directory (Split-Path -Parent $ep)
  if($installed){Set-Expansion $true; Write-Host 'PASS | Already installed and verified.'}
  else{
   Write-Host 'Installing RC3 including the OpenSCP R12 runtime.'
   $added=@()
   $owned=$false
   try{
    Confirm-Idle
    $stream=[IO.File]::Open($marker,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
    $owned=$true
    try{$bytes=[Text.Encoding]::ASCII.GetBytes($version);$stream.Write($bytes,0,$bytes.Length)}finally{$stream.Dispose()}
    foreach($n in $files.Keys){
     $path=Join-Path $root $n
     $temp="$path.$tag.new"
     try{
      [IO.File]::Copy((Join-Path $payload $n),$temp,$false)
      Confirm-File $temp $files[$n]
      Confirm-Idle
      [IO.File]::Move($temp,$path)
      $added+=$n
      Confirm-File $path $files[$n]
     }finally{if([IO.File]::Exists($temp)){[IO.File]::Delete($temp)}}
    }
    Set-Expansion $true
   }catch{
    $reason=$_
    [array]::Reverse($added)
    foreach($n in $added){
     $p=Join-Path $root $n
     Confirm-File $p $files[$n]
     [IO.File]::Delete($p)
    }
    if($owned){[IO.File]::Delete($marker)}
    throw $reason
   }
   Write-Host "PASS | $($files.Count) files installed. Launch via EA and run Check runtime at the menu." -ForegroundColor Green
  }
 }elseif($Mode -eq 'Remove'){
  $moved=@()
  $reverse=@($files.Keys)
  [array]::Reverse($reverse)
  try{
   foreach($n in $reverse){
    if(!$old.ContainsKey($n)){continue}
    Confirm-Idle
    $path=Join-Path $root $n
    Confirm-File $path $old[$n]
    [IO.File]::Move($path,"$path.$tag.old")
    $moved+=$n
   }
   if($installed){Set-Expansion $false; [IO.File]::Delete($marker)}
  }catch{
   $reason=$_
   [array]::Reverse($moved)
   foreach($n in $moved){
    $path=Join-Path $root $n
    [IO.File]::Move("$path.$tag.old",$path)
   }
   throw $reason
  }
  foreach($n in $moved){
   $path=Join-Path $root $n
   Confirm-File "$path.$tag.old" $old[$n]
   [IO.File]::Delete("$path.$tag.old")
  }
  Write-Host "PASS | Removed $($moved.Count) matching files. Saves and diagnostic logs left alone." -ForegroundColor Green
 }
}catch{
 Write-Host "STOP | $($_.Exception.Message)" -ForegroundColor Red
 $rc=1
}finally{
 if($held){$mutex.ReleaseMutex()}
 if($null -ne $mutex){$mutex.Dispose()}
}
if($interactive){[void](Read-Host 'Press Enter to close')}
exit $rc
