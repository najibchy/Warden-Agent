from warden_agent.config import load_config, save_config, DEFAULT_CONFIG


def test_load_config_creates_default(isolated_config_dir):
    config = load_config()
    assert config["model"] == DEFAULT_CONFIG["model"]
    assert (isolated_config_dir / "config.json").exists()


def test_save_and_load_config():
    save_config({"model": "custom-model"})
    config = load_config()
    assert config["model"] == "custom-model"
