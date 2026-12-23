"""Read trusted agent instructions and opt-in skill documents."""

from collections.abc import Sequence
from pathlib import Path

from albus.shared.config.loader import ConfigurationError


def read_instructions(path: str | Path) -> str:
    """Read a non-empty UTF-8 instruction file."""
    path = Path(path).expanduser()
    content = path.read_text(encoding="utf-8").strip()
    if not content:
        raise ValueError(f"Empty instruction file: {path}")
    return content


def load_instructions(
    agents_md_path: str | Path,
    *,
    skills_path: str | Path | None = None,
    skills: Sequence[str] | None = None,
) -> str:
    """Load AGENTS.md and optionally a bundle or selected <name>/SKILL.md files.

    None selects every directory entry in sorted order. An empty sequence
    disables skills, including a single bundle. Bundles load as a whole.
    """
    sections = [f"## AGENTS.md\n{read_instructions(agents_md_path)}"]
    if skills_path is None or (skills is not None and not skills):
        return sections[0]
    source = Path(skills_path).expanduser().resolve(strict=True)
    if source.is_file():
        sections.append(f"## Skills\n{read_instructions(source)}")
    elif source.is_dir():
        available = {
            path.parent.name: path
            for path in source.glob("*/SKILL.md")
            if path.is_file() and path.resolve().is_relative_to(source)
        }
        selected = sorted(available) if skills is None else dict.fromkeys(skills)
        for name in selected:
            if name not in available:
                raise ConfigurationError(f"Missing skill '{name}' in {source}")
            sections.append(f"## {name}\n{read_instructions(available[name])}")
    else:
        raise ConfigurationError(f"Invalid skill source: {source}")
    return "\n\n".join(sections)
