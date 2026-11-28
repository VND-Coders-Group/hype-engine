$failures = @()

function Ok([string]$Message) {
  Write-Output "ok      $Message"
}

function Bad([string]$Message) {
  Write-Output "missing $Message"
  $script:failures += $Message
}

if (Get-Command cargo -ErrorAction SilentlyContinue) { Ok "cargo $((cargo --version) -join " ")" } else { Bad "cargo on PATH" }
if (Get-Command rustc -ErrorAction SilentlyContinue) { Ok "rustc $((rustc --version) -join " ")" } else { Bad "rustc on PATH" }

. "$PSScriptRoot\msvc.ps1"

if (Get-Command link.exe -ErrorAction SilentlyContinue) { Ok "MSVC link.exe on PATH" } else { Bad "MSVC link.exe (Desktop development with C++)" }

$sdk = $env:LIB -split ";" | Where-Object { $_ -and (Test-Path (Join-Path $_ "kernel32.lib")) }
if ($sdk) { Ok "kernel32.lib on LIB" } else { Bad "Windows SDK x64 libraries (kernel32.lib)" }

if (Get-Command cargo-nextest -ErrorAction SilentlyContinue) { Ok "cargo-nextest" } else { Bad "cargo-nextest (cargo install cargo-nextest --locked)" }
if (Get-Command gh -ErrorAction SilentlyContinue) { Ok "GitHub CLI" } else { Bad "GitHub CLI" }
if (Get-Command python -ErrorAction SilentlyContinue) { Ok "Python 3" } else { Bad "Python 3" }

if ($failures.Count -eq 0) {
  Write-Output "doctor: ready"
  exit 0
}

Write-Output "doctor: blocked"
$failures | ForEach-Object { Write-Output "  - $_" }
exit 1
