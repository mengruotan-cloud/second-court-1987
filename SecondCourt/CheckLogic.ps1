[CmdletBinding()]
param(
    [string]$Compiler='clang++',
    [string]$Python='python'
)
$ErrorActionPreference='Stop'
$Art=Join-Path $PSScriptRoot 'SourceArt'
$Output=Join-Path $PSScriptRoot 'Saved\Logic'
New-Item -ItemType Directory -Force -Path $Output | Out-Null
& (Join-Path $PSScriptRoot 'BuildHouse.ps1') -CheckOnly
& $Python (Join-Path $Art 'VerifyNative.py') $Art
if ($LASTEXITCODE -ne 0) {throw 'Invalid triangles or normals'}
foreach($Test in @('test','testNight','testRelay','testFish','testShades','testCassette')){
    $Program=Join-Path $Output ($Test+'.exe')
    $InputFile=Join-Path $Art ('Player\'+$Test+'.cpp')
    & $Compiler $InputFile '-O2' '-o' $Program '-std=c++17' '-Wall' '-Wextra' '-Werror'
    if ($LASTEXITCODE -ne 0) {throw "Compile failed in $Test"}
    & $Program
    if ($LASTEXITCODE -ne 0) {throw "Tests failed in $Test"}
}
Write-Output 'PASS shared game logic and exported mesh streams'
