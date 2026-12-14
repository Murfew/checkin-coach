import json
from collections.abc import Callable, Mapping
from types import MappingProxyType
from typing import Annotated, Self

from anthropic import APIStatusError
from anthropic.types import (
    ContentBlock,
    Message,
    StopReason,
    TextBlock,
    ThinkingBlock,
    Usage,
)
from httpx2 import Request, Response
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    PositiveInt,
    StringConstraints,
    model_validator,
)

FAKE_REQUEST = Request("POST", "https://api.anthropic.com/v1/messages")
MODEL = "test-model"
FAKE_API_KEY = "fake-api-key"
EXPLANATION = MappingProxyType(
    {
        "move_number": 12,
        "move_played": "Qxb7",
        "better_move": "Nf3",
        "why": "Taking the pawn lets Black trap your queen with Rb8.",
    }
)
"""A valid `MistakeExplanation`, read-only; use `|` to make a changed copy."""

type ReplyWith = Callable[[Message | Exception], None]
"""The `reply_with` fixture: sets what `create` and `parse` return or raise."""


def thinking_block() -> ThinkingBlock:
    """Build a thinking block; its content never matters to the app."""
    return ThinkingBlock(type="thinking", thinking="", signature="fake-signature")


def text_block(text: str) -> TextBlock:
    """Build a text block holding the given text."""
    return TextBlock(type="text", text=text)


def json_block(data: Mapping[str, object]) -> TextBlock:
    """Build a text block holding the data as a JSON object."""
    # json can't serialise a MappingProxyType, so copy it into a dict first.
    return text_block(json.dumps(dict(data)))


def make_message(
    content: list[ContentBlock], stop_reason: StopReason | None
) -> Message:
    """Build a response with the given blocks and stop reason."""
    return Message(
        id="msg_test",
        type="message",
        role="assistant",
        model=MODEL,
        content=content,
        stop_reason=stop_reason,
        usage=Usage(input_tokens=1, output_tokens=1),
    )


def make_status_error(
    error_class: type[APIStatusError], status_code: int, body: object | None = None
) -> APIStatusError:
    """Build an SDK status error with the given class, status and body."""
    response = Response(status_code, request=FAKE_REQUEST)
    return error_class("test error", response=response, body=body)


SAN_PATTERN = r"^(?:O-O(?:-O)?|[KQRBN][a-h]?[1-8]?x?[a-h][1-8]|[a-h](?:x[a-h])?(?:[2-7]|[18]=[QRBN]))[+#]?$"
SanMove = Annotated[str, Field(pattern=SAN_PATTERN)]


class MistakeExplanation(BaseModel):
    """Claude's explanation of one mistake in the player's game."""

    model_config = ConfigDict(frozen=True)

    move_number: PositiveInt = Field(description="The move number of the mistake.")
    move_played: SanMove = Field(
        description="The move the player made, in SAN, without annotations like ! or ?."
    )
    better_move: SanMove = Field(
        description="The move the player should have made instead, in SAN, without annotations like ! or ?."
    )
    why: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)] = Field(
        description="A short, plain-words explanation of why the better move is better."
    )

    @model_validator(mode="after")
    def check_moves_differ(self) -> Self:
        """Reject an answer that recommends the move the player already made."""
        if self.move_played == self.better_move:
            raise ValueError("better_move must differ from move_played")
        return self
