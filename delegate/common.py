"""Shared settings for the delegation scripts. Secrets are read at run time and never printed."""
import os
import pathlib
import sys


def api_key():
    path = pathlib.Path(os.environ.get("DELEGATE_KEY_FILE") or pathlib.Path.home() / ".anthropic" / "delegate.env")
    if path.is_file():
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            if line.startswith("ANTHROPIC_API_KEY="):
                value = line.split("=", 1)[1].strip()
                if value:
                    return value
    sys.exit(f"API key not found: put a line ANTHROPIC_API_KEY=... in {path}")


def model(explicit=None):
    value = explicit or os.environ.get("DELEGATE_MODEL")
    if not value:
        sys.exit("No model: pass one explicitly or set DELEGATE_MODEL")
    return value
