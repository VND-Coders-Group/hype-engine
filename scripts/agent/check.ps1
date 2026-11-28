param([Parameter(ValueFromRemainingArguments = $true)][string[]]$Arguments)

. "$PSScriptRoot\msvc.ps1"

$sdk = $env:LIB -split ";" | Where-Object { $_ -and (Test-Path (Join-Path $_ "kernel32.lib")) }
if (-not $sdk) {
  Write-Output "kernel32.lib is not on LIB. Install the Windows SDK x64 libraries, then run scripts/agent/doctor.ps1."
  exit 1
}

cargo --config "build.rustc-workspace-wrapper=''" build --locked --quiet -p xtask --target-dir target/xtask
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& target/xtask/debug/xtask.exe @Arguments
exit $LASTEXITCODE
