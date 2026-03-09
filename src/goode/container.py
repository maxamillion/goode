"""Container lifecycle management for goode sessions."""

import json
import subprocess
import time
from typing import Any, Optional

from goode.config import SessionConfig
from goode.network import NetworkFilter
from goode.secrets import SecretsManager
from goode.utils import get_container_name, get_network_name, run_podman
from goode.volume import VolumeManager


class PodmanContainer:
    """Manages Podman container lifecycle for goode sessions."""

    def __init__(self, config: SessionConfig):
        """
        Initialize container manager.

        Args:
            config: Session configuration
        """
        self.config = config
        self.container_name = get_container_name(config.name)
        self.volume_manager = VolumeManager(config)
        self.secrets_manager = SecretsManager(config.goose.provider)
        self.network_filter = NetworkFilter(
            enabled=config.network.filter,
            custom_domains=config.network.allow_domains,
        )

    def create(self) -> None:
        """Create the container and all supporting resources."""
        # Ensure image exists
        self.ensure_image()

        # Create volumes
        self.volume_manager.create_volumes()

        # Setup secrets
        secrets = self.secrets_manager.load_secrets_from_env()
        self.secrets_manager.validate_secrets(secrets)

        secrets_volume = self.config.format_volume_name("secrets")
        self.secrets_manager.sync_secrets_to_volume(secrets_volume, secrets)

        # Setup network and proxy if enabled
        if self.config.network.filter:
            self.network_filter.ensure_network()
            self.network_filter.start_proxy(self.config.goose.provider)

        # Create container
        self.create_container(secrets)

    def create_container(self, secrets: dict[str, str]) -> None:
        """
        Create the Podman container.

        Args:
            secrets: Dictionary of secrets for environment variables
        """
        args = [
            "create",
            "--name",
            self.container_name,
            "--label",
            "app=goode",
            "--label",
            f"session={self.config.name}",
            "--label",
            f"workspace={self.config.workspace}",
            "--hostname",
            self.config.name,
        ]

        # Add volume mounts
        args.extend(self.volume_manager.get_volume_mounts())

        # Add network
        if self.config.network.filter:
            args.extend(["--network", get_network_name()])
            args.extend(self.network_filter.get_proxy_env_vars())

        # Add environment variables
        args.extend(self.secrets_manager.get_env_vars_for_container(secrets))
        args.extend(["-e", f"GOOSE_MODEL={self.config.goose.model}"])

        # Add custom goose env vars
        for key, value in self.config.goose.env_vars.items():
            args.extend(["-e", f"{key}={value}"])

        # Add git configuration if provided
        if self.config.git.user_name:
            args.extend(["-e", f"GIT_USER_NAME={self.config.git.user_name}"])
        if self.config.git.user_email:
            args.extend(["-e", f"GIT_USER_EMAIL={self.config.git.user_email}"])

        # Interactive TTY for tmux
        args.extend(["-it"])

        # Image
        args.append(self.config.image)

        run_podman(args)

    def start(self, attach: bool = True) -> None:
        """
        Start the container.

        Args:
            attach: Whether to attach to the container after starting
        """
        if not self.exists():
            raise ValueError(f"Container {self.container_name} does not exist")

        # Start container
        run_podman(["start", self.container_name])

        # Wait for container to be ready
        self.wait_for_ready()

        # Attach if requested
        if attach:
            self.attach()

    def stop(self, timeout: int = 10) -> None:
        """
        Stop the container.

        Args:
            timeout: Timeout in seconds before forcing stop
        """
        if not self.exists():
            return

        run_podman(["stop", "-t", str(timeout), self.container_name])

    def delete(self, remove_volumes: bool = True) -> None:
        """
        Delete the container and optionally its volumes.

        Args:
            remove_volumes: Whether to remove associated volumes
        """
        # Stop and remove container
        if self.exists():
            run_podman(["rm", "-f", self.container_name])

        # Remove volumes if requested
        if remove_volumes:
            self.volume_manager.delete_volumes()

        # Stop proxy if no other sessions are using it
        if self.config.network.filter:
            if not self.other_sessions_exist():
                self.network_filter.stop_proxy()

    def attach(self) -> None:
        """Attach to the running container's tmux session."""
        if not self.is_running():
            raise ValueError(f"Container {self.container_name} is not running")

        # Use exec -it to attach to tmux
        # This will block until user detaches
        run_podman(
            [
                "exec",
                "-it",
                self.container_name,
                "tmux",
                "attach-session",
                "-t",
                "goose",
            ],
            capture_output=False,
        )

    def exec_command(self, command: list[str], capture_output: bool = True) -> subprocess.CompletedProcess:
        """
        Execute a command in the running container.

        Args:
            command: Command to execute
            capture_output: Whether to capture output

        Returns:
            Command result
        """
        args = ["exec"]
        if not capture_output:
            args.append("-it")
        args.append(self.container_name)
        args.extend(command)

        return run_podman(args, capture_output=capture_output)

    def exists(self) -> bool:
        """
        Check if container exists.

        Returns:
            True if container exists
        """
        result = run_podman(
            ["ps", "-a", "--filter", f"name=^{self.container_name}$", "--format", "{{.Names}}"],
            check=False,
        )
        return bool(result.stdout.strip())

    def is_running(self) -> bool:
        """
        Check if container is running.

        Returns:
            True if container is running
        """
        result = run_podman(
            [
                "ps",
                "--filter",
                f"name=^{self.container_name}$",
                "--filter",
                "status=running",
                "--format",
                "{{.Names}}",
            ],
            check=False,
        )
        return bool(result.stdout.strip())

    def get_status(self) -> str:
        """
        Get container status.

        Returns:
            Status string (running, exited, created, etc.)
        """
        result = run_podman(
            ["ps", "-a", "--filter", f"name=^{self.container_name}$", "--format", "{{.Status}}"],
            check=False,
        )
        return result.stdout.strip() or "not found"

    def wait_for_ready(self, timeout: int = 30) -> None:
        """
        Wait for container to be ready.

        Args:
            timeout: Maximum time to wait in seconds
        """
        start_time = time.time()
        while time.time() - start_time < timeout:
            if self.is_running():
                # Give it a moment to fully initialize
                time.sleep(1)
                return
            time.sleep(0.5)

        raise TimeoutError(f"Container {self.container_name} did not become ready in time")

    def ensure_image(self) -> None:
        """Ensure the container image exists, build if necessary."""
        # Check if image exists
        result = run_podman(
            ["images", "-q", self.config.image],
            check=False,
        )

        if not result.stdout.strip():
            # Image doesn't exist, need to build it
            self.build_image()

    def build_image(self) -> None:
        """Build the container image from Containerfile."""
        from pathlib import Path

        # Find Containerfile
        containerfile = Path(__file__).parent.parent.parent / "containers" / "Containerfile"

        if not containerfile.exists():
            raise FileNotFoundError(f"Containerfile not found at {containerfile}")

        # Build image
        run_podman(
            [
                "build",
                "-t",
                self.config.image,
                "-f",
                str(containerfile),
                str(containerfile.parent),
            ]
        )

    def other_sessions_exist(self) -> bool:
        """
        Check if other goode sessions exist.

        Returns:
            True if other sessions exist
        """
        result = run_podman(
            [
                "ps",
                "-a",
                "--filter",
                "label=app=goode",
                "--format",
                "{{.Names}}",
            ]
        )

        containers = [name.strip() for name in result.stdout.split("\n") if name.strip()]
        # Filter out this container
        other_containers = [c for c in containers if c != self.container_name]

        return len(other_containers) > 0

    @staticmethod
    def list_all_sessions() -> list[dict[str, str]]:
        """
        List all goode sessions.

        Returns:
            List of session information dictionaries
        """
        result = run_podman(
            [
                "ps",
                "-a",
                "--filter",
                "label=app=goode",
                "--format",
                "json",
            ]
        )

        if not result.stdout.strip():
            return []

        containers = json.loads(result.stdout)

        sessions = []
        for container in containers:
            # Extract session info from labels
            labels = container.get("Labels", {})
            if isinstance(labels, str):
                # Parse labels string format "key=value,key=value"
                labels_dict = {}
                for label in labels.split(","):
                    if "=" in label:
                        k, v = label.split("=", 1)
                        labels_dict[k] = v
                labels = labels_dict

            session_name = labels.get("session", "unknown")
            workspace = labels.get("workspace", "")

            sessions.append(
                {
                    "name": session_name,
                    "container": container["Names"][0] if container.get("Names") else "unknown",
                    "status": container.get("State", "unknown"),
                    "workspace": workspace,
                }
            )

        return sessions
