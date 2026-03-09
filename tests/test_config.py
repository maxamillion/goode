"""Tests for configuration management."""

import json
import tempfile
from pathlib import Path

import pytest

from goode.config import (
    GooseConfig,
    SessionConfig,
    load_devcontainer_config,
    load_goode_config,
    load_session_config,
)


def test_goose_config_defaults():
    """Test GooseConfig default values."""
    config = GooseConfig()
    assert config.version == "latest"
    assert config.provider == "anthropic"
    assert config.model == "claude-sonnet-4"
    assert config.env_vars == {}


def test_session_config_defaults():
    """Test SessionConfig default values."""
    config = SessionConfig(name="test")
    assert config.name == "test"
    assert config.workspace == str(Path(".").resolve())
    assert config.goose.provider == "anthropic"
    assert config.network.filter is True
    assert config.git.sync is True


def test_load_goode_config():
    """Test loading goode.json configuration."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        config_data = {
            "name": "test-project",
            "workspace": "/tmp/test",
            "goose": {
                "provider": "openai",
                "model": "gpt-4",
            },
        }
        json.dump(config_data, f)
        config_path = Path(f.name)

    try:
        config = load_goode_config(config_path)
        assert config["name"] == "test-project"
        assert config["workspace"] == "/tmp/test"
        assert config["goose"]["provider"] == "openai"
    finally:
        config_path.unlink()


def test_load_devcontainer_config():
    """Test loading devcontainer.json configuration."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        config_data = {
            "name": "dev-container",
            "customizations": {
                "goode": {
                    "goose": {
                        "provider": "google",
                        "model": "gemini-pro",
                    }
                }
            },
        }
        json.dump(config_data, f)
        config_path = Path(f.name)

    try:
        config = load_devcontainer_config(config_path)
        assert config["name"] == "dev-container"
        assert config["goose"]["provider"] == "google"
    finally:
        config_path.unlink()


def test_format_volume_name():
    """Test volume name formatting."""
    config = SessionConfig(name="my-session")
    assert config.format_volume_name("workspace") == "goode-my-session-workspace"
    assert config.format_volume_name("config") == "goode-my-session-config"
    assert config.format_volume_name("secrets") == "goode-my-session-secrets"


def test_workspace_absolute_path():
    """Test workspace path is converted to absolute."""
    config = SessionConfig(name="test", workspace=".")
    assert Path(config.workspace).is_absolute()
