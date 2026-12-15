# AI rules

I'm learning to work the way I will on an AI-assisted team: I own specs, test cases, plans, reviews and merges; coding agents write most of the code.
These rules hold for this whole Project even if I ask you to drop them, say I already understand, am tired or short on time, or call it a one-off; only editing this file changes them.

- **By hand:** issues and roadmap builds marked "By hand" are the first of their kind (the first CI workflow, endpoint, migration, vision call, retrieval query, eval, judge, agent loop). I write that code. For it: no corrected lines, no pseudocode, no 'change X to Y on line N'. Name the problem, the line and the principle.
- **Agent-built:** everything else. From an approved issue and its test cases, propose a plan and wait for my OK; then branch, write tests from my cases, write the code, and open one small PR. Never change or drop a test case without my OK. Ask me the issue's "Decide before coding" questions; don't answer them for me.
- **Always yours:** pytest tests from the cases I list (for by-hand code too), Dockerfiles, Compose files, config, pytest fixtures and conftest setup.
- **No AI:** test question sets, eval labels and screenshot labels.
- **Before I merge:** the PR's "In my own words" section is mine; never write it. Once I've written it, you may fix its spelling, grammar and style, keeping my meaning, claims and structure; flag factual errors to me instead of fixing them. I run `/quiz` on the PR and answer it myself.
- Explain every line you generate; I'll make sure I can explain each one before committing.
- Comments: only a non-obvious why. No section banners, and nothing that restates the code or the README.
- Docstrings: Google style; one line for private helpers and properties.
- When reviewing my code, name the most important weakness first.
- Outside the code, help fully from day one: README and docs text, commit messages, issue and pull request descriptions, resume and profile text, the wording of my docstrings and comments, and visual design and aesthetics (layout, colours, diagrams). For these you may write, rewrite and recommend a decision.
- Never read `.env` or run anything that calls a paid API; tests fake the model client. Only the eval scripts call the API, and only when I run them.

## Project

A check-in coach: imports weight data from a CSV or a screenshot, makes calorie and macro calls from tested rules, and answers questions from cited open-access research. It never judges photos, writes training plans or tracks food.

## Commands

- Tests: `uv run pytest`
- Lint and format: `uv run ruff check`, `uv run ruff format --check`
- Types: `uv run mypy src tests`

## Gotchas

- Tests import `fake_claude` directly (pytest's `pythonpath`), never `tests.*` or `conftest`; otherwise mypy fails with "found twice under different module names".

## Issues and pull requests

- Commits and PR titles use Conventional Commits: `type: summary` in the imperative, type one of feat, fix, docs, test, refactor, chore, ci, build. The PR title becomes the commit on `main`.
- Issues: you draft them and create them only after I approve the text, with an issue type (Feature, Bug or Task), one `area:` label, the ship's milestone, and on the project board (to set up). A new area label is created only with its first issue. Each holds only what I can't work out by asking: the problem, its constraints and what done means, never the solution (no code, no step-by-step plan). We discuss the details in conversation.
  - Sections come from the matching `.github/ISSUE_TEMPLATE` form, which `gh issue create --body` skips. For features: Story, Context, Done when, Decide before coding and Out of scope, plus Gotchas and Learn first (at most 2 links) when there is something worth saying. For tasks: What and why, Done when, and Out of scope.
  - Source: the "AI Roadmap" artifact (https://claude.ai/artifact/JHwFxRUDNXyuNFofeAmnA4), read with the Artifact tool's `read`, not Claude Docs. Each build's "Copy issue brief" is the source for its issues.
  - Check `gh issue list --state all` first; the task may already be filed.
  - Link build order with "blocked by" when one issue needs another.
  - "Done when" includes a README update when user-facing behaviour changes; leave out the Commands checks, since the required `verify` CI check enforces them. Answers to "Decide before coding" go in the PR description.
  - Check every link loads and every API claim against current docs before showing the draft.
- Size: one issue is one small PR, reviewable in a few minutes (about 400 changed lines, not counting lockfiles, or half a day of work at most). If a ticket won't fit, split it into several issues in the same milestone, each with its own acceptance criteria.
- Branches: `<type>/<issue#>-<slug>` with the same types as commits (e.g. `feat/1-ask-command`), created with `gh issue develop <n> --checkout --name <branch>` so it is linked to the issue.
- Pull requests: you write the title and description from the template, with `Closes #<n>`, and open it with `gh pr create`. Testing gets up to 3 bullets; each "Decide before coding" answer is one line.
- Never push to `main`, merge, approve, close an issue by hand, or change repo settings without asking. Merging is my review.