# checkin-coach

A check-in coach: weight data in, tested calorie and macro calls and cited
research advice out.

> Work in progress. Built on the reusable parts of
> [chess-coach](https://github.com/Murfew/chess-coach).

## Requirements

- Python 3.14+
- [uv](https://docs.astral.sh/uv/)

## Installation

```bash
git clone https://github.com/Murfew/checkin-coach.git
cd checkin-coach
uv sync
echo "ANTHROPIC_API_KEY=your-key" > .env
```

## Usage

Ask Claude a question; the answer goes to stdout:

```bash
uv run checkin ask "How fast should I lose weight in a cut?"
```

Errors print one line to stderr and exit with status 1.

| Variable            | Default            | Purpose                |
| ------------------- | ------------------ | ---------------------- |
| `ANTHROPIC_API_KEY` | required           | Every command needs it |
| `CLAUDE_MODEL`      | `claude-haiku-5-5` | Model `ask` uses       |

## Development

```bash
uv run pytest                 # tests
uv run ruff check             # lint
uv run ruff format --check    # formatting
uv run mypy src tests         # types
uv run pre-commit install     # once: gitleaks runs before each commit
```

Every change goes through an issue, a branch and a squash-merged pull request.

## License

[MIT](LICENSE)
