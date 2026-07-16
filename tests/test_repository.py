from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_release_identity() -> None:
    assert (ROOT / "VERSION").read_text(encoding="utf-8").strip() == "0.1.0"
    assert "MIT License" in (ROOT / "LICENSE").read_text(encoding="utf-8")


def test_repository_scaffold() -> None:
    assert (ROOT / "requirements-dev.txt").is_file()
    ignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
    for pattern in (".venv/", "__pycache__/", ".pytest_cache/", "dist/"):
        assert pattern in ignore
