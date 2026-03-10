# UV Migration Guide

This guide covers installing and managing goode using uv.

## Table of Contents

- [Why uv?](#why-uv)
- [Installation](#installation)
- [End-User Installation](#end-user-installation)
- [Developer Setup](#developer-setup)
- [Command Reference](#command-reference)
- [Troubleshooting](#troubleshooting)
- [FAQ](#faq)

## Why uv?

**uv** is a modern Python package manager written in Rust that offers significant advantages over pip:

### Performance
- **10-100x faster** installations compared to pip
- Parallel dependency resolution and downloads
- Efficient caching system

### Reliability
- Better dependency resolution algorithm
- Reproducible builds via `uv.lock` file
- Automatic Python version management

### Tool Installation
- `uv tool install` provides isolated, globally accessible CLI tools
- No virtual environment activation needed for end users
- Similar to `pipx` but faster and integrated with the uv ecosystem

## Installation

### Install uv

**Linux/macOS:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Windows (PowerShell):**
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Verify installation:
```bash
uv --version
```

## End-User Installation

For users who just want the `goode` CLI tool:

### Install from GitHub (no clone needed)

```bash
uv tool install git+https://github.com/admiller/goode
```

This installs `goode` into an isolated environment and adds it to your PATH globally. No virtual environment activation is needed.

### Install from a local clone

```bash
git clone https://github.com/admiller/goode
cd goode
uv tool install .
```

### Verify and use

```bash
# Works anywhere - no activation needed
goode --version
goode info
goode create my-project --workspace ~/code/my-project
```

### Update

```bash
uv tool upgrade goode
```

### Uninstall

```bash
uv tool uninstall goode
```

## Developer Setup

For contributors who need dev dependencies (pytest, ruff, mypy):

```bash
# Clone repository
git clone https://github.com/admiller/goode
cd goode

# Install all dependencies including dev extras
uv sync --all-extras

# Run commands via uv run (no activation needed)
uv run goode --version
uv run pytest
uv run ruff check src/
uv run mypy src/

# Or activate the virtual environment
source .venv/bin/activate  # Linux/macOS
.venv\Scripts\activate     # Windows
```

## Command Reference

### pip -> uv Translation

| Task | Old (pip) | New (uv) |
|------|-----------|----------|
| Install goode (user) | `pip install git+https://...` | `uv tool install git+https://...` |
| Install goode (dev) | `pip install -e ".[dev]"` | `uv sync --all-extras` |
| Uninstall | `pip uninstall goode` | `uv tool uninstall goode` |
| Update | `pip install --upgrade ...` | `uv tool upgrade goode` |
| Update deps (dev) | `pip install --upgrade -e ".[dev]"` | `uv lock --upgrade && uv sync` |
| Run command in venv | `python script.py` | `uv run python script.py` |

### Common uv Commands

#### End-User Workflow
```bash
# Install goode globally
uv tool install git+https://github.com/admiller/goode

# Update to latest version
uv tool upgrade goode

# List installed tools
uv tool list

# Uninstall
uv tool uninstall goode
```

#### Development Workflow
```bash
# Install with all extras (creates .venv automatically)
uv sync --all-extras

# Update lock file with latest compatible versions
uv lock --upgrade

# Sync after updating lock file
uv sync --all-extras

# Run commands without activating venv
uv run goode --version
uv run pytest
uv run ruff check src/
```

#### Dependency Management
```bash
# Add a new dependency
uv add requests

# Add a dev dependency
uv add --dev pytest

# Remove a dependency
uv remove requests

# Show dependency tree
uv tree
```

## Troubleshooting

### "No interpreter found for Python 3.11"

uv needs Python 3.11 available. Install it:

```bash
uv python install 3.11
```

### goode command not found after `uv tool install`

Ensure uv's tool bin directory is on your PATH:

```bash
# Add to your shell profile (~/.bashrc, ~/.zshrc, etc.)
export PATH="$HOME/.local/bin:$PATH"
```

Then restart your shell or run `source ~/.bashrc`.

### "Package does not have an extra named 'all'"

This is a warning about typer's extras. It's safe to ignore - all dependencies are still installed correctly.

### Lock File Out of Sync (developers)

If you see "lock file is out of sync", regenerate it:

```bash
uv lock
uv sync
```

### Permission Errors

On Linux/macOS, if you get permission errors:

```bash
# Don't use sudo with uv
# Instead, ensure uv is in your PATH
export PATH="$HOME/.local/bin:$PATH"
```

## FAQ

### What's the difference between `uv tool install` and `uv sync`?

- **`uv tool install`** — For end users. Installs goode into an isolated environment and makes the `goode` command globally available. No virtual environment activation needed.
- **`uv sync`** — For developers. Creates a local `.venv/` with all dependencies (including dev tools like pytest and ruff). Used for development and testing.

### Why not `uvx`?

`uvx` runs tools ephemerally (downloads, runs, discards). Since goode is a persistent CLI tool used repeatedly for session management, `uv tool install` is the right choice. Use `uvx` for one-off tools like `uvx ruff check .`.

### Do I need to clone the repo to install?

No! End users can install directly:
```bash
uv tool install git+https://github.com/admiller/goode
```

Cloning is only needed for development.

### Do I need to activate a virtual environment?

- **End users** (`uv tool install`): No. The `goode` command is added to PATH globally.
- **Developers** (`uv sync`): Either activate `.venv` or prefix commands with `uv run`.

### Is the lock file still needed?

Yes, for the developer workflow. `uv.lock` ensures reproducible dev environments. It's not used by `uv tool install` (which resolves dependencies fresh).

### Does this change the container environment?

No. The Podman containers download goose binary directly at runtime. They don't use Python package managers.

### What about CI/CD?

Use uv for faster builds:

```yaml
# GitHub Actions example
- name: Install uv
  uses: astral-sh/setup-uv@v3

- name: Install dependencies
  run: uv sync --all-extras

- name: Run tests
  run: uv run pytest
```

### Can I still use pip?

Yes. The `pyproject.toml` works with both:

```bash
pip install git+https://github.com/admiller/goode
pip install -e ".[dev]"  # for development
```

## Migration Checklist

### For end users (from pip)
- [ ] Install uv: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- [ ] Install goode: `uv tool install git+https://github.com/admiller/goode`
- [ ] Verify: `goode --version`
- [ ] Remove old venv (if any): `rm -rf venv/ .venv/`

### For developers (from pip)
- [ ] Install uv: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- [ ] Navigate to repo: `cd /path/to/goode`
- [ ] Remove old venv: `rm -rf venv/ .venv/`
- [ ] Install: `uv sync --all-extras`
- [ ] Test: `uv run pytest`

## Additional Resources

- **uv Documentation**: https://docs.astral.sh/uv/
- **uv GitHub**: https://github.com/astral-sh/uv
- **goode README**: [README.md](README.md)
- **Quick Start**: [QUICKSTART.md](QUICKSTART.md)
