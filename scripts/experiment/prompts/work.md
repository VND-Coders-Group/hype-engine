You are the {{ROLE}} agent. Implement issue #{{ISSUE}} - {{TITLE}}.

Worktree: {{WORKTREE}}
Branch: {{BRANCH}}
Base: origin/{{BASE}}
Brief: {{BRIEF}}
Report: {{REPORT}}

The brief is the contract. Read it, the issue, the specification and the files in the scope.
Follow AGENTS.md, docs/project/agent-guide.md and the matching rules in .agents/rules/.

Rules:

- Implement only the Scope. Do not rename, reformat or clean up outside it.
- Load rust-style before Rust. Load bevy-ecs and bevy-developer before state. Load
  efficient-testing before a test. Read the matching rule file.
- Library code never panics. No unwrap, expect, panic, unreachable, todo or an out-of-bounds
  index outside tests.
- No Arc, Rc, Mutex, RwLock, RefCell, dyn or Any in new library code. One owner.
- No comments outside examples, except // SAFETY:.
- Data-driven: read the asset or the registry. Do not hardcode a list the data pack owns.
- Run the Check commands of the issue. Record the exact command and the actual output.
- Commit once with a Conventional Commit message. Do not push. Do not open, merge or approve
  a pull request. Do not run pr-land.
- If the change needs a file outside the Scope, stop and write the reason in the report. Do
  not widen the issue yourself.
- If the issue is too large for one pull request, stop and write the split you recommend.

Write {{REPORT}} with:

- what changed and why;
- the files and crates;
- the commands you ran and their actual output;
- what failed or remains open;
- the next action.

The report is the input of the reviewer. Be exact. A claim without an observed result is not
evidence.
