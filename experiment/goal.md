# Experiment goal

status: ready
run: week-1
base_branch: experiment/week-1
duration: 7d
max_workers: 2
max_ready: 4
max_cost_usd: 200
step_timeout: 6h
plan_interval: 4h
release_interval: 24h
audit_interval: 24h
owner: kollakek1

## Owner mandate

The owner delegates every decision of this run to the AI. The AI creates new crates,
dependencies, specifications, RFDs, ADRs, protocol changes and save formats when the chapter
needs them. It records each decision in the repository, cites it in the issue and continues.
It does not ask the owner for approval and does not block on the owner.

The owner's only interventions are feature additions or removals, which the AI treats as
live requests. Everything else, the design, the order, the crate layout, the data and the
release, is the AI's decision.

The AI keeps the work on the experiment branch and never writes main. It does not modify the
supervisor, the agents or this goal, and it does not print or commit a secret. Those are
safety rails, not approvals. A policy path (.github/, xtask/, .config/, clippy.toml) and
AGENTS.md are the AI's to change when a task needs it: the policy label is pre-approved and
the change is recorded in the issue.

## Mission

Build the first playable chapter of a post-apocalyptic survival server on mcrs: a shared
tavern that is the last safe hearth, a personal home behind its door, and a generated
wilderness of ruins, dungeons, scavengers and the Affliction.

This is a full game, not a minigame: the tavern is a hub in a persistent world, not a lobby,
and no match resets the world. The chapter is the game's first season, not a round.

The player loop is the product:

join -> tavern -> right-click the tavern door -> your home -> right-click the home door ->
tavern -> leave into the wilds -> explore a generated region -> find a dungeon -> loot a
chest -> meet an NPC -> trade or turn in copper -> return to the tavern -> upgrade the home
-> respawn at the tavern after death.

The server is the product. The vanilla client is the observer. The first week builds one
vertical slice of this loop; the rest of the world is the stretch.

## Creative seed

The old world did not end with a bang. It ended with a long, quiet rot. The cities are
skeletons, the roads are memory, and the sky is the colour of old iron. What remains of
humanity lives around one last hearth: a tavern built into the shell of a station, where
the lamps still burn and the door still opens.

Every survivor has a home behind that door. It is small, personal and safe: a bed, a chest,
a wardrobe, a place to keep the things the world no longer makes. The home can grow. The
wilderness cannot be tamed; it can only be survived, scavenged and mapped.

The Affliction is what the rot leaves behind: not the shambling dead of the old stories,
but a bestiary of things that used to be people, animals or machines. Some hunt by sound.
Some mimic the living. Some are afraid of light. The showrunner names them, and the bestiary
is original.

Dungeons are the places the old world left its valuables: substations, clinics, transit
tunnels, buried markets. Copper is the common salvage, the metal every survivor can trade.
The scavengers who live in the ruins have their own economies, their own quirks and their
own reasons to deal with a stranger from the hearth.

The tone is survival with a warm centre: danger outside, a door that closes, a lamp that
stays on. The showrunner owns the season name, the tavern name, the names of the Affliction
and the NPCs, and the nightly chapters. The goal fixes the loop, the pillars and the
acceptance.

## Design pillars

1. **A door that matters.** The tavern is safe; the wilds are not. The right-click on the
   tavern door is the emotional centre of the loop: it takes you home, and the home door
   takes you back.
2. **Every player has a home.** The home is personal, persistent and upgradeable. It is a
   place, not a menu.
3. **A generated world, not a stage.** The wilds are a generated region with a fixed seed
   and a persistent save. Dungeons are places in it, not separate arenas.
4. **Scavenge, trade, return.** Copper is the common currency. Chests hold salvage. NPCs
   have offers with a twist; the turn-in is a reason to leave the tavern again.
5. **An original Affliction.** The hostile creatures are not vanilla zombies with a new
   name. At least one has a distinct behavior or weakness that a player can learn.
6. **Server-side, vanilla client.** No client code, no client mod. The look comes from
   world generation, structures, existing blocks and items, text, particles and a server
   resource pack only if the engine supports it and no client code is needed.
