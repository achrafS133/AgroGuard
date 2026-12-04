"""Copernicus Data Space / Sentinel Hub OAuth helpers.

Reads SH_CLIENT_ID and SH_CLIENT_SECRET from the environment (or a local .env).
Never logs secrets.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, Optional

import requests

TOKEN_URL = (
    "https://identity.dataspace.copernicus.eu/auth/realms/CDSE"
    "/protocol/openid-connect/token"
)
REPO_ROOT = Path(__file__).resolve().parents[2]


def load_dotenv(path: Optional[Path] = None) -> None:
    """Load KEY=VALUE lines from .env into os.environ (no overwrite)."""
    env_path = path or (REPO_ROOT / ".env")
    if not env_path.is_file():
        return
    for raw in env_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def credentials() -> tuple[str, str]:
    load_dotenv()
    client_id = os.environ.get("SH_CLIENT_ID", "").strip()
    client_secret = os.environ.get("SH_CLIENT_SECRET", "").strip()
    if not client_id or not client_secret:
        raise RuntimeError(
            "Missing SH_CLIENT_ID / SH_CLIENT_SECRET. "
            "Copy .env.example to .env and fill your OAuth client values."
        )
    return client_id, client_secret


def fetch_access_token(timeout: float = 30.0) -> Dict[str, Any]:
    """Exchange client credentials for a CDSE access token."""
    client_id, client_secret = credentials()
    response = requests.post(
        TOKEN_URL,
        data={
            "grant_type": "client_credentials",
            "client_id": client_id,
            "client_secret": client_secret,
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        timeout=timeout,
    )
    response.raise_for_status()
    payload = response.json()
    if "access_token" not in payload:
        raise RuntimeError("Token response missing access_token")
    return payload


def main() -> None:
    token = fetch_access_token()
    expires = token.get("expires_in", "?")
    token_type = token.get("token_type", "Bearer")
    # Never print the token itself.
    print(f"OK — {token_type} token acquired (expires_in={expires}s)")


if __name__ == "__main__":
    main()
