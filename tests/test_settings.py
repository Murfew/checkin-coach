from pathlib import Path

import pytest
from fake_claude import FAKE_API_KEY
from pydantic import ValidationError

from checkin_coach.settings import Settings

pytestmark = pytest.mark.usefixtures("api_key")


def test_missing_api_key_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ANTHROPIC_API_KEY")

    with pytest.raises(ValidationError):
        Settings()


def test_blank_api_key_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", " ")

    with pytest.raises(ValidationError):
        Settings()


def test_api_key_hidden_in_repr_and_str() -> None:
    settings = Settings()

    assert FAKE_API_KEY not in repr(settings)
    assert FAKE_API_KEY not in str(settings)


def test_blank_claude_model_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CLAUDE_MODEL", " ")

    with pytest.raises(ValidationError):
        Settings()


def test_loads_dotenv_with_unknown_keys(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("ANTHROPIC_API_KEY")
    unknown_key = "UNKNOWN_KEY"
    env_file = tmp_path / ".env"
    env_file.write_text(
        f"ANTHROPIC_API_KEY={FAKE_API_KEY}\n{unknown_key}=should_be_ignored\n"
    )

    settings = Settings(_env_file=env_file)

    assert settings.anthropic_api_key.get_secret_value() == FAKE_API_KEY
