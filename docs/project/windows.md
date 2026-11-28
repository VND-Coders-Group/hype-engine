# Windows

## Prerequisites

- Rust nightly, selected by `rust-toolchain.toml`.
- Visual Studio Build Tools with **Desktop development with C++**.
- The **Windows 11 SDK (10.0.26100 or later)** component, including the x64 libraries.
- `cargo-nextest` (`cargo install cargo-nextest --locked`).
- Python 3 for `scripts/agent/pr-land`, and the GitHub CLI for the workflow.

Check the machine before the first build:

```powershell
scripts/agent/doctor.ps1
```

When the output says `missing Windows SDK x64 libraries`, the Build Tools installation
has the SDK headers but not the libraries. Modify the installation and add the Windows
SDK x64 libraries. A native build then fails with `LNK1181: cannot open input file
kernel32.lib`, not because of the repository.


## The wrapper


`.cargo/config.toml` sets `rustc-workspace-wrapper = "scripts/rustc-wrapper"`. That file
is a POSIX shell script. Native Windows cargo cannot execute it:

```
error: could not execute process `scripts/rustc-wrapper ...`
%1 is not a valid Win32 application
```

The wrapper runs the optional lint driver in `lints/target/release/mcrs-lint-driver`.
When the driver is absent it runs rustc. Clearing the variable on Windows keeps the build
and loses only the custom lint driver.

## The helpers

```powershell
scripts/agent/cargo.ps1 --version
scripts/agent/cargo.ps1 nextest run -p mcrs
scripts/agent/cargo.ps1 nextest run --workspace
scripts/agent/check.ps1 lint
scripts/agent/check.ps1 clippy
```

`cargo.ps1` sets `RUSTC_WORKSPACE_WRAPPER` to empty and runs cargo. `check.ps1` builds
`xtask` once and runs it.

To use plain `cargo` in the current PowerShell session:

```powershell
$env:RUSTC_WORKSPACE_WRAPPER = ""
```

## WSL2

Ubuntu 24.04 with the repository under `/mnt/d/...` is the closest to CI. Use it when a
check behaves differently on Windows. The CI runs on Ubuntu.

## Tools

- Python 3 runs `scripts/agent/pr-land`.
- `rg` is not installed by default. Use `git grep`, `Select-String` or the agent grep tool.
- `bash` from Windows is available, but a POSIX script that calls `target/xtask/debug/xtask`
  may not find the `.exe`. Use the PowerShell helpers.
- Keep LF line endings. `.gitattributes` handles the checkout; do not commit a file with
  mixed endings.

## Paths

Quote a path with spaces. The repository is at `D:\projects\hype-engine` in this checkout.
