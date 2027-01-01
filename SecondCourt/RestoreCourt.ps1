# SPDX-License-Identifier: MIT
# Restore the native UE stream from a clean source checkout. Keep existing edits.
[CmdletBinding()]param()
$ErrorActionPreference='Stop'
$Art = Join-Path $PSScriptRoot 'SourceArt'
$Target = Join-Path $Art 'Court.bin'
$Expected = '0D3910FCFE99817B1AFE48E01E041EC24382A2FDB7FC569C88A6658784F1EE86'
$Zip = "$Target.zip"
if (Test-Path -LiteralPath $Target -PathType Leaf) {
    if ((Get-FileHash -LiteralPath $Target -Algorithm SHA256).Hash -ne $Expected) {
        throw "Local Court.bin differs from this release. Keep it if you rebuilt the scene. No file has been overwritten."
    }
    Write-Output 'Court.bin already verified'
    return
}
if (-not (Test-Path -LiteralPath $Zip -PathType Leaf)) {
    throw 'Missing SourceArt/Court.bin.zip. Use a complete source checkout or rebuild with Blender.'
}
Add-Type -AssemblyName System.IO.Compression.FileSystem
$Temp = "$Target.$([guid]::NewGuid().ToString('N')).partial"
$Archive = [IO.Compression.ZipFile]::OpenRead($Zip)
try {
    $Entry = $Archive.GetEntry('Court.bin')
    if ($Archive.Entries.Count -ne 1 -or $null -eq $Entry -or $Entry.Length -ne 245567836) {
        throw 'Unexpected native geometry archive'
    }
    [IO.Compression.ZipFileExtensions]::ExtractToFile($Entry,$Temp,$false)
    if((Get-FileHash -LiteralPath $Temp -Algorithm SHA256).Hash -ne $Expected) {
        throw 'Native geometry SHA-256 mismatch'
    }
    [IO.File]::Move($Temp,$Target)
    Write-Output 'Restored Court.bin and verified SHA-256'
} finally {
    $Archive.Dispose()
    if(Test-Path -LiteralPath $Temp -PathType Leaf){Remove-Item -LiteralPath $Temp}
}
