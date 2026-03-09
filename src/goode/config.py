"""Configuration management for goode sessions."""

import json
import os
from pathlib import Path
from typing import Any, Optional

import yaml
from pydantic import BaseModel, Field, field_validator


class GooseConfig(BaseModel):
    """Goose-specific configuration."""

    version: str = "latest"
    provider: str = "anthropic"
    model: str = "claude-sonnet-4"
    env_vars: dict[str, str] = Field(default_factory=dict)


class NetworkConfig(BaseModel):
    """Network filtering configuration."""

    filter: bool = True
    allow_domains: list[str] = Field(
        default_factory=lambda: [
            "*.anthropic.com",
            "*.openai.com",
            "*.googleapis.com",
            "api.groq.com",
            "github.com",
            "*.github.com",
            "pypi.org",
            "*.pypi.org",
            "crates.io",
            "*.crates.io",
            "npmjs.com",
            "*.npmjs.com",
            "docs.rs",
            "developer.mozilla.org",
        ]
    )


class GitConfig(BaseModel):
    """Git synchronization configuration."""

    sync: bool = True
    user_name: Optional[str] = None
    user_email: Optional[str] = None


class VolumeConfig(BaseModel):
    """Volume configuration."""

    workspace: str = "goode-{name}-workspace"
    config: str = "goode-{name}-config"
    secrets: str = "goode-{name}-secrets"


class SessionConfig(BaseModel):
    """Complete session configuration."""

    name: str
    workspace: str = "."
    goose: GooseConfig = Field(default_factory=GooseConfig)
    network: NetworkConfig = Field(default_factory=NetworkConfig)
    git: GitConfig = Field(default_factory=GitConfig)
    volumes: VolumeConfig = Field(default_factory=VolumeConfig)
    image: str = "goode:latest"

    @field_validator("workspace")
    @classmethod
    def validate_workspace(cls, v: str) -> str:
        """Ensure workspace is an absolute path."""
        return str(Path(v).resolve())

    def format_volume_name(self, volume_type: str) -> str:
        """Format volume name with session name."""
        volume_attr = getattr(self.volumes, volume_type)
        return volume_attr.format(name=self.name)


def load_goode_config(config_path: Path) -> dict[str, Any]:
    """Load configuration from goode.json file."""
    if not config_path.exists():
        return {}

    with open(config_path, "r") as f:
        return json.load(f)


def load_devcontainer_config(config_path: Path) -> dict[str, Any]:
    """Load configuration from .devcontainer.json file."""
    if not config_path.exists():
        return {}

    with open(config_path, "r") as f:
        data = json.load(f)

    # Transform devcontainer format to goode format
    goode_config: dict[str, Any] = {}

    if "name" in data:
        goode_config["name"] = data["name"]

    # Map customizations.goode to our config structure
    if "customizations" in data and "goode" in data["customizations"]:
        goode_settings = data["customizations"]["goode"]
        goode_config.update(goode_settings)

    return goode_config


def merge_env_vars(config: dict[str, Any]) -> dict[str, Any]:
    """Merge environment variables into configuration."""
    # GOOSE_PROVIDER
    if provider := os.getenv("GOOSE_PROVIDER"):
        config.setdefault("goose", {})["provider"] = provider

    # GOOSE_MODEL
    if model := os.getenv("GOOSE_MODEL"):
        config.setdefault("goose", {})["model"] = model

    # Network filtering
    if filter_env := os.getenv("GOODE_NETWORK_FILTER"):
        config.setdefault("network", {})["filter"] = filter_env.lower() in ("true", "1", "yes")

    # Allow domains (comma-separated)
    if domains := os.getenv("GOODE_ALLOW_DOMAINS"):
        config.setdefault("network", {})["allow_domains"] = [
            d.strip() for d in domains.split(",")
        ]

    # Git sync
    if sync_env := os.getenv("GOODE_GIT_SYNC"):
        config.setdefault("git", {})["sync"] = sync_env.lower() in ("true", "1", "yes")

    return config


def load_session_config(
    name: str,
    workspace: Optional[str] = None,
    config_file: Optional[Path] = None,
    **overrides: Any,
) -> SessionConfig:
    """
    Load session configuration from multiple sources with precedence:
    1. CLI arguments (overrides)
    2. Environment variables
    3. Configuration file (goode.json or .devcontainer.json)
    4. Defaults
    """
    config_data: dict[str, Any] = {"name": name}

    # Load from file if provided or search in workspace
    if config_file:
        if config_file.name == "goode.json":
            config_data.update(load_goode_config(config_file))
        elif config_file.name.endswith(".devcontainer.json"):
            config_data.update(load_devcontainer_config(config_file))
    elif workspace:
        workspace_path = Path(workspace).resolve()
        # Try goode.json first
        goode_json = workspace_path / "goode.json"
        if goode_json.exists():
            config_data.update(load_goode_config(goode_json))
        else:
            # Try .devcontainer/devcontainer.json
            devcontainer_json = workspace_path / ".devcontainer" / "devcontainer.json"
            if devcontainer_json.exists():
                config_data.update(load_devcontainer_config(devcontainer_json))

    # Merge environment variables
    config_data = merge_env_vars(config_data)

    # Set workspace if provided
    if workspace:
        config_data["workspace"] = workspace

    # Apply CLI overrides
    config_data.update({k: v for k, v in overrides.items() if v is not None})

    return SessionConfig(**config_data)


def save_session_config(config: SessionConfig, config_path: Path) -> None:
    """Save session configuration to goode.json file."""
    config_path.parent.mkdir(parents=True, exist_ok=True)

    config_dict = config.model_dump(exclude={"volumes"})
    with open(config_path, "w") as f:
        json.dump(config_dict, f, indent=2)
