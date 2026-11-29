Write the release notes for {{TAG}} ({{TITLE}}).

Base: {{BASE}}
Brief: {{BRIEF}}
Notes file: {{NOTES}}

Read the brief, the goal, the season, the plan, the acceptance file, the merged pull requests
and the commit list since the last release.

Write {{NOTES}} with one chapter of the story and the work that shipped. Use this shape:

# <the chapter title>

## The chapter

Two or three sentences in the voice of the season. What changed in the world tonight.

## What shipped

- #<pr> <title>
- ...

## Evidence

- The commands and the actual results that prove the change.
- The tests that pass.
- The server path, if it runs.

## Next

- The next chapter and the next issues.

Rules:

- Do not invent a merged pull request or a test result.
- Do not publish. Do not push. Do not merge.
- Keep it under 120 lines.
- Write in English.
