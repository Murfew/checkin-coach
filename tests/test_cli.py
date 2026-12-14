import pytest
from anthropic import AuthenticationError
from anthropic.types import StopReason
from fake_claude import (
    FAKE_API_KEY,
    ReplyWith,
    make_message,
    make_status_error,
    text_block,
)
from httpx2 import codes
from typer.testing import CliRunner

from checkin_coach.cli import app


@pytest.mark.usefixtures("api_key", "cli_client")
class TestAsk:
    def test_prints_answer_verbatim(
        self, runner: CliRunner, reply_with: ReplyWith
    ) -> None:
        answer = "[link] [/i] :smile: " + "a" * 100
        reply_with(make_message([text_block(answer)], "end_turn"))

        result = runner.invoke(app, ["ask", "why?"])

        assert result.exit_code == 0
        assert answer + "\n" == result.stdout
        assert not result.stderr

    @pytest.mark.parametrize(
        "empty_value",
        [pytest.param("", id="empty"), pytest.param("    ", id="whitespace")],
    )
    def test_rejects_blank_question(
        self, empty_value: str, reply_with: ReplyWith, runner: CliRunner
    ) -> None:
        reply_with(AssertionError("API should not be called"))

        result = runner.invoke(app, ["ask", empty_value])

        assert isinstance(result.exception, SystemExit)
        assert result.exit_code == 1
        assert "question is empty" in result.stderr

    def test_without_api_key_names_it(
        self, runner: CliRunner, reply_with: ReplyWith, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        reply_with(AssertionError("API should not be called"))
        monkeypatch.delenv("ANTHROPIC_API_KEY")

        result = runner.invoke(app, ["ask", "why?"])

        assert isinstance(result.exception, SystemExit)
        assert result.exit_code == 1
        assert "ANTHROPIC_API_KEY is not set" in result.stderr
        assert len(result.stderr.splitlines()) == 1

    @pytest.mark.parametrize(
        "api_key_value",
        [pytest.param("", id="empty"), pytest.param("  ", id="whitespace")],
    )
    def test_with_empty_api_key_names_it(
        self,
        runner: CliRunner,
        monkeypatch: pytest.MonkeyPatch,
        api_key_value: str,
        reply_with: ReplyWith,
    ) -> None:
        reply_with(AssertionError("API should not be called"))
        monkeypatch.setenv("ANTHROPIC_API_KEY", api_key_value)

        result = runner.invoke(app, ["ask", "why?"])

        assert isinstance(result.exception, SystemExit)
        assert result.exit_code == 1
        assert "ANTHROPIC_API_KEY is not set" in result.stderr
        assert len(result.stderr.splitlines()) == 1

    @pytest.mark.parametrize(
        ("stop_reason", "output", "content"),
        [
            pytest.param(
                "max_tokens",
                "cut off",
                "some content",
                id="cut-off",
            ),
            pytest.param("refusal", "declined", "", id="declined"),
        ],
    )
    def test_reports_unfinished_answer(
        self,
        stop_reason: StopReason,
        output: str,
        content: str,
        reply_with: ReplyWith,
        runner: CliRunner,
    ) -> None:
        reply_with(make_message([text_block(content)], stop_reason))

        result = runner.invoke(app, ["ask", "why?"])

        assert result.exit_code == 1
        assert not result.stdout
        assert output in result.stderr

    def test_reports_claude_error(
        self, reply_with: ReplyWith, runner: CliRunner
    ) -> None:
        reply_with(make_status_error(AuthenticationError, codes.UNAUTHORIZED))

        result = runner.invoke(app, ["ask", "why?"])

        assert result.exit_code == 1
        assert "Error: " in result.stderr
        assert "ANTHROPIC_API_KEY" in result.stderr
        assert "Traceback" not in result.stderr
        assert FAKE_API_KEY not in result.stderr
        assert FAKE_API_KEY not in result.stdout

    def test_sends_stripped_question(
        self,
        reply_with: ReplyWith,
        sent_requests: list[dict[str, object]],
        runner: CliRunner,
    ) -> None:
        reply_with(make_message([text_block("Some answer...")], "end_turn"))

        result = runner.invoke(app, ["ask", "  why?  "])

        assert result.exit_code == 0
        assert len(sent_requests) == 1
        assert sent_requests[0]["messages"] == [{"role": "user", "content": "why?"}]

    def test_sends_configured_model(
        self,
        reply_with: ReplyWith,
        sent_requests: list[dict[str, object]],
        runner: CliRunner,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        sonnet = "claude-sonnet-5-5"
        reply_with(make_message([text_block("Some answer...")], "end_turn"))

        monkeypatch.setenv("CLAUDE_MODEL", sonnet)

        result = runner.invoke(app, ["ask", "why?"])

        assert result.exit_code == 0
        assert len(sent_requests) == 1
        assert sent_requests[0]["model"] == sonnet
