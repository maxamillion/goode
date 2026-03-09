"""Command-line interface for goode."""

import sys
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from goode import __version__
from goode.config import SessionConfig, load_session_config, save_session_config
from goode.container import PodmanContainer
from goode.network import NetworkFilter
from goode.secrets import SecretsManager
from goode.utils import (
    check_podman_installed,
    create_table,
    get_podman_version,
    print_error,
    print_info,
    print_success,
    print_warning,
)
from goode.volume import VolumeManager

app = typer.Typer(
    name="goode",
    help="Podman runtime environment for the goose CLI AI agent",
    no_args_is_help=True,
)

console = Console()


def version_callback(value: bool) -> None:
    """Print version and exit."""
    if value:
        console.print(f"goode version {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        False,
        "--version",
        "-v",
        help="Show version and exit",
        callback=version_callback,
        is_eager=True,
    ),
) -> None:
    """Goode: Podman runtime environment for goose."""
    # Check podman installation
    if not check_podman_installed():
        print_error("Podman is not installed or not accessible")
        print_info("Please install podman: https://podman.io/getting-started/installation")
        raise typer.Exit(1)


@app.command()
def create(
    name: str = typer.Argument(..., help="Session name"),
    workspace: str = typer.Option(".", "--workspace", "-w", help="Workspace directory path"),
    provider: str = typer.Option("anthropic", "--provider", "-p", help="LLM provider"),
    model: Optional[str] = typer.Option(None, "--model", "-m", help="LLM model name"),
    config_file: Optional[Path] = typer.Option(
        None, "--config", "-c", help="Path to goode.json or devcontainer.json"
    ),
    no_filter: bool = typer.Option(False, "--no-filter", help="Disable network filtering"),
    git_sync: bool = typer.Option(True, "--git-sync/--no-git-sync", help="Enable git sync"),
) -> None:
    """Create a new goode session."""
    try:
        # Load configuration
        config = load_session_config(
            name=name,
            workspace=workspace,
            config_file=config_file,
            provider=provider,
            model=model,
        )

        # Override network filter if specified
        if no_filter:
            config.network.filter = False

        # Override git sync if specified
        config.git.sync = git_sync

        # Create container
        container = PodmanContainer(config)

        if container.exists():
            print_error(f"Session '{name}' already exists")
            print_info(f"Use 'goode start {name}' to start it or 'goode delete {name}' to remove it")
            raise typer.Exit(1)

        print_info(f"Creating session '{name}'...")

        # Create all resources
        container.create()

        # Save configuration
        config_dir = Path.home() / ".config" / "goode"
        config_dir.mkdir(parents=True, exist_ok=True)
        config_path = config_dir / f"{name}.json"
        save_session_config(config, config_path)

        print_success(f"Session '{name}' created successfully")
        print_info(f"Workspace: {config.workspace}")
        print_info(f"Provider: {config.goose.provider}")
        print_info(f"Model: {config.goose.model}")
        print_info(f"Network filtering: {'enabled' if config.network.filter else 'disabled'}")
        print_info(f"\nStart the session with: goode start {name}")

    except Exception as e:
        print_error(f"Failed to create session: {e}")
        raise typer.Exit(1)


@app.command()
def start(
    name: str = typer.Argument(..., help="Session name"),
    no_attach: bool = typer.Option(False, "--no-attach", help="Don't attach after starting"),
) -> None:
    """Start a goode session."""
    try:
        # Load saved configuration
        config_path = Path.home() / ".config" / "goode" / f"{name}.json"
        if not config_path.exists():
            print_error(f"Session '{name}' not found")
            print_info("Use 'goode list' to see available sessions")
            raise typer.Exit(1)

        config = load_session_config(name, config_file=config_path)
        container = PodmanContainer(config)

        if not container.exists():
            print_error(f"Container for session '{name}' does not exist")
            print_info(f"Recreate it with: goode create {name}")
            raise typer.Exit(1)

        if container.is_running():
            print_warning(f"Session '{name}' is already running")
            if not no_attach:
                print_info("Connecting to session...")
                container.attach()
            raise typer.Exit(0)

        print_info(f"Starting session '{name}'...")
        container.start(attach=not no_attach)

        if no_attach:
            print_success(f"Session '{name}' started")
            print_info(f"Connect with: goode connect {name}")

    except KeyboardInterrupt:
        print_info("\nDetached from session (session is still running)")
    except Exception as e:
        print_error(f"Failed to start session: {e}")
        raise typer.Exit(1)


