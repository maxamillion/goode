"""Secret management for goode sessions."""

import os
from pathlib import Path
from typing import Optional

import yaml

from goode.utils import ConfigError, run_podman


class SecretsManager:
    """Manages secrets for goose providers."""

    # Provider-specific required API key environment variables
    PROVIDER_KEYS = {
        "anthropic": ["ANTHROPIC_API_KEY"],
        "openai": ["OPENAI_API_KEY"],
        "google": ["GOOGLE_API_KEY"],
        "groq": ["GROQ_API_KEY"],
        "azure": ["AZURE_OPENAI_API_KEY", "AZURE_OPENAI_ENDPOINT"],
        "databricks": ["DATABRICKS_HOST", "DATABRICKS_TOKEN"],
        "bedrock": ["AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_REGION"],
    }

    def __init__(self, provider: str):
        """
        Initialize secrets manager.

        Args:
            provider: LLM provider name
        """
        self.provider = provider.lower()

    def get_required_keys(self) -> list[str]:
        """
        Get required environment variable names for the provider.

        Returns:
            List of required environment variable names
        """
        return self.PROVIDER_KEYS.get(self.provider, [])

    def load_secrets_from_env(self) -> dict[str, str]:
        """
        Load secrets from environment variables.

        Returns:
            Dictionary of secret keys and values
        """
        secrets = {}
        for key in self.get_required_keys():
            if value := os.getenv(key):
                secrets[key] = value
        return secrets

    def load_secrets_from_file(self, secrets_file: Path) -> dict[str, str]:
        """
        Load secrets from YAML file.

        Args:
            secrets_file: Path to secrets.yaml file

        Returns:
            Dictionary of secret keys and values
        """
        if not secrets_file.exists():
            return {}

        with open(secrets_file, "r") as f:
            data = yaml.safe_load(f) or {}

        # Support both flat structure and provider-nested structure
        if self.provider in data:
            return data[self.provider]

        # Fall back to flat structure
        return {k: v for k, v in data.items() if k in self.get_required_keys()}

    def save_secrets_to_file(self, secrets: dict[str, str], secrets_file: Path) -> None:
        """
        Save secrets to YAML file.

        Args:
            secrets: Dictionary of secret keys and values
            secrets_file: Path to secrets.yaml file
        """
        secrets_file.parent.mkdir(parents=True, exist_ok=True)

        # Load existing secrets
        existing = {}
        if secrets_file.exists():
            with open(secrets_file, "r") as f:
                existing = yaml.safe_load(f) or {}

        # Update with new secrets (provider-nested structure)
        if self.provider not in existing:
            existing[self.provider] = {}

        existing[self.provider].update(secrets)

        # Write back
        with open(secrets_file, "w") as f:
            yaml.safe_dump(existing, f, default_flow_style=False)

        # Secure the file
        secrets_file.chmod(0o600)

    def validate_secrets(self, secrets: dict[str, str]) -> bool:
        """
        Validate that all required secrets are present.

        Args:
            secrets: Dictionary of secret keys and values

        Returns:
            True if all required secrets are present
        """
        required_keys = self.get_required_keys()
        missing_keys = [key for key in required_keys if key not in secrets]

        if missing_keys:
            raise ConfigError(
                f"Missing required secrets for provider '{self.provider}': {', '.join(missing_keys)}"
            )

        return True

    def sync_secrets_to_volume(self, volume_name: str, secrets: dict[str, str]) -> None:
        """
        Sync secrets to a volume using a temporary container.

        Args:
            volume_name: Name of the secrets volume
            secrets: Dictionary of secrets to sync
        """
        # Create secrets.yaml content
        secrets_content = yaml.safe_dump(
            {self.provider: secrets},
            default_flow_style=False,
        )

        # Write to volume using temporary container
        run_podman(
            [
                "run",
                "--rm",
                "-v",
                f"{volume_name}:/secrets",
                "fedora:41-minimal",
                "bash",
                "-c",
                f"cat > /secrets/secrets.yaml << 'EOF'\n{secrets_content}\nEOF\n"
                "chmod 600 /secrets/secrets.yaml",
            ]
        )

    def get_env_vars_for_container(self, secrets: dict[str, str]) -> list[str]:
        """
        Get environment variable arguments for container creation.

        Args:
            secrets: Dictionary of secrets

        Returns:
            List of -e arguments for podman run/create
        """
        env_args = []

        # Provider-specific API keys
        for key, value in secrets.items():
            env_args.extend(["-e", f"{key}={value}"])

        # Goose configuration
        env_args.extend(
            [
                "-e",
                f"GOOSE_PROVIDER={self.provider}",
                "-e",
                "GOOSE_SECRETS_FILE=/home/goose/.secrets/secrets.yaml",
            ]
        )

        return env_args

    @staticmethod
    def create_default_secrets_file(secrets_file: Path) -> None:
        """
        Create a default secrets file template.

        Args:
            secrets_file: Path to secrets.yaml file
        """
        template = {
            "anthropic": {
                "ANTHROPIC_API_KEY": "your-api-key-here",
            },
            "openai": {
                "OPENAI_API_KEY": "your-api-key-here",
            },
            "google": {
                "GOOGLE_API_KEY": "your-api-key-here",
            },
        }

        secrets_file.parent.mkdir(parents=True, exist_ok=True)
        with open(secrets_file, "w") as f:
            yaml.safe_dump(template, f, default_flow_style=False)
        secrets_file.chmod(0o600)
