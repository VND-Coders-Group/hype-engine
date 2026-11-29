# Live plan

The autopilot writes this file during each planning shift. It is the current plan, not a
history. The history is in the dashboard issue, the pull requests and the releases.

## Focus

The chapter still has no product code. #12 (the survival crate, the group and the composition)
is the first code issue: it creates `mcrs_minecraft_survival`, `SurvivalPlugins` and an empty
`TavernPlugin`, composes the group in `serve()` and regenerates `docs/crates.md`. It implements
no rule of `docs/spec/hearth-door.md`; the tavern itself is the next issue. #6 (Vetch's counter
spec) is active and #10 (the release archives) is ready; the queue is light, so #10 may run
before the minimum finishes.

## Next issues

- #12 (ready) the survival crate and the chapter plugin group — cites `docs/spec/hearth-door.md`,
  carries `multi-crate` (the root and the new crate).
- #6 (active) the trade-counter specification — `docs/spec/trade-counter.md`.
- #10 (ready) the Linux and Windows release archives — `.github/workflows/release.yml`, `policy`.
- Next shift: the tavern dimension, the room and the spawn, citing `docs/spec/hearth-door.md`
  (HRD-001, HRD-002, HRD-004), after #12 merges.
- Then the ADR for the application data store, the Hark spec and the home-upgrade spec.

## Decisions

- The tavern is the `minecraft:overworld` dimension. The repository pack states it with a custom
  dimension type, an empty noise generator (constant-zero density, no spawn target) and the
  tavern room as the `mcrs:tavern` jigsaw structure at the dimension origin (chunk 0,0,
  `start_height` absolute -1, `terrain_adaptation` none). The saved world spawn `[0,0,0]` is then
  the tavern spawn point, so the join and the respawn (HRD-001, HRD-002) need no engine or save
  change. The wilds and the home stay extra dimensions.
- The room template ships as a builtin asset of the survival crate (`fn asset`, composed into
  `ServerCorePlugin.builtin_assets` in `serve()`), as the vanilla village templates do: the
  repository has no pipeline that authors a binary pack template. The structure, pool, biome,
  tag and dimension JSON stay in the pack. The tavern PR adds an addendum to RFD 9.
- The tavern shape (the door, spawn and arrival positions) needs a file format before the door
  issue; the template and the shape JSON must agree, and one test holds them together.
- The season stays at Nights 01-07 plus the showrunner's closing horizon. No Night 08 work is
  scheduled; the deadline cannot ship it.
- #10 is ready, not blocked: the queue is light and the owner pre-approved the policy label.

## Risks

- #12 is scaffold with no behaviour; the server is unchanged after it. The tavern and its
  evidence are the next issue, not this one.
- The empty-noise generator and the origin-placed structure are not exercised by a test yet. The
  tavern issue starts with a load test of the dimension, the structure and the template.
- The builtin-asset template is a new use of the composition seam; a wrong path or encoding
  fails the pack load loudly and names the file.
- The overworld-as-tavern freezes the dimension list of a saved world. The final acceptance
  starts from scratch; every later dimension must be in the preset before that world is created.
- #12 touches the root and a new crate: it needs the `multi-crate` label.
- #10's workflow cannot be validated locally (`actionlint` is not installed); a
  `workflow_dispatch` run is the evidence.

## Blocked

- None. #10 is ready and may run; the owner's request is not dropped.
