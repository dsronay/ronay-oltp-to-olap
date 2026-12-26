"""Unit tests for Task 1 project foundation."""

from __future__ import annotations

from pathlib import Path

from ingestion.config import get_project_root, load_settings
from scripts.check_env import run_check


def test_project_root_contains_pyproject() -> None:
    root = get_project_root()
    assert (root / "pyproject.toml").is_file()


def test_load_settings_defaults(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.delenv("POSTGRES_HOST", raising=False)
    monkeypatch.delenv("POSTGRES_PORT", raising=False)
    monkeypatch.delenv("POSTGRES_DB", raising=False)
    monkeypatch.delenv("POSTGRES_USER", raising=False)
    monkeypatch.delenv("POSTGRES_PASSWORD", raising=False)

    empty_env = tmp_path / ".env"
    empty_env.write_text("", encoding="utf-8")

    settings = load_settings(env_file=empty_env)
    assert settings.postgres_host == "localhost"
    assert settings.postgres_port == 5432
    assert settings.postgres_db == "olist_source"
    assert "***" in settings.postgres_safe_summary
    assert settings.postgres_password not in settings.postgres_safe_summary


def test_check_env_passes() -> None:
    assert run_check() == 0
