import tomllib
from pathlib import Path

from mcp_interop_lab import __version__


def test_package_version_matches_project_metadata() -> None:
    project_root = Path(__file__).resolve().parents[1]
    metadata = tomllib.loads((project_root / "pyproject.toml").read_text(encoding="utf-8"))

    assert metadata["project"]["version"] == __version__ == "0.2.0"
