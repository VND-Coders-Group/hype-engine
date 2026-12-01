# Live plan

The autopilot writes this file during each planning shift. It is the current plan, not a
history. The history is in the dashboard issue, the pull requests and the releases.

## Focus

Three workers, all on the gate chain. #22 (the wilds, the platform gate and the way back) was
repaired to `18fc284d` after a two-finding review and is in its second review; it is at the end
of its 6-hour step. #52 (the tavern hearth-door guard) is clean at `2f7336ec0`, 219 added
lines, with a pass review at that head, but the review job at 04:53Z crashed (exit 1, no new
verdict), so the supervisor will review it again. #59 (Mother Tallow) made no commit because
its Decision named `minecraft:villager` and the entity type table has no villager row; this
shift amended it with the row, the manifest policy and the large-change label, so the next
attempt can proceed. #60 (the three threshold signs spec) is the one runnable ready issue and
fills the first free slot.

## Next issues

- #22 ships after its second review; then #27 (Relay Nine), #28 (the home) and #30 (the Hark)
  fill the three slots.
- After #27: #29 (Vetch). After #28 and #29: #36 (the Tally Slate). After #27, #28 and #29:
  #55 (the satchel). After #22 and #28: #41 (the demo commands). After the loop: #44 (the
  evidence), then #48 (the retrospective).
- #60's implementation issue follows after the spec merges and #22/#27 place the gate and
  Relay Nine.
- No new issue this shift: the one live request is covered and observed, and every row of the
  definition of done already has an owner.

## Decisions

- Live request: "Windows and Linux server binaries in every release" is covered by #10/#14;
  `exp-w1-night-01` carries `mcrs-server-linux-x86_64.tar.gz` (41,026,625 B) and
  `mcrs-server-windows-x86_64.zip` (38,280,505 B). No new issue.
- Season: `season.md` is complete and closes at Night 12 with "The Last Question", which says
  there is no Night 13. No new chapter and no showrunner call: a Night 13 would name a place
  this run does not ship while Nights 03-07 are still unmerged.
- #59: Scope now names `crates/mcrs_minecraft_entity/src/entity_type_data.rs` (the villager
  const, the `of` arm and the `ALL` entry), the Decision states the row, and the Check adds
  `cargo nextest run -p mcrs_minecraft_entity`. `policy` (manifest) and `large-change` added,
  both pre-approved. This is the repair report's option 1.
- Queue: runnable ready 1 (#60), active 3 (#22, #52, #59), blocked 0. Ten open issues carry
  `exp-ready`; nine wait on an open dependency, so the runnable count is what the cap counts.

## Risks

- #22 is at ~6 hours of its step; a timeout keeps #27, #28 and #30 blocked and slips the whole
  chain.
- #52's review crashed once; a second crash blocks a clean, reviewed diff.
- #59 has used two attempts and two repairs; if the entity row is not accepted the issue
  blocks and the tavern has no keeper.
- #29 must not add a second immunity: #59 adds `Invulnerable` and says the mannequin reuses
  it, but #29 does not depend on #59.
- #22 and #28 both change the world preset; the acceptance run must start from an empty
  directory after both merge or the home dimension is missing from that save.
- #29 and #36 are large issues on one chain (#27 -> #29 -> #36 -> #55); two review rounds on
  each is the main way the week runs out.

## Blocked

- None. No issue carries `exp-blocked`.
