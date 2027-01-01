[CmdletBinding()]
param(
    [string]$Blender='blender',
    [string]$Zig='zig',
    [string]$Python='python',
    [string]$Node='node',
    [switch]$CompileLogic,
    [switch]$UsePublishedGeometry,
    [switch]$DebugPlayer
)
$ErrorActionPreference='Stop'
$Art=Join-Path $PSScriptRoot 'SourceArt'
$Source=Join-Path $Art 'Player'
$Build=Join-Path $PSScriptRoot 'Saved\Portable'
$Data=Join-Path $Build 'level'
$Media=Join-Path $Build 'pack'
$Player=Join-Path $Build 'House307.html'
New-Item -ItemType Directory -Force -Path $Build | Out-Null
if($CompileLogic){
    $Obj=Join-Path $Build 'bridge.o'
    & $Zig c++ -target wasm32-freestanding -Oz -std=c++17 -nostdlib -fno-exceptions -fno-rtti -fno-builtin -c (Join-Path $Source 'bridge.cpp') -o $Obj
    if($LASTEXITCODE -ne 0){throw 'WASM compilation failed'}
    & $Zig wasm-ld --no-entry --export-all --strip-all $Obj -o (Join-Path $Source 'house.wasm')
    if($LASTEXITCODE -ne 0){throw 'WASM linking failed'}
}
if($UsePublishedGeometry){
    $Published=Join-Path $Source 'Published.geometry.json'
    if(-not (Test-Path -LiteralPath $Published -PathType Leaf)){throw 'Published geometry is unavailable. Run without -UsePublishedGeometry to rebuild in Blender.'}
    New-Item -ItemType Directory -Path $Media -Force | Out-Null
    Copy-Item -LiteralPath $Published -Destination (Join-Path $Media 'geometry.txt') -Force
    & $Python (Join-Path $Source 'pack.py') $Art $Media 'ts'
}else{
    & $Blender --factory-startup --background -t 5 --python-exit-code 1 --python (Join-Path $Art 'Build307.py') -- --quick --play --out $Data
    if($LASTEXITCODE -ne 0){throw 'Blender export failed'}
    & $Python (Join-Path $Source 'pack.py') $Data $Media 'gts'
}
if($LASTEXITCODE -ne 0){throw 'Portable packing failed'}
$Opts=@((Join-Path $Source 'bundle.mjs'),$Media,$Player)
if($DebugPlayer){$Opts+='--debug'}
& $Node @Opts
if($LASTEXITCODE -ne 0){throw 'JavaScript bundle failed. Run npm ci from the SecondCourt root.'}
Write-Output $Player