@app.command()
def stop(
    name: str = typer.Argument(..., help="Session name"),
    timeout: int = typer.Option(10, "--timeout", "-t", help="Stop timeout in seconds"),
) -> None:
    """Stop a goode session."""
    try:
        # Load saved configuration
        config_path = Path.home() / ".config" / "goode" / f"{name}.json"
        if not config_path.exists():
            print_error(f"Session '{name}' not found")
            raise typer.Exit(1)

        config = load_session_config(name, config_file=config_path)
        container = PodmanContainer(config)

        if not container.is_running():
            print_warning(f"Session '{name}' is not running")
            raise typer.Exit(0)

        print_info(f"Stopping session '{name}'...")
        container.stop(timeout=timeout)
        print_success(f"Session '{name}' stopped")

    except Exception as e:
        print_error(f"Failed to stop session: {e}")
        raise typer.Exit(1)


@app.command()
def connect(
    name: str = typer.Argument(..., help="Session name"),
) -> None:
    """Connect to a running goode session."""
    try:
        # Load saved configuration
        config_path = Path.home() / ".config" / "goode" / f"{name}.json"
        if not config_path.exists():
            print_error(f"Session '{name}' not found")
            raise typer.Exit(1)

        config = load_session_config(name, config_file=config_path)
        container = PodmanContainer(config)

        if not container.is_running():
            print_error(f"Session '{name}' is not running")
            print_info(f"Start it with: goode start {name}")
            raise typer.Exit(1)

        print_info(f"Connecting to session '{name}'...")
        print_info("Press Ctrl+B then D to detach without stopping the session")
        container.attach()

    except KeyboardInterrupt:
        print_info("\nDetached from session (session is still running)")
    except Exception as e:
        print_error(f"Failed to connect to session: {e}")
        raise typer.Exit(1)


@app.command()
def delete(
    name: str = typer.Argument(..., help="Session name"),
    keep_volumes: bool = typer.Option(False, "--keep-volumes", help="Keep volumes"),
    force: bool = typer.Option(False, "--force", "-f", help="Force deletion without confirmation"),
) -> None:
    """Delete a goode session."""
    try:
        # Load saved configuration
        config_path = Path.home() / ".config" / "goode" / f"{name}.json"
        if not config_path.exists():
            print_error(f"Session '{name}' not found")
            raise typer.Exit(1)

        config = load_session_config(name, config_file=config_path)
        container = PodmanContainer(config)

        # Confirm deletion
        if not force:
            if keep_volumes:
                message = f"Delete session '{name}' (volumes will be kept)?"
            else:
                message = f"Delete session '{name}' and all its data?"

            if not typer.confirm(message):
                print_info("Deletion cancelled")
                raise typer.Exit(0)

        print_info(f"Deleting session '{name}'...")
        container.delete(remove_volumes=not keep_volumes)

        # Remove saved configuration
        config_path.unlink(missing_ok=True)

        print_success(f"Session '{name}' deleted")

    except Exception as e:
        print_error(f"Failed to delete session: {e}")
        raise typer.Exit(1)


@app.command(name="list")
def list_sessions() -> None:
    """List all goode sessions."""
    try:
        sessions = PodmanContainer.list_all_sessions()

        if not sessions:
            print_info("No goode sessions found")
            print_info("Create one with: goode create <name>")
            return

        table = create_table("Goode Sessions", ["Name", "Status", "Workspace"])

        for session in sessions:
            table.add_row(
                session["name"],
                session["status"],
                session["workspace"],
            )

        console.print(table)

    except Exception as e:
        print_error(f"Failed to list sessions: {e}")
        raise typer.Exit(1)


