# Goode

**Goode** is a Podman-focused runtime environment for the [goose](https://github.com/block/goose) CLI AI agent. It provides isolated, persistent development sessions with network filtering, credential management, and git synchronization.

## Features

- 🔒 **Isolated Execution**: Run goose in containerized environments with network filtering
- 💾 **Persistent Sessions**: Development state survives container restarts via volumes
- 🔑 **Secure Credentials**: File-based secret management for multiple LLM providers
- 🔄 **Git Sync**: Bidirectional synchronization between host and container workspace
- 🌐 **Network Filtering**: Squid proxy with domain allowlisting for security
- 🎯 **Multi-Provider**: Supports 25+ LLM providers (Anthropic, OpenAI, Google, etc.)

## Why Goode?

Goode is a port of [paude](https://github.com/bbrowning/paude) adapted for goose:

- **Model-Agnostic**: Works with any LLM provider, not just Claude
- **Podman-Only**: Streamlined for Podman (55% less code than paude)
- **Modern Base**: Built on Fedora 41 minimal
- **Runtime Installation**: Flexible goose version management

## Requirements

- Python 3.11+
- Podman 4.9+
- Git 2.40+ (for git sync)

## Installation

### Recommended: Using uv tool install

```bash
# Install uv (if not already installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install goode globally (no clone needed)
uv tool install git+https://github.com/admiller/goode

# Verify installation
goode --version
goode info
```

### From source

```bash
git clone https://github.com/admiller/goode
cd goode

# Install as a global tool
uv tool install .

# Or install in editable mode (for development/testing)
uv tool install -e .

# Verify installation
goode --version
goode info
```

### Alternative: Using pip or pipx

```bash
# Using pipx (recommended pip alternative)
pipx install git+https://github.com/admiller/goode

# Using pip
pip install git+https://github.com/admiller/goode

# Or from a local clone
git clone https://github.com/admiller/goode
cd goode
pip install .
```

> **Note**: We recommend `uv tool install` for isolated, globally accessible installations. See [UV_MIGRATION.md](UV_MIGRATION.md) for details.

## Quick Start

### 1. Initialize Secrets

Create a secrets file with your API keys:

```bash
goode init-secrets
# Edit ~/.config/goode/secrets.yaml and add your API keys
```

Example secrets.yaml:

```yaml
anthropic:
  ANTHROPIC_API_KEY: sk-ant-...

openai:
  OPENAI_API_KEY: sk-...

google:
  GOOGLE_API_KEY: AI...
```

### 2. Create a Session

```bash
# Create a new session
goode create my-project --workspace ~/code/my-project --provider anthropic

# Or with custom model
goode create my-project -w ~/code/my-project -p openai -m gpt-4
```

### 3. Start the Session

```bash
# Start and connect to the session
goode start my-project

# Inside the container, you'll be in a tmux session
# Run goose to start the AI assistant
goose
```

### 4. Detach and Reconnect

```bash
# Detach from tmux: Ctrl+B then D
# The session keeps running

# Reconnect anytime
goode connect my-project

# Stop the session
goode stop my-project

# Delete the session (with confirmation)
goode delete my-project
```

## Configuration

Goode supports two configuration file formats:

### goode.json

```json
{
  "name": "my-project",
  "workspace": ".",
  "goose": {
    "version": "latest",
    "provider": "anthropic",
    "model": "claude-sonnet-4"
  },
  "network": {
    "filter": true,
    "allow_domains": [
      "*.anthropic.com",
      "github.com",
      "pypi.org"
    ]
  },
  "git": {
    "sync": true,
    "user_name": "Your Name",
    "user_email": "your.email@example.com"
  }
}
```

### .devcontainer/devcontainer.json

```json
{
  "name": "my-project",
  "customizations": {
    "goode": {
      "goose": {
        "provider": "openai",
        "model": "gpt-4"
      },
      "network": {
        "filter": true
      }
    }
  }
}
```

## CLI Commands

```bash
# Create a new session
goode create <name> [options]

# Start a session
goode start <name>

# Connect to running session
goode connect <name>

# Stop a session
goode stop <name>

# Delete a session
goode delete <name> [--keep-volumes]

# List all sessions
goode list

# Show session status
goode status <name>

# Execute command in session
goode exec <name> <command...>

# Show environment info
goode info

# Initialize secrets template
goode init-secrets
```

## Network Filtering

Goode uses Squid proxy to filter network access:

- **Default Allow**: LLM provider APIs, GitHub, PyPI, crates.io, npm
- **Default Deny**: All other domains
- **Customizable**: Add domains via configuration or `--allow-domains`

This prevents unauthorized data exfiltration even when goose runs autonomously.

## Volume Strategy

Each session uses three separate volumes:

1. **Workspace**: Project files and code
2. **Config**: Goose configuration files
3. **Secrets**: API keys and credentials (read-only, restricted permissions)

Volumes persist across container restarts, ensuring your work is never lost.

## Architecture

```
┌─────────────────────────────────────────────┐
│           Host System                       │
│  ┌────────────┐                            │
│  │   goode    │ ← CLI tool                 │
│  └─────┬──────┘                            │
│        │                                    │
│        ▼                                    │
│  ┌─────────────────────────────────┐       │
│  │      Podman Container           │       │
│  │  ┌──────────────────────────┐   │       │
│  │  │   Tmux Session "goose"   │   │       │
│  │  │  ┌────────────────────┐  │   │       │
│  │  │  │   goose binary     │  │   │       │
│  │  │  └────────────────────┘  │   │       │
│  │  └──────────────────────────┘   │       │
│  │                                  │       │
│  │  Volumes:                        │       │
│  │  • /workspace (code)             │       │
│  │  • ~/.config/goose               │       │
│  │  • ~/.secrets (API keys)         │       │
│  └──────────┬───────────────────────┘       │
│             │                                │
│             ▼                                │
│  ┌────────────────────┐                     │
│  │  Squid Proxy       │                     │
│  │  (Network Filter)  │                     │
│  └─────────┬──────────┘                     │
│            │                                 │
└────────────┼─────────────────────────────────┘
             │
             ▼
        Internet
    (filtered access)
```

## Supported Providers

- Anthropic (Claude)
- OpenAI (GPT-4, GPT-3.5)
- Google (Gemini)
- Groq
- Azure OpenAI
- Databricks
- AWS Bedrock
- ...and 18 more

See [goose documentation](https://github.com/block/goose) for complete list.

## Development

### Using uv (recommended)

```bash
# Clone the repository
git clone https://github.com/admiller/goode
cd goode

# Install all dependencies including dev extras
uv sync --all-extras

# Run tests
uv run pytest

# Run linter
uv run ruff check src/

# Run type checker
uv run mypy src/
```

### Using pip

```bash
# Clone the repository
git clone https://github.com/admiller/goode
cd goode

# Install development dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run linter
ruff check src/

# Run type checker
mypy src/
```

## Troubleshooting

### Goose binary not found

The goose binary is downloaded on first container start. If download fails:

1. Check network connectivity
2. Verify GitHub is accessible
3. Check the entrypoint logs: `podman logs goode-<session-name>`

### API key not working

1. Verify secrets.yaml exists and has correct keys
2. Check permissions: `chmod 600 ~/.config/goode/secrets.yaml`
3. Ensure provider matches your configuration

### Network filtering too restrictive

Disable filtering temporarily:

```bash
goode create my-project --no-filter
```

Or add custom domains in goode.json.

## License

MIT License - see [LICENSE](LICENSE) file.

## Credits

- Inspired by [paude](https://github.com/bbrowning/paude) by Brian Browning
- Built for [goose](https://github.com/block/goose) by Block