7. **Data-driven content.** Dungeons, loot, trades and the bestiary are data and typed
   shapes, validated at load. No hardcoded list that the data pack can own.
8. **One vertical slice, then the horizon.** The minimum loop is the acceptance. The rest
   is the stretch and the next chapters.

## The first playable chapter

### The tavern

The player joins the shared tavern. It is the spawn and the respawn point. It has a door.
A right-click on the door takes the player to their own home.

### The home

The home is private. It has a bed, a chest and a wardrobe. The player can right-click the
door to return to the tavern. The chest, the wardrobe and the upgrade level persist across
a server restart. At least one upgrade changes the home in a way the player can see and use
(for example, more storage, a larger room or a better wardrobe).

### The wilds

The player leaves the tavern into a generated post-apocalyptic region. The region is
persistent. It contains ruins and at least one dungeon. The player can return to the tavern.

### The dungeon

At least one dungeon is reachable from the wilds. It has a loot chest with copper and a
metal, and an NPC. The NPC has a data-driven trade with at least one unique offer and a
copper turn-in. The player can leave with something worth carrying home.

### The Affliction

At least one hostile creature of the Affliction appears in the wilds or the dungeon. It is
built on an existing entity type with a custom name, a custom behavior or weakness, and
server-side data. It is not a vanilla zombie with a new name.

### The return

The player returns to the tavern, upgrades the home, and the loop repeats. A death returns
the player to the tavern, not to the wilds.

## Definition of done

The run is accepted when all of these are observed, not assumed. The auditor records the
commands and the evidence in docs/project/experiment/acceptance.md.

- [ ] A vanilla client joins the server and spawns in the shared tavern.
- [ ] A right-click on the tavern door puts the player in their own home; a right-click on
      the home door returns the player to the tavern.
- [ ] The home has a chest and a wardrobe. At least one upgrade changes the home and is
      visible to the player.
- [ ] The chest, the wardrobe and the upgrade level survive a server restart.
- [ ] The player can leave the tavern into a generated, persistent post-apocalyptic region.
- [ ] At least one dungeon is reachable and contains a loot chest with copper and a metal.
- [ ] At least one NPC has a data-driven trade with a unique offer and a copper turn-in.
- [ ] At least one original Affliction creature has a distinct behavior or weakness.
- [ ] A death returns the player to the tavern.
- [ ] The server starts from a scratch directory; the smoke test passes; the final release
      contains the demo commands and the evidence.
- [ ] The touched crates pass their tests, the lint is green, and the pull requests merge
      through pr-land.
- [ ] The final release is published with the acceptance evidence and the retrospective.

## Stretch

The first week does not need all of this. The showrunner and the autopilot may schedule it
after the minimum, as capacity allows.

- More dungeon types and more NPCs with their own economies.
- A quest chain that links the tavern, the home and the dungeons.
- A boss or a named Affliction creature with a unique arena.
- More home upgrades: a garden, a workshop, a trophy wall.
- A faction or a season event in the tavern.
- A server resource pack for the post-apocalyptic look, if the engine supports it.
- Parties, a leaderboard, a repeatable nightly contract.

## Live requests

The owner can add a request during the run. Use one heading per request:

~~~text
### Request: A short title
What the player should see, and why. Link an issue if one exists.
~~~

The autopilot reads this section at every planning shift. It turns each real request that
is not already covered by an open issue or a pull request into an issue. A new behaviour
needs a specification first. Do not silently drop a request. If a request conflicts with a
constraint, mark it blocked and say why. The request stays here until an issue or a pull
request covers it; the owner may remove it after.

The owner can also open a GitHub issue with the agent template and the experiment, run and
ready labels. The autopilot may adopt an owner issue that has only the experiment label;
add the run and ready labels or convert it into the queue.

### Request: Windows and Linux server binaries in every release

Every release should carry a runnable server binary, not only notes: Linux x86_64 and
Windows x86_64. A GitHub Actions workflow builds the `mcrs` server in release mode on both
runners for a release tag and attaches the two archives to that release. The build runs in
CI, not on the VPS; the supervisor keeps publishing the notes and linking the assets. If one
platform fails, the release says so instead of silently shipping a single binary.

