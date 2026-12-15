# Copyright 2026 Murat A. Genc. Apache-2.0.
$ErrorActionPreference = 'Stop'
$toolsDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$isArm64 = $env:PROCESSOR_ARCHITECTURE -eq 'ARM64'
$archName = if ($isArm64) { 'windows-arm64' } else { 'windows-x64' }
$checksum = if ($isArm64) { '@WINDOWS_ARM64_SHA256@' } else { '@WINDOWS_X64_SHA256@' }
$folder = "excession-$archName"
$packageArgs = @{
  packageName   = 'excession'
  unzipLocation = $toolsDir
  url64bit      = "https://github.com/muratagenc/excession/releases/download/v@VERSION@/excession-$archName.zip"
  checksum64    = $checksum
  checksumType64 = 'sha256'
}
Install-ChocolateyZipPackage @packageArgs
Install-BinFile -Name 'excession' -Path (Join-Path $toolsDir "$folder/excession.exe")
