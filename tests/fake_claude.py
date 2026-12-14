import json
from collections.abc import Callable, Mapping
from datetime import date
from types import MappingProxyType
from typing import Annotated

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
    PositiveFloat,
    StringConstraints,
)

FAKE_REQUEST = Request("POST", "https://api.anthropic.com/v1/messages")
MODEL = "test-model"
FAKE_API_KEY = "fake-api-key"
READING = MappingProxyType(
    {
        "measured_on": "2026-12-01",
        "weight_lbs": 181.2,
        "trend_lbs": 180.6,
        "note": "Read from the trend screen.",
    }
)
"""A valid `WeightReading`, read-only; use `|` to make a changed copy."""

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


class WeightReading(BaseModel):
    """A weight reading Claude extracted, used to test structured answers."""

    model_config = ConfigDict(frozen=True)

    measured_on: date = Field(description="The day the weight was measured.")
    weight_lbs: PositiveFloat = Field(description="The scale weight, in pounds.")
    trend_lbs: PositiveFloat = Field(description="The trend weight, in pounds.")
    note: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)] = (
        Field(description="Anything unclear about the reading.")
    )
