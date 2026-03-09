# UV Migration Guide

This guide helps you migrate from pip to uv for managing goode dependencies.

## Table of Contents

- [Why uv?](#why-uv)
- [Installation](#installation)
- [Quick Migration](#quick-migration)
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

### Developer Experience
- Simplified workflow (`uv sync` vs `python -m venv && pip install`)
- Built-in virtual environment management
- Clear, actionable error messages

### Best Practices
- Lock file ensures everyone uses the same dependency versions
- Aligns with modern Python packaging standards (PEP 517/518)
- Used by major projects (Ruff, Pydantic, FastAPI)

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

**Using pip:**
```bash
pip install uv
```

**Using pipx:**
```bash
pipx install uv
```

Verify installation:
```bash
uv --version
```

## Quick Migration

### For New Users

If you're starting fresh:

```bash
# Clone repository
git clone https://github.com/admiller/goode
cd goode

# Install everything (creates .venv automatically)
uv sync

# Activate virtual environment
source .venv/bin/activate  # Linux/macOS
.venv\Scripts\activate     # Windows

# Use goode
goode --version
```

### For Existing Users

If you've been using pip:

```bash
# Navigate to your goode directory
cd /path/to/goode

# Remove old virtual environment (optional but recommended)
rm -rf venv/ .venv/

# Install with uv (creates new .venv)
uv sync

# Activate the new virtual environment
source .venv/bin/activate  # Linux/macOS
.venv\Scripts\activate     # Windows

# Verify everything works
goode --version
goode info
```

## Command Reference

### pip → uv Translation

| Task | Old (pip) | New (uv) |
|------|-----------|----------|
| Install package | `pip install -e .` | `uv sync` or `uv pip install -e .` |
| Install with dev | `pip install -e ".[dev]"` | `uv sync --all-extras` |
| Update dependencies | `pip install --upgrade -e ".[dev]"` | `uv lock --upgrade && uv sync` |
| Create venv | `python -m venv .venv` | Automatic with `uv sync` |
| Activate venv | `source .venv/bin/activate` | Same (or use `uv run`) |
| Run command in venv | `python script.py` | `uv run python script.py` |

### Common uv Commands

#### Initial Setup
```bash
# Install all dependencies (creates .venv automatically)
uv sync

# Install only production dependencies
uv sync --no-dev

# Install with all extras (dev, test, etc.)
uv sync --all-extras
```

#### Development Workflow
```bash
# Update lock file with latest compatible versions
uv lock --upgrade

# Sync after updating lock file
uv sync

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

#### Python Version Management
```bash
# Install a specific Python version
uv python install 3.11

# List available Python versions
uv python list

# Use specific Python version for project
uv python pin 3.11
```

## Troubleshooting

### "No interpreter found for Python 3.11"

uv needs Python 3.11 available. Install it:

```bash
uv python install 3.11
```

Or use your system Python if it's 3.11+:
```bash
uv sync --python /usr/bin/python3.11
```

### "Package does not have an extra named 'all'"

This is a warning about typer's extras. It's safe to ignore - all dependencies are still installed correctly.

### Virtual Environment Not Activated

uv creates `.venv/` automatically. Activate it:

```bash
# Linux/macOS
source .venv/bin/activate

# Windows
.venv\Scripts\activate
```

Or use `uv run` to run commands without activation:
```bash
uv run goode --version
```

### Lock File Out of Sync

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

# Then run normally
uv sync
```

### Slow First Run

The first `uv sync` downloads and caches packages. Subsequent runs are much faster due to caching.

## FAQ

### Do I need to uninstall pip?

No! pip remains fully functional. uv and pip can coexist. The repository supports both:
- Recommended: `uv sync`
- Still works: `pip install -e .`

### What about my existing virtual environment?

uv creates its own `.venv/` directory. You can:
1. Delete your old venv: `rm -rf venv/`
2. Keep both (they don't conflict)

### Is the lock file required?

For applications like goode, **yes**. The `uv.lock` file ensures:
- Reproducible installations across all machines
- Same dependency versions for all developers
- Faster resolution (dependencies already resolved)

The lock file is committed to git (not in `.gitignore`).

### How do I update dependencies?

Update to latest compatible versions:

```bash
uv lock --upgrade
uv sync
```

Update a specific package:

```bash
uv add requests --upgrade
```

### Can I still use pip for other projects?

Absolutely! uv is project-specific. Other projects continue using pip normally.

### Does this change the container environment?

No. The Podman containers download goose binary directly at runtime. They don't use Python package managers.

### What about CI/CD?

When you set up CI/CD, use uv for faster builds:

```yaml
# GitHub Actions example
- name: Install uv
  uses: astral-sh/setup-uv@v3

- name: Install dependencies
  run: uv sync --all-extras

- name: Run tests
  run: uv run pytest
```

### Where is the virtual environment?

uv creates `.venv/` in the project root. It's in `.gitignore` so it won't be committed.

### How do I switch back to pip?

Simply use pip commands. The `pyproject.toml` works with both:

```bash
pip install -e .
pip install -e ".[dev]"
```

Both tools use the same `pyproject.toml` configuration.

## Additional Resources

- **uv Documentation**: https://docs.astral.sh/uv/
- **uv GitHub**: https://github.com/astral-sh/uv
- **goode README**: [README.md](README.md)
- **Quick Start**: [QUICKSTART.md](QUICKSTART.md)

## Migration Checklist

- [ ] Install uv: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- [ ] Remove old venv (optional): `rm -rf venv/ .venv/`
- [ ] Install dependencies: `uv sync --all-extras`
- [ ] Activate environment: `source .venv/bin/activate`
- [ ] Test installation: `goode --version`
- [ ] Run tests: `pytest`
- [ ] Update your workflow (Makefile, scripts, docs)

## Getting Help

If you encounter issues not covered here:

1. Check [Troubleshooting](#troubleshooting) section
2. Read the [uv documentation](https://docs.astral.sh/uv/)
3. Report issues at https://github.com/admiller/goode/issues

---

**Welcome to faster, more reliable Python dependency management!** 🚀
