#!/bin/bash
set -e

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

# Setup home directory structure
setup_home() {
    log_info "Setting up home directory..."

    mkdir -p ~/.config/goose
    mkdir -p ~/.local/bin
    mkdir -p ~/.cache/goose
}

# Install goose binary
install_goose() {
    local goose_version="${GOOSE_VERSION:-latest}"

    if [ -f ~/.local/bin/goose ]; then
        log_info "Goose already installed"
        goose --version || true
        return 0
    fi

    log_info "Installing goose ${goose_version}..."

    # Determine architecture
    local arch
    case "$(uname -m)" in
        x86_64)
            arch="x86_64"
            ;;
        aarch64)
            arch="aarch64"
            ;;
        *)
            log_warn "Unsupported architecture: $(uname -m)"
            return 1
            ;;
    esac

    # Download URL
    local base_url="https://github.com/block/goose/releases"
    local download_url

    if [ "$goose_version" = "latest" ]; then
        download_url="${base_url}/latest/download/goose-${arch}-unknown-linux-gnu.tar.gz"
    else
        download_url="${base_url}/download/${goose_version}/goose-${arch}-unknown-linux-gnu.tar.gz"
    fi

    log_info "Downloading from ${download_url}"

    # Download and extract
    local tmp_dir=$(mktemp -d)
    cd "$tmp_dir"

    if curl -L -f -o goose.tar.gz "$download_url"; then
        tar xzf goose.tar.gz

        # Find the binary (might be in a subdirectory)
        local goose_bin=$(find . -name goose -type f | head -1)

        if [ -n "$goose_bin" ]; then
            mv "$goose_bin" ~/.local/bin/goose
            chmod +x ~/.local/bin/goose
            log_success "Goose installed successfully"
            goose --version
        else
            log_warn "Could not find goose binary in archive"
            return 1
        fi
    else
        log_warn "Failed to download goose"
        return 1
    fi

    cd -
    rm -rf "$tmp_dir"
}

# Configure goose
configure_goose() {
    log_info "Configuring goose..."

    # Set provider and model via environment variables
    export GOOSE_PROVIDER="${GOOSE_PROVIDER:-anthropic}"
    export GOOSE_MODEL="${GOOSE_MODEL:-claude-sonnet-4}"

    log_info "Provider: ${GOOSE_PROVIDER}"
    log_info "Model: ${GOOSE_MODEL}"

    # Point to file-based secrets if available
    if [ -f /home/goose/.secrets/secrets.yaml ]; then
        export GOOSE_SECRETS_FILE=/home/goose/.secrets/secrets.yaml
        log_info "Using secrets file: ${GOOSE_SECRETS_FILE}"
    fi
}

# Configure git
configure_git() {
    if [ -n "$GIT_USER_NAME" ]; then
        log_info "Configuring git user: ${GIT_USER_NAME}"
        git config --global user.name "$GIT_USER_NAME"
    fi

    if [ -n "$GIT_USER_EMAIL" ]; then
        log_info "Configuring git email: ${GIT_USER_EMAIL}"
        git config --global user.email "$GIT_USER_EMAIL"
    fi

    # Initialize git in workspace if not already
    if [ ! -d /workspace/.git ]; then
        log_info "Initializing git repository in workspace"
        cd /workspace
        git init
        git config --local init.defaultBranch main
    fi
}

# Setup tmux session
setup_tmux() {
    log_info "Setting up tmux session..."

    # Create tmux configuration if not exists
    if [ ! -f ~/.tmux.conf ]; then
        cat > ~/.tmux.conf << 'EOF'
# Set prefix to Ctrl-B (default)
set -g prefix C-b

# Enable mouse support
set -g mouse on

# Start window numbering at 1
set -g base-index 1

# Set default terminal
set -g default-terminal "screen-256color"

# Status bar
set -g status-style bg=blue,fg=white
set -g status-left "[goose] "
set -g status-right "%H:%M %d-%b-%y"

# Enable vi mode
setw -g mode-keys vi
EOF
    fi
}

# Create welcome message
show_welcome() {
    cat << 'EOF'

╔════════════════════════════════════════════════════════════╗
║                                                            ║
║   ██████╗  ██████╗  ██████╗ ██████╗ ███████╗              ║
║  ██╔════╝ ██╔═══██╗██╔═══██╗██╔══██╗██╔════╝              ║
║  ██║  ███╗██║   ██║██║   ██║██║  ██║█████╗                ║
║  ██║   ██║██║   ██║██║   ██║██║  ██║██╔══╝                ║
║  ╚██████╔╝╚██████╔╝╚██████╔╝██████╔╝███████╗              ║
║   ╚═════╝  ╚═════╝  ╚═════╝ ╚═════╝ ╚══════╝              ║
║                                                            ║
║  Podman Runtime Environment for Goose                     ║
║                                                            ║
╚════════════════════════════════════════════════════════════╝

EOF

    echo -e "${GREEN}Welcome to your goose development environment!${NC}"
    echo ""
    echo "Environment Information:"
    echo "  Provider: ${GOOSE_PROVIDER}"
    echo "  Model: ${GOOSE_MODEL}"
    echo "  Workspace: /workspace"
    echo ""
    echo "Useful Commands:"
    echo "  goose         - Start goose AI assistant"
    echo "  goose --help  - Show goose help"
    echo "  exit          - Exit container (detaches, container keeps running)"
    echo ""
    echo "Tmux Commands:"
    echo "  Ctrl+B then D - Detach from tmux (keeps session running)"
    echo "  Ctrl+B then C - Create new window"
    echo "  Ctrl+B then N - Next window"
    echo ""
}

# Main entrypoint logic
main() {
    log_info "Starting goode session..."

    # Setup environment
    setup_home
    install_goose
    configure_goose
    configure_git
    setup_tmux

    # Change to workspace
    cd /workspace

    # Check if tmux session exists
    if tmux has-session -t goose 2>/dev/null; then
        log_info "Attaching to existing tmux session 'goose'"
        exec tmux attach-session -t goose
    else
        log_info "Creating new tmux session 'goose'"

        # Show welcome message
        show_welcome

        # Start new tmux session
        exec tmux new-session -s goose -n workspace
    fi
}

# Run main
main
