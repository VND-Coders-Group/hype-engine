# The chapter demo commands: `/tavern`, `/home` and `/wilds`

This document states the three travel commands of the final release of the chapter. Each command
is a player command. `/tavern` moves a player to the tavern hearth. `/home` moves a player to the
home of that player. `/wilds` moves a player to the wilds. The document states the command tree, the
permission, the destination, the travel path, the success line, the error line and the refusal of
a source that is not a player. It does not state a door, a trade, an upgrade, a creature or the
byte layout of the protocol.

`hearth-door.md` owns the tavern, the home and their doors. `wilds-region.md` owns the wilds and
its route. `command-parser.md`, `commands-packet.md` and `command-permissions.md` own the command
tree, the parse and the permission model. `home-upgrade.md` owns the level of a home, and
`trade-counter.md` owns an offer of a counter.

The season gives the names that the player sees. The showrunner owns the letters of each reply. A
rule of this document states the role of the reply, not its letters.

## 0. Conventions

### 0.1 Terms

- **Server**, **client**, **vanilla client**, **serverbound**, **clientbound**: as `login.md`,
  section 0.1, defines them.
- **Command line**, **tree**, **literal**, **executable**, **source**: as `command-parser.md`,
  section 0.1, defines them.
- **Player tree**: as `commands-packet.md`, section 0.1, defines it.
- **Permission level**: as `command-permissions.md`, section 0.1, defines it.
- **Tavern**, **tavern shape**, **tavern spawn point**, **home**, **home shape**,
  **home arrival point**, **plot**: as `hearth-door.md`, section 0.1, defines them.
- **Wilds**, **wilds route**, **wilds arrival point**: as `wilds-region.md`, section 0.1,
  defines them.
- **Tavern hearth**: the tavern spawn point of the tavern shape. The player knows the tavern as
  the Lantern & Line.
- **Level of a home**: as `home-upgrade.md`, section 0.1, defines it.
- **Counter**, **offer**: as `trade-counter.md`, section 0.1, defines them.
- **Player source**: a source that is the player who sends the command line.
- **Non-player source**: a source that is not a player source. The console and a command block
  are non-player sources.
- **Chapter commands**: the three travel commands of the chapter: `/tavern`, `/home` and
  `/wilds`.
- **Travel**: a move of one player to a destination that a chapter command causes.
- **Destination of a chapter command**: the block position that the command travels the player
  to. The destination of `/tavern` is the tavern spawn point. The destination of `/home` is the
  home arrival point of the plot of that player. The destination of `/wilds` is the wilds arrival
  point of the wilds route.
- **Destination dimension**: the dimension that holds the destination of a chapter command: the
  tavern, the home dimension `mcrs:home` or the wilds.
- **Destination shape**: the data-pack shape that states the destination: the tavern shape, the
  home shape of the plot of the player or the wilds route.
- **Success line**: the one line that a chapter command sends to a player after a travel.
- **Error line**: the one line that a chapter command sends to a player when it does not travel
  the player.
- **Command target state**: the state of a player that the server keeps for a command after a
  travel.
- **Travel effect**: the effect that `AppCommandsExt::add_command_effect` registers for a chapter
  command and that reaches `Worlds::teleport`.

### 0.2 Provenance

The labels are those of `registry.md`, section 0.3. Each rule states its kind and its confidence.
Every rule of this document has the label `design`, because the commands are a choice of the
chapter. Each rule states its observer. The observer is the player, the command source, the
command tree or the server.

### 0.3 ID prefix

`CDC`.

### 0.4 Scope

In scope: the three chapter commands, their node in the command tree, their permission, their
destination, their travel path, their success line, their error line and their refusal of a
non-player source.

Out of scope: the data pack that states the tavern, the home and the wilds; the doors of the
chapter; the upgrade of a home; the counter; the application data store; the byte layout of the
protocol packets.

## 1. The commands in the command tree

### CDC-001: The chapter commands in the command tree

- **Observer:** the command tree.
- **Behavior:** the server registers the three chapter commands `/tavern`, `/home` and `/wilds`
  on `VanillaCommands` after `CommandPlugin` through `AppCommandsExt::add_command`. Each chapter
  command is a root literal of the command tree. Each chapter command is executable and takes no
  argument. A chapter command has no child. A command line that holds a chapter command and an
  argument is a syntax error, and no command runs.
- **Edge cases:** none.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the commands are the shortcuts of
the demo run. Three root literals with no argument give one line for each place.

### CDC-002: The permission of each chapter command

- **Observer:** the command tree.
- **Behavior:** the permission of each chapter command is `All`. The permission check of a
  chapter command is a requirement of the command level `All`. Every player source passes this
  check. The server does not hide a chapter command from the command tree. The player tree of
  every player holds the three chapter commands.
