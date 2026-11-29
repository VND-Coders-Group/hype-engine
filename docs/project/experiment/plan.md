# Live plan

The autopilot writes this file during each planning shift. It is the current plan, not a
history. The history is in the dashboard issue, the pull requests and the releases.

## Focus

The chapter still has no product code. #12 (the survival crate, the group and the composition)
was unblocked and is active again: its diff changes manifests and adds a crate, so it carries
the pre-approved `policy` label. #15 is the first tavern behaviour and waits on #12. #16 (home
upgrade, HUP) is active; #17 (the Hark, AFH) and #18 (ADR 0003, the application data store) are
ready. #16 and #17 must stay free of store or data-pack details until they close.

## Next issues

- #12 (active) the survival crate and the chapter plugin group — `docs/spec/hearth-door.md`,
  `multi-crate`, `policy`.
- #15 (ready after #12) the tavern dimension, room and spawn — `docs/spec/hearth-door.md`
  HRD-001, HRD-002 and HRD-004, `multi-crate`, `policy` (the crate manifest gains dependencies).
- #16 (active) the home-upgrade specification — `docs/spec/home-upgrade.md`.
- #17 (ready) the Hark specification — `docs/spec/affliction-hark.md`.
- #18 (ready) ADR 0003, the application data store — before any chapter write.
- After #15: the home and its doors (HRD-005 through HRD-012), then the wilds implementation,
  the trade counter, the Hark implementation and the persistence evidence. Create those only
  when their specification is in the tree and the queue is light.

## Decisions

- The live request "Windows and Linux server binaries in every release" is covered by #10,
  merged in #14; it needs no new issue.
- #12 is retried with the `policy` label, not narrowed or split: the blocker was the manifest
  and new-crate policy check, and the owner pre-approved the label for this task.
- The tavern is the `minecraft:overworld` dimension. #15 overrides it in the repository pack
  with the `mcrs:tavern` dimension type, an empty noise generator, the `mcrs:tavern` jigsaw
  structure at the origin and the saved world spawn `[0,0,0]`. The room template and the shape
  JSON are builtin assets of the survival crate, composed into `builtin_assets` in `serve()`;
  the pack keeps the structure, pool, biome, dimension and tag JSON. #15 adds an addendum to
  RFD 9.
- #16 makes the Tally Slate and at least the season's two levels (Shelves, Little Stove) rules
  with no open question; it does not choose the store and does not hardcode a price.
- #17 makes the Hark a sound hunter on an existing entity type, with crouch-quiet and distant
  noise as the learnable weakness, and a typed bestiary and spawn shape.
- #18 chooses the existing per-player file through `PersistedAppExt` for the home level and
  copper balance; chest and wardrobe contents stay in the home dimension's block entities.
- Night 08, "At Your Own Hearth", is added to the season as the horizon only. It is not
  scheduled before the deadline; Nights 01-07 remain the chapter.

## Risks

- #12 is the first code change and touches the root manifest, `Cargo.lock` and a new crate; a
  failed build leaves the server unchanged, and revert is one composition line plus the crate.
- #15 may grow past 1000 added lines and touches the survival crate, the server test crate,
  the root application and assets; it carries `multi-crate` and `policy` (the survival manifest
  gains dependencies). Split it before the pull request if the code and the authored pack
  exceed the limit; generated data is excluded.
- The overworld-as-tavern freezes the dimension list of a saved world. The final acceptance
  starts from scratch; every later dimension must be in the preset before that world is made.
- A spec that names the store or a price duplicates another owner; #16 and #17 return to the
  spec author if an implementer finds a gap.
- #18 must be accepted before the first chapter write, or the home level and copper have no
  agreed home.

## Blocked

- None. #12 was the only blocked issue and is retried as active.
