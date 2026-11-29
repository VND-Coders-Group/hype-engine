# Live plan

The autopilot writes this file during each planning shift. It is the current plan, not a
history. The history is in the dashboard issue, the pull requests and the releases.

## Focus

The chapter still has no product code. #5 (the wilds and the first dungeon) is implementing;
#6 (Vetch's counter) is ready behind it. The merged hearth-door spec cannot be cited by an
implementation issue: its Unresolved section says `None.`, and the queue gate
`scripts/experiment/issues.py:spec_ready` accepts only `None`. #9 fixes that marker in every
chapter spec that exists. The first code issue is next once #9 merges: the survival crate and
the tavern spawn, citing RFD 9 and `docs/spec/hearth-door.md`.

## Next issues

- #5 (active) the wilds and the first dungeon — `docs/spec/wilds-region.md`.
- #6 (ready after #5) Vetch's counter — `docs/spec/trade-counter.md`.
- #9 (ready) make the chapter specifications pass the readiness gate.
- Next shift: the first code issue — `mcrs_minecraft_survival`, `SurvivalPlugins` and the
  tavern spawn. Then the ADR for the application data store, the Hark spec and the home
  upgrade spec. Retry #10 when the minimum path has its first code issue.
- #10 (blocked) the Linux and Windows release archives — see Blocked.

## Decisions

- #9 is a marker fix, not a new specification. It changes one line in the Unresolved section
  per spec and no rule. The gate itself is under `scripts/experiment/`, a protected path.
- #10 is the owner's live request. It is recorded and deferred, not dropped: it changes
  `.github/`, a protected path, and it is not on the minimum path. The issue carries the
  owner's pre-approved `policy` label; retry it after the first code issue.
- The first code issue ships only the crate, the plugin group and the tavern spawn. The
  home, the doors, the wilds and the trade stay out, so the pull request stays under the
  budget; the home model is decided by the next code issue with RFD 9.
- The season stays at nights 01-07. The run lasts seven nights; a night 08 would describe
  work the deadline cannot ship, which the goal forbids as a stub.
- #5 and #6 now name the exact `None` marker in their acceptance.

## Risks

- #9 is one line, but until it lands no implementation issue can cite the merged spec and no
  code starts.
- #5 or #6 may finish with `None.` before #9 runs; #9 covers the spec files that exist when
  it runs, and the next shift adds any marker it missed.
- The first code issue is the largest yet: a new crate, the root composition, data-pack
  dimensions and the tavern shape. If it grows past 1000 lines, split the home and the doors
  out before the pull request.
- The tavern spawn depends on the dimension bake and the spawn override; a flow test with the
  production systems is the evidence, not a manual client run.
- The release workflow cannot be validated locally because `actionlint` is not installed;
  #10 waits for a `workflow_dispatch` run after it is retried.

## Blocked

- #10: deferred, not dropped. It changes `.github/`, a protected path, and is not on the
  minimum path. The owner's request pre-approves the `policy` label; retry it after the first
  code issue merges, when the queue is light.
