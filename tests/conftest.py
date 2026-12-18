import pytest

from stitch import keys


@pytest.fixture(autouse=True)
def _no_real_keys(monkeypatch):
    """Tests never read the owner's real keys: only what a test sets in the environment."""
    monkeypatch.setattr(keys, "registry_value", lambda name: None)
