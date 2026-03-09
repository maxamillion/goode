"""Common utilities for goode."""

import subprocess
from pathlib import Path
from typing import Any, Optional

from rich.console import Console
from rich.table import Table

console = Console()


class GoodeError(Exception):
    """Base exception for goode errors."""

    pass


class PodmanError(GoodeError):
    """Error running podman command."""

    pass


class ConfigError(GoodeError):
    """Configuration error."""

    pass


def run_podman(
    args: list[str],
    check: bool = True,
    capture_output: bool = True,
    text: bool = True,
    **kwargs: Any,
) -> subprocess.CompletedProcess:
    """
    Run a podman command.

    Args:
        args: Command arguments (without 'podman' prefix)
        check: Raise exception on non-zero exit
        capture_output: Capture stdout/stderr
        text: Return output as text
        **kwargs: Additional subprocess.run arguments

    Returns:
        CompletedProcess instance

    Raises:
        PodmanError: If command fails and check=True
    """
    cmd = ["podman"] + args

    try:
        result = subprocess.run(
            cmd,
            check=check,
            capture_output=capture_output,
            text=text,
            **kwargs,
        )
        return result
    except subprocess.CalledProcessError as e:
        raise PodmanError(f"Podman command failed: {' '.join(cmd)}\n{e.stderr}") from e
    except FileNotFoundError as e:
        raise PodmanError("Podman not found. Please install podman.") from e


def check_podman_installed() -> bool:
    """Check if podman is installed and accessible."""
    try:
        result = run_podman(["--version"], check=False)
        return result.returncode == 0
    except PodmanError:
        return False


def get_podman_version() -> Optional[str]:
    """Get podman version string."""
    try:
        result = run_podman(["--version"])
        return result.stdout.strip()
    except PodmanError:
        return None


def print_success(message: str) -> None:
    """Print success message."""
    console.print(f"[green]✓[/green] {message}")


def print_error(message: str) -> None:
    """Print error message."""
    console.print(f"[red]✗[/red] {message}", style="red")


def print_info(message: str) -> None:
    """Print info message."""
    console.print(f"[blue]ℹ[/blue] {message}")


def print_warning(message: str) -> None:
    """Print warning message."""
    console.print(f"[yellow]⚠[/yellow] {message}", style="yellow")


def create_table(title: str, columns: list[str]) -> Table:
    """Create a rich table with consistent styling."""
    table = Table(title=title, show_header=True, header_style="bold cyan")
    for column in columns:
        table.add_column(column)
    return table


def ensure_directory(path: Path) -> None:
    """Ensure directory exists, create if necessary."""
    path.mkdir(parents=True, exist_ok=True)


def get_container_name(session_name: str) -> str:
    """Get container name for session."""
    return f"goode-{session_name}"


def get_network_name() -> str:
    """Get network name for goode."""
    return "goode-network"


def get_proxy_container_name() -> str:
    """Get proxy container name."""
    return "goode-proxy"
