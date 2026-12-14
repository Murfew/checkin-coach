---
description: Quiz me on the current branch's changes before I merge, to check I understand them.
argument-hint: "[focus]"
disable-model-invocation: true
allowed-tools: Bash(git fetch *) Bash(git diff *) Bash(git log *) Bash(git branch *) Bash(gh pr view *) Bash(gh issue view *)
---

Quiz me on this branch so I can show I understand it before merging. Extra focus, if any: $ARGUMENTS

!`git fetch --quiet origin main || echo Fetch failed, origin/main may be stale`

Branch: !`git branch --show-current`

!`git diff --merge-base origin/main --stat`

!`git diff --merge-base origin/main`

Read the linked issue first (the digits after the type in the branch name) with `gh issue view <n>`.

## How to quiz

- Ask 4 questions, one at a time. Wait for my answer before the next one. Never hint or answer before I've tried.
- Cover, in this order:
  1. **Trace:** what happens, step by step, when the main path in this change runs.
  2. **Why:** why this approach over one named alternative.
  3. **Failure:** what happens when a specific input is bad or a call fails, citing a real line.
  4. **Change:** what would break if a specific line changed, and which test would catch it (or that none would).
- Base every question on a real file and line in the diff, not general knowledge.
- After each answer, mark it **solid**, **partial** or **gap**, and for partial or gap name the missing piece and the file:line to reread. Keep it to two lines.
- End with one line: **ready to merge**, or the parts to reread first. Ready only if no answer is a gap.
- Don't change files, and don't write my PR's "In my own words" section.
