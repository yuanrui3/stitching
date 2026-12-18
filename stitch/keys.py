"""API keys, read at call time and never printed, logged or stored.

The owner sets keys with `setx` in their own terminal. That writes the user-level
environment (HKCU\\Environment) but does not reach processes that were already running,
which keep the value they started with. So on Windows the user-level value comes first
and the process environment is the fallback; elsewhere only the process environment
is read.
"""
from __future__ import annotations

import os
import sys


def registry_value(name: str) -> str | None:
    """The user-level value `setx` wrote, or None (also None off Windows)."""
    if sys.platform != "win32":
        return None
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as h:
            value, _ = winreg.QueryValueEx(h, name)
    except OSError:
        return None
    return value or None


def read_key(name: str) -> str:
    key = registry_value(name) or os.environ.get(name)
    if not key:
        raise SystemExit(f"{name} is not set in the environment.")
    return key
