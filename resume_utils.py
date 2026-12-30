"""Pure helper functions, kept separate from the UI so they can be tested."""
import math
from typing import Any

TITLE_KEYS = ("title", "name", "skill", "qualification", "role", "area")


def as_list(value: Any) -> list:
    return value if isinstance(value, list) else []


def to_score(value: Any) -> int:
    """Turn 85, "85", "85/100" or "85%" into an int from 0 to 100."""
    try:
        number = float(str(value).split("/")[0].strip().rstrip("%"))
        if math.isnan(number):
            raise ValueError
        return int(round(max(0.0, min(100.0, number))))
    except (ValueError, OverflowError):
        raise ValueError("The AI returned an unreadable score. Please try again.")


def describe(item: Any) -> tuple[str, str]:
    """Return (title, detail) for a string or a dict returned by the model."""
    if not isinstance(item, dict):
        return str(item), ""
    key = next((k for k in TITLE_KEYS if item.get(k)), None)
    title = str(item[key]) if key else "Item"
    parts = []
    for k, v in item.items():
        if k == key or not v:
            continue
        parts.append(", ".join(map(str, v)) if isinstance(v, list) else str(v))
    return title, " | ".join(parts)


def to_markdown(heading: str, data: dict) -> str:
    """Build a readable report from the model's JSON."""
    lines = [f"# {heading}", ""]

    def add(name: str, value: Any, level: int = 2) -> None:
        lines.extend([f"{'#' * level} {name.replace('_', ' ').capitalize()}", ""])
        if isinstance(value, dict):
            for k, v in value.items():
                add(k, v, level + 1)
            return
        if isinstance(value, list):
            for item in value:
                title, detail = describe(item)
                lines.append(f"- {title}: {detail}" if detail else f"- {title}")
            if not value:
                lines.append("None found.")
        else:
            lines.append(str(value))
        lines.append("")

    for key, value in data.items():
        add(key, value)
    return "\n".join(lines)