@app.command()
def status(
    name: str = typer.Argument(..., help="Session name"),
) -> None:
    """Show detailed status of a goode session."""
    try:
        # Load saved configuration
        config_path = Path.home() / ".config" / "goode" / f"{name}.json"
        if not config_path.exists():
            print_error(f"Session '{name}' not found")
            raise typer.Exit(1)

        config = load_session_config(name, config_file=config_path)
        container = PodmanContainer(config)
        volume_manager = VolumeManager(config)

        # Container status
        status_text = container.get_status()
        running = container.is_running()

        # Volume status
        volumes = volume_manager.list_session_volumes()

        # Build status panel
        status_lines = [
            f"[bold]Session:[/bold] {name}",
            f"[bold]Status:[/bold] {status_text}",
            f"[bold]Workspace:[/bold] {config.workspace}",
            f"[bold]Provider:[/bold] {config.goose.provider}",
            f"[bold]Model:[/bold] {config.goose.model}",
            f"[bold]Network Filtering:[/bold] {'enabled' if config.network.filter else 'disabled'}",
            f"[bold]Git Sync:[/bold] {'enabled' if config.git.sync else 'disabled'}",
            f"[bold]Volumes:[/bold] {len(volumes)}",
        ]

        console.print(
            Panel(
                "\n".join(status_lines),
                title=f"Session: {name}",
                border_style="green" if running else "yellow",
            )
        )

        # Show volumes
        if volumes:
            vol_table = create_table("Volumes", ["Name", "Type"])
            for vol in volumes:
                vol_name = vol.get("Name", "unknown")
                vol_labels = vol.get("Labels", {})
                vol_type = vol_labels.get("type", "unknown") if isinstance(vol_labels, dict) else "unknown"
                vol_table.add_row(vol_name, vol_type)
            console.print(vol_table)

    except Exception as e:
        print_error(f"Failed to get session status: {e}")
        raise typer.Exit(1)


@app.command()
def exec(
    name: str = typer.Argument(..., help="Session name"),
    command: list[str] = typer.Argument(..., help="Command to execute"),
) -> None:
    """Execute a command in a running session."""
    try:
        # Load saved configuration
        config_path = Path.home() / ".config" / "goode" / f"{name}.json"
        if not config_path.exists():
            print_error(f"Session '{name}' not found")
            raise typer.Exit(1)

        config = load_session_config(name, config_file=config_path)
        container = PodmanContainer(config)

        if not container.is_running():
            print_error(f"Session '{name}' is not running")
            raise typer.Exit(1)

        result = container.exec_command(command, capture_output=False)
        raise typer.Exit(result.returncode)

    except Exception as e:
        print_error(f"Failed to execute command: {e}")
        raise typer.Exit(1)


@app.command()
def info() -> None:
    """Show goode environment information."""
    try:
        podman_version = get_podman_version()

        info_lines = [
            f"[bold]Goode Version:[/bold] {__version__}",
            f"[bold]Podman Version:[/bold] {podman_version or 'not found'}",
        ]

        console.print(Panel("\n".join(info_lines), title="Goode Information", border_style="blue"))

        # Show network status
        networks = NetworkFilter.list_goode_networks()
        if networks:
            print_info(f"\nGoode networks: {len(networks)}")

    except Exception as e:
        print_error(f"Failed to get info: {e}")
        raise typer.Exit(1)


@app.command()
def init_secrets(
    output: Path = typer.Option(
        Path.home() / ".config" / "goode" / "secrets.yaml",
        "--output",
        "-o",
        help="Output path for secrets template",
    ),
) -> None:
    """Initialize a secrets.yaml template file."""
    try:
        if output.exists():
            if not typer.confirm(f"File {output} already exists. Overwrite?"):
                print_info("Operation cancelled")
                raise typer.Exit(0)

        SecretsManager.create_default_secrets_file(output)
        print_success(f"Created secrets template at {output}")
        print_info("Edit this file and add your API keys")
        print_warning("Make sure to keep this file secure (permissions: 600)")

    except Exception as e:
        print_error(f"Failed to create secrets file: {e}")
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
