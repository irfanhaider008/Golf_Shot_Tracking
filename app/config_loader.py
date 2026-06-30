"""Load project configuration from PROJECT_GUIDE.md YAML block."""

import re
from pathlib import Path

import yaml

_GUIDE_PATH = Path(__file__).resolve().parent.parent / "PROJECT_GUIDE.md"
_CONFIG_PATTERN = re.compile(
    r"```yaml\s*\n# PROJECT_CONFIG.*?\n(.*?)```", re.DOTALL
)

_cache = None


def load_project_config():
    global _cache
    if _cache is not None:
        return _cache

    text = _GUIDE_PATH.read_text(encoding="utf-8")
    match = _CONFIG_PATTERN.search(text)
    if not match:
        raise RuntimeError(
            "PROJECT_CONFIG YAML block not found in PROJECT_GUIDE.md"
        )

    _cache = yaml.safe_load(match.group(1))
    return _cache


def field_columns(config):
    """Return mapping of logical field names to database column names."""
    return {name: spec["column"] for name, spec in config["fields"].items()}
