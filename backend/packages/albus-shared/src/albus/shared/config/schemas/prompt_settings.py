"""Literal operator-owned extensions around an assembled system prompt."""

from pydantic import BaseModel, ConfigDict, Field


class PromptOverlay(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    prepend: str = Field(default="", strict=True)
    append: str = Field(default="", strict=True)

    @property
    def is_empty(self) -> bool:
        return not (self.prepend.strip() or self.append.strip())

    def apply(self, prompt: str, *, separator: str = "\n\n") -> str:
        """Return the prompt with non-empty prepend/append blocks applied."""
        parts = [
            segment
            for segment in (
                self.prepend.strip(),
                prompt.strip(),
                self.append.strip(),
            )
            if segment
        ]
        return separator.join(parts)