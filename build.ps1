# -*- coding: utf-8 -*-
<#
.SYNOPSIS
    Build KRYSYS.HideHUDVision mod into .mtmod
.DESCRIPTION
    Compiles mod_HideHUDVision.py with Python 2.7 and packages into .mtmod (ZIP_STORED)
.NOTES
    Requires C:\Python27\python.exe
#>

$ErrorActionPreference = 'Stop'

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$pyFile = Join-Path $scriptDir 'mod_HideHUDVision.py'
$version = '1.0.0'
$outputName = "KRYSYS.HideHUDVision_$version.mtmod"

if (-not (Test-Path $pyFile)) {
    Write-Error "Source not found: $pyFile"
    exit 1
}

$tempDir = Join-Path $env:TEMP "hhv_build"
$tempMods = Join-Path $tempDir 'res\scripts\client\gui\mods'

# Clean
if (Test-Path $tempDir) { Remove-Item $tempDir -Recurse -Force }
New-Item -ItemType Directory -Path $tempMods -Force | Out-Null

# Copy source
Copy-Item -LiteralPath $pyFile -Destination $tempMods -Force

# Compile
$python = 'C:\Python27\python.exe'
& $python -c "import py_compile; py_compile.compile(r'$tempMods\mod_HideHUDVision.py', doraise=True)"
if (-not $?) { Write-Error 'Compilation failed'; exit 1 }

# Package .mtmod (ZIP_STORED, forward-slash paths, directory entries)
$outputPath = Join-Path $scriptDir $outputName
if (Test-Path $outputPath) { Remove-Item $outputPath -Force }

& $python -c @"
import zipfile, os
base = r'$tempDir'
outPath = r'$outputPath'
z = zipfile.ZipFile(outPath, 'w', zipfile.ZIP_STORED)
for root, dirs, files in os.walk(base):
    for f in files:
        full = os.path.join(root, f)
        arc = os.path.relpath(full, base).replace(os.sep, '/')
        z.write(full, arc)
    for d in dirs:
        full = os.path.join(root, d)
        arc = os.path.relpath(full, base).replace(os.sep, '/') + '/'
        z.writestr(zipfile.ZipInfo(arc), '')
z.close()
"@

# Cleanup
Remove-Item $tempDir -Recurse -Force

Write-Host "Built: $outputPath" -ForegroundColor Green
