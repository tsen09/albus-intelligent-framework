"""Shared metadata and async delegation contract for Albus agents."""

from abc import ABC, abstractmethod

from langchain_core.tools import StructuredTool


def _required_text(value: str, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value.strip()


class BaseAgent(ABC):
    """Expose stable agent metadata without retaining per-request state."""

    def __init__(self, *, name: str, display_name: str, description: str) -> None:
        self._name = _required_text(name, "name")
        self._display_name = _required_text(display_name, "display_name")
        self._description = _required_text(description, "description")

    @property
    def name(self) -> str:
        """Machine identifier for routing and tool registration."""
        return self._name

    @property
    def display_name(self) -> str:
        """Human-readable label for the UI and logs."""
        return self._display_name

    @property
    def description(self) -> str:
        """Tell the lead agent when to delegate to this agent."""
        return self._description

    @abstractmethod
    async def ainvoke(self, question: str) -> str:
        """Answer one delegated question."""

    def as_tool(self) -> StructuredTool:
        """Expose only the question to the lead agent's tool schema."""

        async def invoke(question: str) -> str:
            return await self.ainvoke(question)

        return StructuredTool.from_function(
            coroutine=invoke, name=self.name, description=self.description
        )
