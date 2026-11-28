# Review checklist

Use this with the `review-pr` skill. Report findings in severity order with `path:line`.

## Correctness

- The change matches the issue and the specification, not a different problem.
- Every failure path returns an error or a value; no panic and no out-of-bounds index.
- Counters use `checked_*` or `wrapping_*`.
- A disconnect, a death, a leave and a timeout are handled.

## Scope

- One issue, one crate group, under 1000 added lines.
- No rename, reformat or cleanup outside the issue.
- No new crate, dependency or RFD without a decision.

## ECS and state

- One authoritative representation per fact.
- A projection has one owner and a stated update rule.
- A phase is an enum value, not a set of boolean markers.
- A system is a transformation over a query, not a method on an object.
- No `&mut World` in a system.
- No structural change on a hot path.

## Layers and boundaries

- A lower layer does not depend on a higher one.
- Bevy is a feature below layer 4, not a requirement.
- A dimension crosses the boundary only through `DimInput` and `DimOutput`.
- A shared fact is one component in the shared crate; a client type is not copied into it.

## Data and clean-room

- A list that the data pack owns is not hardcoded.
- A generated report is not edited by hand.
- No class, method or field name of the reference appears in code, comments, tests, docs or
  the pull request.
- A `DataVersion` mismatch is a loud error.

## Performance and safety

- No allocation in a steady-state tick.
- Work is proportional to change.
- No blocking socket, disk read, sleep or wall clock in a system.
- No `Arc`, `Rc`, lock, interior mutability, `dyn` or `Any` in new code.
- No secret, token or `.env` content in the diff.

## Tests

- A test can fail because of our code.
- Cases that differ only in data are one table.
- A sweep keeps a small case in the default tier.
- No test was deleted or weakened.
- The commands and their actual output are in the pull request.
