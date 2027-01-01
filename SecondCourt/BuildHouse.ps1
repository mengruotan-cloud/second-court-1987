[CmdletBinding()]
param(
    [string]$EngineRoot=$env:UE_ROOT,
    [switch]$RebuildAssets,
    [switch]$Play,
    [switch]$CheckOnly
)
$ErrorActionPreference='Stop'
$Root=$PSScriptRoot
$Project=Join-Path $Root 'SecondCourt.uproject'
$Art=Join-Path $Root 'SourceArt'
$Import=Join-Path $Root 'Editor\ImportHouse.py'
$Report=Join-Path $Root 'Saved\HouseImport.json'
if (-not (Test-Path -LiteralPath (Join-Path $Art 'Court.bin') -PathType Leaf)) {
    & (Join-Path $Root 'RestoreCourt.ps1')
}
$Inputs=@('Court.json','Court.bin','Flash.ies','HouseCore.h','NightText.h','NightShift.h','Build307.py')
foreach($InputName in $Inputs){
    if(-not (Test-Path -LiteralPath (Join-Path $Art $InputName) -PathType Leaf)){
        throw "Missing source art: $InputName"
    }
}
$Meta=Get-Content -LiteralPath (Join-Path $Art 'Court.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$FileSize=(Get-Item -LiteralPath (Join-Path $Art 'Court.bin')).Length
$TriangleCount=0
foreach($Assembly in $Meta.objects){
    if((([long]$Assembly.n*52)+$Assembly.v) -gt $FileSize){throw "Invalid vertex stream: $($Assembly.name)"}
    foreach($Group in $Assembly.groups){
        if((([long]$Group.count*4)+$Group.offset) -gt $FileSize -or $Group.count%3 -ne 0){throw "Invalid index stream: $($Assembly.name)"}
        $TriangleCount+=$Group.count/3
    }
}
if($Meta.unit -ne 'm' -or $Meta.version -ne 3 -or $TriangleCount -ne $Meta.triangles){throw 'Invalid Court data'}
foreach($Mat in $Meta.materials.PSObject.Properties){
    $Tile=$Mat.Value.tile
    if(-not $Tile){continue}
    $Base=Join-Path $Art "Maps\$Tile"
    if(Test-Path -LiteralPath "$Base.jpg" -PathType Leaf){continue}
    foreach($Part in @('_C','_N','_R')){
        if(-not (Test-Path -LiteralPath "$Base$Part.jpg" -PathType Leaf)){throw "Missing map: $Base$Part.jpg"}
    }
}
$Required=@('Air','Answer','Ballast','Chair','Cloth','Close','Drop','Foot1','Foot2','Foot3','Foot4','Foot5','Foot6','Hinge','Knock','Latch','MotherA','MotherB','MotherC','Needle','Pipe0','Pipe1','Pipe2','Squeal','Steam','Tick','Wall','Wheel','Lent','Seats','Wire','Repeat','Return','Blind','Final','Yard','Relay')
foreach($Clip in $Required){
    if(-not (Test-Path -LiteralPath (Join-Path $Art "Wav\$Clip.wav") -PathType Leaf)){throw "Missing clip: $Clip"}
}
foreach($Header in @('HouseCore.h','NightShift.h','NightText.h')){
    $Core=Join-Path $Root "Source\SecondCourt\Public\$Header"
    $Logic=Join-Path $Art $Header
    if((Get-FileHash -LiteralPath $Core).Hash -ne (Get-FileHash -LiteralPath $Logic).Hash){
        throw "$Header differs between SourceArt and the UE module. Synchronise the intended revision first."
    }
}
Write-Output ("Source pass: {0} assemblies, {1} triangles, {2} clips" -f $Meta.objects.Count,$TriangleCount,$Required.Count)
if($CheckOnly){return}
if(-not $EngineRoot){
    $Installed=Get-ItemProperty -Path 'HKLM:\SOFTWARE\EpicGames\Unreal Engine\5.4' -ErrorAction SilentlyContinue
    $EngineRoot=$Installed.InstalledDirectory
}
if(-not $EngineRoot){$EngineRoot=Join-Path $env:ProgramFiles 'Epic Games\UE_5.4'}
$Builder=Join-Path $EngineRoot 'Engine\Build\BatchFiles\Build.bat'
$Editor=Join-Path $EngineRoot 'Engine\Binaries\Win64\UnrealEditor.exe'
if(-not (Test-Path -LiteralPath $Builder) -or -not (Test-Path -LiteralPath $Editor)){
    throw "Pass -EngineRoot with a local UE 5.4 installation. Checked $EngineRoot"
}
$Version=Get-Content -LiteralPath (Join-Path $EngineRoot 'Engine\Build\Build.version') -Raw | ConvertFrom-Json
if ($Version.MajorVersion -ne 5 -or $Version.MinorVersion -lt 4){throw 'UE 5.4 or above is required'}
& $Builder 'SecondCourtEditor' 'Win64' 'Development' "-Project=$Project" '-WaitMutex' '-NoHotReloadFromIDE' '-Progress'
if($LASTEXITCODE -ne 0){throw "UnrealBuildTool failed with $LASTEXITCODE"}
$Old=$env:COURT_REBUILD
$env:COURT_REBUILD=if($RebuildAssets){'1'}else{'0'}
$Start=(Get-Date).ToUniversalTime().AddSeconds(-2)
try{
    $Process=Start-Process -FilePath $Editor -ArgumentList @(('"' + $Project + '"'),('-ExecutePythonScript="' + $Import + '"'),'-unattended','-nosplash','-NoSound','-NoSourceControl','-NoLiveCoding') -WindowStyle Hidden -Wait -PassThru
    if($Process.ExitCode -ne 0){throw "Editor exited with $($Process.ExitCode). Check Saved\Logs and Saved\HouseImport.json"}
}finally{
    $env:COURT_REBUILD=$Old
}
if(-not (Test-Path -LiteralPath $Report)){throw 'No importer result was produced'}
if((Get-Item -LiteralPath $Report).LastWriteTimeUtc -lt $Start){throw 'Importer report is stale'}
$Result=Get-Content -LiteralPath $Report -Raw -Encoding UTF8 | ConvertFrom-Json
if(-not $Result.ok -or $Result.built -ne $Meta.objects.Count){throw "Incomplete editor import. See $Report"}
foreach($Problem in $Result.warnings){Write-Warning $Problem}
Write-Output "$($Result.built) meshes imported. $Report"
if($Play){
    Start-Process -FilePath $Editor -ArgumentList @(('"' + $Project + '"'),'-game','-windowed','-ResX=1600','-ResY=900','-nosplash')
}