- **Edge cases:** a player source that is not an operator is a player at permission level `All`
  and passes the check.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: a demo command must work for a
player who is not an operator. A hidden command is not a command of the final release.

## 2. The destination of a chapter command

### CDC-003: `/tavern` travels to the tavern hearth

- **Observer:** the player.
- **Behavior:** a player source that runs `/tavern` travels to the tavern hearth, the tavern
  spawn point of the tavern shape. The player arrives in the tavern at that block position.
- **Edge cases:** none.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the tavern is the spawn and the
return step of the loop (HRD-001, HRD-002). The command is the shortcut to the hearth.

### CDC-004: `/home` travels to the home arrival point

- **Observer:** the player.
- **Behavior:** a player source that runs `/home` travels to the home arrival point of the plot
  of that player. The player arrives in the home dimension at that block position. A second run
  of `/home` by that player travels to the same plot. Two players who run `/home` arrive in two
  plots.
- **Edge cases:** the home of a player is not the home of another player (HRD-007, HRD-009).

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the command shows that the home
exists and is personal. The plot of a player is the destination of the command.

### CDC-005: `/wilds` travels to the wilds arrival point

- **Observer:** the player.
- **Behavior:** a player source that runs `/wilds` travels to the wilds arrival point of the
  wilds route. The player arrives in the wilds at that block position. Every player who runs
  `/wilds` arrives in the same wilds.
- **Edge cases:** none.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the wilds are a shared region
(WLD-005). The command shows that the generated region is reachable.

## 3. The travel and the reply

### CDC-006: The travel path

- **Observer:** the server.
- **Behavior:** every travel of a chapter command goes through `Worlds::teleport`. The chapter
  command registers a travel effect through `AppCommandsExt::add_command_effect`, and the effect
  reaches `Worlds::teleport`. A handler of a chapter command does not write
  `ChangeDimensionRequest`. After the travel, the command target state of the player names the
  destination dimension and the destination of the command. A later command or travel effect
  finds the player in the destination dimension.
- **Edge cases:** none.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: one travel path keeps the command
target state fresh. A handler that writes a change of dimension itself leaves the command target
state in the old dimension, and a later command finds the player in the wrong place.

### CDC-007: The success line

- **Observer:** the player.
- **Behavior:** a chapter command that travels a player sends one success line to that player. The
  line names the destination place of the command: the tavern, the home or the wilds. The
  showrunner owns the letters of the line. The success line is the only reply of a chapter
  command that travels the player.
- **Edge cases:** none.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: a player must see that the travel
happened and which place the command reached.

### CDC-008: A destination that is absent

- **Observer:** the player.
- **Behavior:** a chapter command that cannot travel because its destination dimension or its
  destination shape is not in the world changes nothing and travels nobody. The player stays in
  the dimension and at the block position of the command. The command sends one error line to the
  player. The error line states that the destination is not in the world.
- **Edge cases:** the destination dimension is absent when the world holds no dimension with the
  key of the destination. The destination shape is absent when the world holds no tavern shape,
  no home shape of the plot of the player or no wilds route.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: a command that fails in silence
is undiscoverable. An error line names the absent place, and a player who reads it knows why the
command did nothing.

### CDC-009: A source that is not a player

- **Observer:** the command source.
- **Behavior:** a chapter command that a non-player source runs fails. The command travels nobody
  and sends one error line that states that a command of that source cannot run. The console and
  a command block are non-player sources. A player source is the only source that runs a chapter
  command.
- **Edge cases:** a player source that is not an operator is a player source and runs each
  chapter command (CDC-002).

Provenance: `design`. Kind: semantic. Confidence: high. Reason: a chapter command moves one
player. A source with no player has no destination, and a silent failure hides the cause.

### CDC-010: No change other than the travel

- **Observer:** the player.
- **Behavior:** a chapter command opens no screen, changes no item, changes no block, resets no
  world, changes no level of a home and changes no offer of a counter. The travel of the player
  is the only change in the world that a chapter command causes.
- **Edge cases:** none.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: the commands are shortcuts of the
demo run. A command that changes another state breaks the promise of the place.

### CDC-011: A travel of zero distance

- **Observer:** the player.
- **Behavior:** when the player is already at the destination of the chapter command, the travel
  moves the player by zero distance. The command still succeeds and sends the same success line
  (CDC-007).
- **Edge cases:** a player who is in the destination dimension at another block position is not
  at the destination.

Provenance: `design`. Kind: semantic. Confidence: high. Reason: a command must work at each
time. A player who runs `/tavern` in the tavern must see the same reply as a player who runs it
from the wilds.

## Unresolved

None.
