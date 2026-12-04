"""Unit tests for Sentinel Hub helpers (no live network by default)."""

from __future__ import annotations

from pathlib import Path

import agroguard.satellite.sentinel_hub as sh


def test_load_dotenv_sets_missing_keys(tmp_path: Path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text("SH_CLIENT_ID=demo-id\nSH_CLIENT_SECRET=demo-secret\n", encoding="utf-8")
    monkeypatch.delenv("SH_CLIENT_ID", raising=False)
    monkeypatch.delenv("SH_CLIENT_SECRET", raising=False)
    sh.load_dotenv(env_file)
    assert sh.credentials() == ("demo-id", "demo-secret")


def test_credentials_missing_raises(monkeypatch, tmp_path: Path):
    monkeypatch.delenv("SH_CLIENT_ID", raising=False)
    monkeypatch.delenv("SH_CLIENT_SECRET", raising=False)
    empty = tmp_path / ".env"
    empty.write_text("# empty\n", encoding="utf-8")
    monkeypatch.setattr(sh, "REPO_ROOT", tmp_path)
    try:
        sh.credentials()
        assert False, "expected RuntimeError"
    except RuntimeError as exc:
        assert "SH_CLIENT_ID" in str(exc)