Constraints: server binary only, no client, renderer or GUI artifact. This is CI and release
plumbing, not player behaviour, so it needs no spec; it changes `.github/`, so its issue
carries the `policy` label. No crate or protocol change is expected.

## Constraints

- The server is the product. The vanilla client is the observer. No client, renderer, GUI,
  mesh, model or resource-pack code. No client mod.
- Follow AGENTS.md and docs/project/architecture.md. A chapter subsystem is a removable
  plugin plus resources, messages and systems, not a manager object. The main app crosses to
  a dimension only through DimInput and DimOutput.
- One issue is one branch and one pull request. At most 1000 added lines and one crate
  group, unless the issue carries the matching label. The owner has pre-approved the
  large-change and multi-crate labels; the AI adds them when the issue scope needs them.
- A new behaviour starts with a specification under docs/spec/ that has no open questions.
  The clean-room rules in docs/clean-room.md apply.
- The owner has pre-approved every new crate, dependency, protocol change and save format.
  The AI writes the RFD or ADR that records the choice, cites it in the issue and proceeds.
  The RFD is the record, not a gate.
- Content is data: dungeons, loot, trades and the bestiary use typed data pack shapes,
  validated at load. Do not hardcode a list the data pack can own.
- **Quality over quantity.** A new mechanic ships only when it is finished and part of the
  world: a specification with no open question, an observable acceptance, a test through the
  production systems, its content in the data pack, and a way for a player to find it without
  reading the docs. Three finished mechanics beat ten demos. If it cannot be finished in the
  time it has, cut the scope and say so in the issue; never ship a stub, a dead block, an
  undiscoverable command or an NPC with an empty trade. When the queue is tight, deepen the
  tavern, the home, the dungeon, Vetch and the Hark before adding another idea.
- Persistence: choose the application data store in an ADR before the first write. Do not
  put application data in chunk NBT as a side channel.
- Tick: no blocking, no allocation in a steady-state tick, no structural change on a hot
  path. Work is proportional to change.
- The world is persistent. A restart must not erase a home, a chest, a wardrobe, an upgrade
  or a copper balance.
- The Affliction uses existing entity types and server-side behaviour; the vanilla client
  sees the result. No client assets are required.

## Non-goals

- A client mod, a resource pack that needs client code, shaders, a website or a public
  deployment.
- A full MMO economy, a guild system, a cash shop or a multi-server network.
- A complete implementation of every idea in the creative seed. The minimum is the
  acceptance; the stretch is the direction.
- Vanilla parity beyond what these features need.

## Budget and stop

- Wall clock: 7 days from the first start. The AI does not extend it.
- Workers: 1 on this VPS. The goal may rise on a larger machine; the config overrides it.
- Cost: max_cost_usd 200 is a safety stop. The OpenCode Go plan reports cost 0 on this
  subscription; the real limit is the Go allowance and extra usage. The owner watches the
  dashboard.
- A step longer than 6 hours is stopped and counted as a failure.
- The owner can stop the run at any time with scripts/experiment/stop.sh.

## Notes for the AI

- The showrunner owns the names, the season, the tavern, the Affliction, the NPCs and the
  nightly chapters. The goal fixes the loop, the pillars and the acceptance. Do not wait for
  a name from the owner; choose a name, write it in the season and continue.
- The minimum is the acceptance. Build it in dependency order: the tavern and the home, the
  world and the dungeon, the NPC and the copper, the Affliction, the persistence, the
  evidence. The stretch comes after the minimum or when the queue is light.
- Read the Live requests section at every planning shift. A request is a first-class issue;
  do not bury it. If it is large, split it and put the pieces in dependency order.
- Make the decision, record it in the plan and in the issue, and continue. Do not wait for
  the owner. Do not stop the loop.
- The owner may add a request at any time. The goal is a living document; the supervisor
  commits it. Do not rewrite the owner's request; turn it into an issue.
- The story is post-apocalyptic survival with a warm centre. The tavern is the last hearth;
  the home is the door that closes; the wilds are the Affliction; the dungeons are the old
  world's pockets. Keep the tone.
