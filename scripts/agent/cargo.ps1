. "$PSScriptRoot\msvc.ps1"
cargo --config "build.rustc-workspace-wrapper=''" @args
exit $LASTEXITCODE
