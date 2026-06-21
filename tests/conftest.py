import pytest

from warden_agent import config as config_module
from warden_agent import storage as storage_module
from warden_agent import agent as agent_module


@pytest.fixture(autouse=True)
def isolated_config_dir(tmp_path, monkeypatch):
    """Redirect all config/history paths to a temp directory so tests
    never touch the real ~/.config/cli-ai-agent (or your real API key)."""
    config_dir = tmp_path / "cli-ai-agent-config"
    config_file = config_dir / "config.json"
    history_dir = config_dir / "history"

    monkeypatch.setattr(config_module, "CONFIG_DIR", config_dir)
    monkeypatch.setattr(config_module, "CONFIG_FILE", config_file)
    monkeypatch.setattr(config_module, "HISTORY_DIR", history_dir)
    monkeypatch.setattr(storage_module, "HISTORY_DIR", history_dir)
    monkeypatch.setattr(agent_module, "CONFIG_DIR", config_dir)

    yield config_dir
