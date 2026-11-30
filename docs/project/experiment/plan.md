# Live plan

The autopilot writes this file during each planning shift. It is the current plan, not a
history. The history is in the dashboard issue, the pull requests and the releases.

## Focus

The minimum is one dependency chain and #15 gates it. #15 (the tavern dimension, room, spawn and
respawn) is active and repairing; #34 and #35 are merged. Every place of the loop waits behind
#15 in order: #22 (the wilds and the gate), #28 (the home and the door pair), #27 (Relay Nine and
the chest), #29 (Vetch's counter), #30 (the Hark), #36 (the Tally Slate), #41 (the demo commands)
and #44 (the acceptance evidence). The supervisor claimed #42 (the smoke script) and #43 (the
Sealed Satchel specification) within a minute of their creation; both are independent of #15 and
run in their own areas. Three workers are active (#15, #42, #43), so the runnable ready queue is
empty and the limit is the worker count, not the issue count.

## Next issues

- #15 (active) the tavern pack, the builtin shape, the load test and the spawn flow.
- #22 (after #15) the Rustfall, the platform gate, the death and the restart.
- #28 (after #15) the Kept Door, a plot per player and the home door; then #30 (after #22) the
  Hark; #27 (after #22) Relay Nine; #29 (after #22 and #27) Vetch.
- #36 (after #28 and #29) the Tally Slate and the first two upgrades.
- #41 (after #15, #22 and #28) `/tavern`, `/home` and `/wilds`, per `chapter-commands.md`.
- #42 (in flight) the scratch-start smoke script; #43 (in flight) the specification of the
  Sealed Satchel opened at the home; its implementation follows after #29.
- #44 (last) the acceptance evidence, one row per definition-of-done item, from one scratch
  world that restarts.

## Decisions

- Live requests: the only real request, "Windows and Linux server binaries in every release", is
  covered by #10 and merged in #14. No new issue this shift.
- Season: the showrunner added Night 12, "What the Walls Say": three threshold signs, as text
  carried by the tavern shape and Relay Nine. Horizon only; it adds no field, shape, item or
  packet, and it is not scheduled this run.
- #41 implements an existing specification (#39 merged); no code before a spec.
- #42 exists because the definition of done names a smoke test and the repository has no smoke
  script; the audit prompt also looks for one.
- #43 exists because `trade-counter.md` TRD-008 defers the satchel open to a later specification;
  without it #29 ships an item the season promises will open and that opens nothing.
- #44 replaces the placeholder lobby and match rows of `acceptance.md` with the chapter's rows
  and writes only observed results.

## Risks

- The chain is serial with one worker: #15 -> (#22, #28) -> #27 -> #29 -> #36, and #41 waits for
  three places. A step longer than two hours or a split on review moves the minimum closer to the
  deadline of 2026-12-06T13:20:09Z.
- #36 and #29 are large and may split before the pull request; #15's template and pack are the
  same risk.
- The dimension list of a saved world freezes at #22's preset; the final acceptance and #44 start
  from scratch after the home dimension is in it.
- The room change of #36 is data; a level row that rewrites the chest empties the home. Its load
  test rejects the overlap.

## Blocked

- None.
