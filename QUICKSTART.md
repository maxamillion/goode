# Goode Quick Start Guide

Get up and running with goode in 5 minutes.

## Prerequisites

Before you begin, ensure you have:

- Python 3.11 or higher
- Podman 4.9 or higher
- Git 2.40 or higher
- An API key for your preferred LLM provider

## Step 1: Install Goode

### Using uv (recommended - 10-100x faster)

```bash
# Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone the repository
git clone https://github.com/admiller/goode
cd goode

# Install goode with all dependencies
uv sync

# Verify installation
source .venv/bin/activate
goode --version
```

### Using pip (alternative)

```bash
# Clone the repository
git clone https://github.com/admiller/goode
cd goode

# Install goode
pip install -e .

# Verify installation
goode --version
```

## Step 2: Set Up Secrets

```bash
# Create a secrets template
goode init-secrets

# This creates ~/.config/goode/secrets.yaml
# Edit it and add your API key
```

Edit `~/.config/goode/secrets.yaml`:

```yaml
anthropic:
  ANTHROPIC_API_KEY: sk-ant-your-key-here

openai:
  OPENAI_API_KEY: sk-your-key-here
```

Make sure the file has secure permissions:
```bash
chmod 600 ~/.config/goode/secrets.yaml
```

## Step 3: Create Your First Session

```bash
# Create a session for your project
goode create my-project \
  --workspace ~/code/my-project \
  --provider anthropic \
  --model claude-sonnet-4
```

This will:
- Build the goode container image (first time only)
- Create three volumes (workspace, config, secrets)
- Set up network filtering
- Create the container

## Step 4: Start the Session

```bash
# Start and connect to the session
goode start my-project
```

You'll be connected to a tmux session inside the container. You should see:

```
╔════════════════════════════════════════════════════════════╗
║   ██████╗  ██████╗  ██████╗ ██████╗ ███████╗              ║
║  ██╔════╝ ██╔═══██╗██╔═══██╗██╔══██╗██╔════╝              ║
║  ██║  ███╗██║   ██║██║   ██║██║  ██║█████╗                ║
║  ██║   ██║██║   ██║██║   ██║██║  ██║██╔══╝                ║
║  ╚██████╔╝╚██████╔╝╚██████╔╝██████╔╝███████╗              ║
║   ╚═════╝  ╚═════╝  ╚═════╝ ╚═════╝ ╚══════╝              ║
║  Podman Runtime Environment for Goose                     ║
╚════════════════════════════════════════════════════════════╝
```

## Step 5: Use Goose

Inside the container:

```bash
# Start goose
goose

# Goose will start in interactive mode
# Ask it to help with your project!
```

## Common Workflows

### Detach and Reconnect

```bash
# Inside the container, press: Ctrl+B then D
# This detaches from tmux without stopping the session

# Reconnect anytime
goode connect my-project
```

### Stop and Restart

```bash
# Stop the session (preserves all data)
goode stop my-project

# Restart it later
goode start my-project
```

### Multiple Sessions

```bash
# Create another session
goode create other-project \
  --workspace ~/code/other-project \
  --provider openai

# List all sessions
goode list

# Switch between them
goode connect my-project
goode connect other-project
```

### Clean Up

```bash
# Delete a session (with confirmation)
goode delete my-project

# Force delete without confirmation
goode delete my-project --force

# Keep volumes when deleting
goode delete my-project --keep-volumes
```

## Configuration File

Instead of CLI arguments, create a `goode.json` in your project:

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

Then simply:

```bash
cd ~/code/my-project
goode create my-project --workspace .
```

## Tips

### Use Different Providers

```bash
# OpenAI
goode create openai-test --provider openai --model gpt-4

# Google Gemini
goode create gemini-test --provider google --model gemini-pro

# Groq
goode create groq-test --provider groq --model mixtral-8x7b
```

### Disable Network Filtering

For development where you need unrestricted network access:

```bash
goode create unrestricted --no-filter
```

### Execute Commands

Run commands in a session without attaching:

```bash
goode exec my-project goose --version
goode exec my-project ls -la /workspace
```

### Check Session Status

```bash
goode status my-project
```

Shows:
- Running status
- Configuration
- Volumes
- Network setup

## Troubleshooting

### "Podman not found"

Install Podman:
- Fedora: `sudo dnf install podman`
- Ubuntu: `sudo apt install podman`
- macOS: `brew install podman && podman machine init && podman machine start`

### "Missing required secrets"

Make sure your `secrets.yaml` has the correct keys for your provider:

```bash
# Check what keys are needed
cat ~/.config/goode/secrets.yaml

# Make sure the provider matches
goode status my-project
```

### "Container failed to start"

Check the logs:

```bash
podman logs goode-my-project
```

### Network Issues

If goose can't reach the API:

1. Check proxy is running: `podman ps | grep goode-proxy`
2. Check allowed domains in config
3. Temporarily disable filtering: `goode create test --no-filter`

## Next Steps

- Read the [README](README.md) for comprehensive documentation
- Check [IMPLEMENTATION_STATUS](IMPLEMENTATION_STATUS.md) for feature details
- Report issues at https://github.com/admiller/goode/issues

## Advanced Usage

### Using DevContainer Configuration

If your project has a `.devcontainer/devcontainer.json`:

```json
{
  "name": "my-project",
  "customizations": {
    "goode": {
      "goose": {
        "provider": "anthropic",
        "model": "claude-sonnet-4"
      }
    }
  }
}
```

Goode will automatically detect and use it:

```bash
goode create my-project --workspace .
```

### Environment Variables

Override configuration with environment variables:

```bash
# Set provider
export GOOSE_PROVIDER=openai

# Set model
export GOOSE_MODEL=gpt-4

# Create session (uses env vars)
goode create my-project
```

### Custom Domains

Add domains to the allowlist:

```bash
export GOODE_ALLOW_DOMAINS="api.myservice.com,*.example.org"
goode create my-project
```

---

**Happy coding with goode! 🎉**
