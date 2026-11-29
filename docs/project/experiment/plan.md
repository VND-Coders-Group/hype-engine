# Live plan

The autopilot writes this file during each planning shift. It is the current plan, not a
history. The history is in the dashboard issue, the pull requests and the releases.

## Focus

The pipeline is documents, not code. No specification has landed yet: #4 (the hearth door
loop) is in repair, #5 (the wilds and the first dungeon) is gated on it, and the RFD #3 is
active again on the fix list of its second review. The season is complete — nights 01-07
map one to one onto the seven days of the run, so no further chapter was asked of the
showrunner. The new issue of this shift closes the last unclaimed spec on the minimum path
below the Affliction: #6, Vetch's counter (#5 explicitly excludes the NPC trade).

## Next issues

- #3 (active) the RFD — the retry runs on the 8 findings from the second review.
- #4 (ready, repairing) the hearth door loop — docs/spec/hearth-door.md.
- #5 (ready, gated on #4) the wilds and the first dungeon — docs/spec/wilds-region.md.
- #6 (ready, gated on #5) Vetch's counter — docs/spec/trade-counter.md.
- Next shift, when a slot frees: the ADR for the application data store, then the
  Affliction spec for the Hark, then the first code issue of the chapter, which cites RFD 9
  and docs/spec/hearth-door.md.

## Decisions

- No live request stands in experiment/goal.md: the Live requests section holds only the
  template, and no owner issue with the experiment label waits for adoption.
- The third spec issue is the trade counter, not the persistence ADR: the ADR gates only
  the first persistence write, and #4 already defers the store, while the trade is a
  definition-of-done row with no issue. The ADR stays next in line.
- #6 depends on #5 for the terms of Relay Nine, the copper items and the chest; it does
  not restate the dungeon.
- The trade data is the gap the spec must name: `VillagerTrade` in
  crates/mcrs_minecraft_game_registries is keys-only, `ClientboundMerchantOffers` exists in
  the protocol, and no server-side merchant screen exists. #6 states the observable
  behaviour and leaves the crate to the implementation issue.
- Ready queue: #4, #5, #6 — three, the limit. Nothing was closed and nothing blocked.

## Risks

- The supervisor's jobs fail with `provider.go-limit` (OpenCode Go monthly limit, 429,
  reset in 8 days — after the deadline). Every job since 14:50 UTC has produced zero
  output, and #4 plus #3 both show as active in different state files while neither has a
  pushed branch. No planning decision can fix a provider limit; the run needs a model
  the limit does not cover, or the owner turns on Extra Usage. Recorded on the dashboard.
- The base branch is lint-red by one line of the owner's harness: a trailing comment at
  `scripts/experiment/autopilot.py:1245`. The path is protected, so no issue of this run
  can fix it; `docs/`-only pull requests skip the lint and keep merging.
- Nothing consumes `UseItemOnRequest` today except `BlockPlacePlugin`; the door plugin
  must coexist with it.
- A trade spec that names a merchant screen the engine lacks sends the implementer back;
  the notes on #6 name the one seam to check first.
- The Hark hunts by sound: a noise model for the wilds is a research step before the
  Affliction specification is final.

## Blocked

None.
