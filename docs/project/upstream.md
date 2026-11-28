# Upstream

`origin` is this fork. `upstream` is the public mcrs repository.

## Remotes

```sh
git remote -v
git remote add upstream https://github.com/andreypfau/mcrs
```

## Sync

```sh
git fetch upstream --prune
git switch main
git merge --no-edit upstream/main
```

Then run the checks:

```sh
scripts/agent/check.ps1 lint
scripts/agent/cargo.ps1 nextest run --workspace
```

Push `main` only after the checks pass. Never force-push `main`.

## Conflicts

- `docs/project/`, `.opencode/` and `scripts/agent/` are ours. Keep our version unless the
  upstream change is a fix we need.
- `AGENTS.md`, `docs/spec/` and the crates are upstream. Take the upstream change, then
  reapply a custom rule in `docs/project/agent-guide.md` if it still applies.
- `README.md` has one custom line at the top. Keep it.
- A conflict in `Cargo.toml`, `Cargo.lock` or a generated file is resolved by
  regenerating, not by hand-editing a generated value.

## Cadence

Sync before a new task and after a release. A long-lived branch syncs with a rebase, not
with a merge from `main` into the branch.

## Version

The version is `assets/minecraft/version.json`. A snapshot change is a data update with
`cargo run -p mcrs_minecraft_update`; it is not a hand edit. Read
`tools/mcrs_minecraft_update/README.md`.
