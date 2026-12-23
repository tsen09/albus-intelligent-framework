"""Construct conversation messages and extract public assistant text."""

from collections.abc import Sequence

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage

type History = Sequence[HumanMessage | AIMessage]


def build_messages(question: str, history: History = ()) -> list[BaseMessage]:
    if not question.strip() or "\x00" in question:
        raise ValueError("Expected a non-blank question without null bytes")
    return [*history, HumanMessage(content=question)]


def final_text(message: BaseMessage) -> str:
    if (
        not isinstance(message, AIMessage)
        or message.tool_calls
        or message.invalid_tool_calls
    ):
        raise RuntimeError("Expected a final assistant message")
    text = message.text
    if not text.strip() or "\x00" in text:
        raise RuntimeError("Invalid assistant text")
    return text


def text_delta(chunk: BaseMessage) -> str:
    """Skip non-assistant messages and structured tool calls."""
    if not isinstance(chunk, AIMessage) or chunk.tool_calls or chunk.invalid_tool_calls:
        return ""
    text = chunk.text
    if "\x00" in text:
        raise RuntimeError("Invalid assistant delta")
    return text
