"""Volume lifecycle management for goode sessions."""

import json
from typing import Optional

from goode.config import SessionConfig
from goode.utils import PodmanError, run_podman


class VolumeManager:
    """Manages Podman volumes for goode sessions."""

    def __init__(self, config: SessionConfig):
        """
        Initialize volume manager.

        Args:
            config: Session configuration
        """
        self.config = config

    def create_volumes(self) -> None:
        """Create all volumes for the session."""
        volumes = ["workspace", "config", "secrets"]

        for volume_type in volumes:
            volume_name = self.config.format_volume_name(volume_type)
            if not self.volume_exists(volume_name):
                self.create_volume(volume_name, volume_type)

    def create_volume(self, volume_name: str, volume_type: str) -> None:
        """
        Create a single volume.

        Args:
            volume_name: Name of the volume
            volume_type: Type of volume (workspace, config, secrets)
        """
        labels = [
            "app=goode",
            f"session={self.config.name}",
            f"type={volume_type}",
        ]

        args = ["volume", "create"]
        for label in labels:
            args.extend(["--label", label])
        args.append(volume_name)

        run_podman(args)

    def volume_exists(self, volume_name: str) -> bool:
        """
        Check if a volume exists.

        Args:
            volume_name: Name of the volume to check

        Returns:
            True if volume exists, False otherwise
        """
        result = run_podman(
            ["volume", "exists", volume_name],
            check=False,
        )
        return result.returncode == 0

    def delete_volumes(self) -> None:
        """Delete all volumes for the session."""
        volumes = ["workspace", "config", "secrets"]

        for volume_type in volumes:
            volume_name = self.config.format_volume_name(volume_type)
            if self.volume_exists(volume_name):
                self.delete_volume(volume_name)

    def delete_volume(self, volume_name: str) -> None:
        """
        Delete a single volume.

        Args:
            volume_name: Name of the volume to delete
        """
        run_podman(["volume", "rm", "-f", volume_name])

    def list_session_volumes(self) -> list[dict[str, str]]:
        """
        List all volumes for this session.

        Returns:
            List of volume information dictionaries
        """
        result = run_podman(
            [
                "volume",
                "ls",
                "--filter",
                f"label=session={self.config.name}",
                "--format",
                "json",
            ]
        )

        if not result.stdout.strip():
            return []

        return json.loads(result.stdout)

    def get_volume_mounts(self) -> list[str]:
        """
        Get volume mount arguments for container creation.

        Returns:
            List of mount arguments for podman run/create
        """
        mounts = []

        # Workspace volume
        workspace_vol = self.config.format_volume_name("workspace")
        mounts.extend(["-v", f"{workspace_vol}:/workspace"])

        # Config volume (read-only)
        config_vol = self.config.format_volume_name("config")
        mounts.extend(["-v", f"{config_vol}:/home/goose/.config/goose"])

        # Secrets volume (read-only, restrictive permissions)
        secrets_vol = self.config.format_volume_name("secrets")
        mounts.extend(["-v", f"{secrets_vol}:/home/goose/.secrets:ro"])

        return mounts

    @staticmethod
    def list_all_goode_volumes() -> list[dict[str, str]]:
        """
        List all goode volumes across all sessions.

        Returns:
            List of volume information dictionaries
        """
        result = run_podman(
            [
                "volume",
                "ls",
                "--filter",
                "label=app=goode",
                "--format",
                "json",
            ]
        )

        if not result.stdout.strip():
            return []

        return json.loads(result.stdout)

    def backup_volume(self, volume_type: str, backup_path: str) -> None:
        """
        Backup a volume to a tar archive.

        Args:
            volume_type: Type of volume (workspace, config, secrets)
            backup_path: Path to save backup tar file
        """
        volume_name = self.config.format_volume_name(volume_type)

        # Use a temporary container to tar the volume
        run_podman(
            [
                "run",
                "--rm",
                "-v",
                f"{volume_name}:/data",
                "-v",
                f"{backup_path}:/backup",
                "fedora:41-minimal",
                "tar",
                "czf",
                f"/backup/{volume_type}.tar.gz",
                "-C",
                "/data",
                ".",
            ]
        )

    def restore_volume(self, volume_type: str, backup_path: str) -> None:
        """
        Restore a volume from a tar archive.

        Args:
            volume_type: Type of volume (workspace, config, secrets)
            backup_path: Path to backup tar file
        """
        volume_name = self.config.format_volume_name(volume_type)

        # Ensure volume exists
        if not self.volume_exists(volume_name):
            self.create_volume(volume_name, volume_type)

        # Use a temporary container to extract the tar
        run_podman(
            [
                "run",
                "--rm",
                "-v",
                f"{volume_name}:/data",
                "-v",
                f"{backup_path}:/backup",
                "fedora:41-minimal",
                "tar",
                "xzf",
                f"/backup/{volume_type}.tar.gz",
                "-C",
                "/data",
            ]
        )
