"""Network filtering and proxy management for goode."""

import json
from pathlib import Path
from typing import Any, Optional

from goode.utils import get_network_name, get_proxy_container_name, run_podman


class NetworkFilter:
    """Manages network isolation and domain filtering via Squid proxy."""

    # Provider-specific domain allowlists
    PROVIDER_DOMAINS = {
        "anthropic": ["*.anthropic.com", "api.anthropic.com"],
        "openai": ["*.openai.com", "api.openai.com"],
        "google": ["*.googleapis.com", "generativelanguage.googleapis.com"],
        "groq": ["api.groq.com", "*.groq.com"],
        "azure": ["*.openai.azure.com"],
        "databricks": ["*.databricks.com"],
        "bedrock": ["*.amazonaws.com", "bedrock-runtime.*.amazonaws.com"],
    }

    # Common development domains
    COMMON_DOMAINS = [
        "github.com",
        "*.github.com",
        "*.githubusercontent.com",
        "pypi.org",
        "*.pypi.org",
        "files.pythonhosted.org",
        "crates.io",
        "*.crates.io",
        "static.crates.io",
        "npmjs.com",
        "*.npmjs.com",
        "registry.npmjs.org",
        "docs.rs",
        "doc.rust-lang.org",
        "developer.mozilla.org",
    ]

    def __init__(self, enabled: bool = True, custom_domains: Optional[list[str]] = None):
        """
        Initialize network filter.

        Args:
            enabled: Whether network filtering is enabled
            custom_domains: Additional custom domains to allow
        """
        self.enabled = enabled
        self.custom_domains = custom_domains or []

    def get_allowed_domains(self, provider: str) -> list[str]:
        """
        Get complete list of allowed domains for a provider.

        Args:
            provider: LLM provider name

        Returns:
            List of allowed domain patterns
        """
        domains = set(self.COMMON_DOMAINS)

        # Add provider-specific domains
        provider_domains = self.PROVIDER_DOMAINS.get(provider.lower(), [])
        domains.update(provider_domains)

        # Add custom domains
        domains.update(self.custom_domains)

        return sorted(domains)

    def ensure_network(self) -> None:
        """Ensure the goode network exists."""
        network_name = get_network_name()

        if not self.network_exists(network_name):
            self.create_network(network_name)

    def network_exists(self, network_name: str) -> bool:
        """
        Check if a network exists.

        Args:
            network_name: Name of the network

        Returns:
            True if network exists
        """
        result = run_podman(
            ["network", "exists", network_name],
            check=False,
        )
        return result.returncode == 0

    def create_network(self, network_name: str) -> None:
        """
        Create an internal network for goode.

        Args:
            network_name: Name of the network to create
        """
        run_podman(
            [
                "network",
                "create",
                "--internal",
                "--label",
                "app=goode",
                network_name,
            ]
        )

    def delete_network(self, network_name: str) -> None:
        """
        Delete a network.

        Args:
            network_name: Name of the network to delete
        """
        if self.network_exists(network_name):
            run_podman(["network", "rm", network_name])

    def start_proxy(self, provider: str) -> None:
        """
        Start the Squid proxy container.

        Args:
            provider: LLM provider for domain filtering
        """
        if not self.enabled:
            return

        proxy_name = get_proxy_container_name()

        # Stop existing proxy if running
        self.stop_proxy()

        # Ensure network exists
        self.ensure_network()

        # Generate Squid configuration
        squid_conf = self.generate_squid_config(provider)

        # Create proxy container
        run_podman(
            [
                "run",
                "-d",
                "--name",
                proxy_name,
                "--network",
                get_network_name(),
                "--label",
                "app=goode",
                "--label",
                "type=proxy",
                "fedora:41-minimal",
                "bash",
                "-c",
                f"cat > /etc/squid/squid.conf << 'EOF'\n{squid_conf}\nEOF\n"
                "microdnf install -y squid && squid -N",
            ]
        )

    def stop_proxy(self) -> None:
        """Stop the Squid proxy container."""
        proxy_name = get_proxy_container_name()

        result = run_podman(
            ["ps", "-a", "--filter", f"name={proxy_name}", "--format", "{{.Names}}"],
            check=False,
        )

        if result.stdout.strip():
            run_podman(["rm", "-f", proxy_name])

    def generate_squid_config(self, provider: str) -> str:
        """
        Generate Squid configuration for domain filtering.

        Args:
            provider: LLM provider for domain filtering

        Returns:
            Squid configuration content
        """
        allowed_domains = self.get_allowed_domains(provider)

        # Build ACL rules
        acl_rules = []
        for i, domain in enumerate(allowed_domains):
            acl_rules.append(f"acl allowed_domains_{i} dstdomain {domain}")

        acl_list = " || ".join([f"allowed_domains_{i}" for i in range(len(allowed_domains))])

        config = f"""# Squid configuration for goode network filtering
# Generated for provider: {provider}

# Recommended minimum configuration:
acl SSL_ports port 443
acl Safe_ports port 80
acl Safe_ports port 443
acl CONNECT method CONNECT

# Deny requests to certain unsafe ports
http_access deny !Safe_ports
http_access deny CONNECT !SSL_ports

# Only allow cachemgr access from localhost
http_access allow localhost manager
http_access deny manager

# Allowed domains
{chr(10).join(acl_rules)}

# Allow HTTPS CONNECT for allowed domains
http_access allow CONNECT ({acl_list})

# Allow HTTP for allowed domains
http_access allow ({acl_list})

# Deny all other access
http_access deny all

# Squid listening port
http_port 3128

# Leave coredumps in the first cache dir
coredump_dir /var/spool/squid

# Add any of your own refresh_pattern entries above these.
refresh_pattern ^ftp:           1440    20%     10080
refresh_pattern ^gopher:        1440    0%      1440
refresh_pattern -i (/cgi-bin/|\\?) 0     0%      0
refresh_pattern .               0       20%     4320

# Logging
access_log /var/log/squid/access.log squid
cache_log /var/log/squid/cache.log
"""
        return config

    def get_proxy_env_vars(self) -> list[str]:
        """
        Get proxy environment variables for container.

        Returns:
            List of -e arguments for proxy configuration
        """
        if not self.enabled:
            return []

        proxy_url = f"http://{get_proxy_container_name()}:3128"

        return [
            "-e",
            f"http_proxy={proxy_url}",
            "-e",
            f"https_proxy={proxy_url}",
            "-e",
            f"HTTP_PROXY={proxy_url}",
            "-e",
            f"HTTPS_PROXY={proxy_url}",
        ]

    @staticmethod
    def list_goode_networks() -> list[dict[str, Any]]:
        """
        List all goode networks.

        Returns:
            List of network information dictionaries
        """
        result = run_podman(
            [
                "network",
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
