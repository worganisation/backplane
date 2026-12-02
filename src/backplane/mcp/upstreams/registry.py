"""Configured upstream MCP server registry."""

from __future__ import annotations

from typing import TYPE_CHECKING, Final

from backplane.mcp.upstreams.base import UpstreamMcpConfig

if TYPE_CHECKING:
    from backplane.utils.settings import Settings

HA_MCP_SCOPE: Final = "backplane.home-assistant"


def get_private_upstreams(settings: Settings) -> tuple[UpstreamMcpConfig, ...]:
    """Return upstreams exposed on the unauthenticated LAN listener.

    Args:
        settings: Backplane runtime configuration.

    Returns:
        Enabled LAN upstreams.
    """
    if not settings.ha_mcp_enabled:
        return ()

    return (
        UpstreamMcpConfig(
            name="Home Assistant",
            url=settings.require_ha_mcp_url(),
            namespace=settings.ha_mcp_namespace,
            required_scope=HA_MCP_SCOPE,
            allowed_client_redirect_uri_patterns=(
                settings.ha_mcp_client_redirect_uri_patterns
            ),
        ),
    )


def get_enabled_upstreams(settings: Settings) -> tuple[UpstreamMcpConfig, ...]:
    """Return upstreams available through the authenticated server.

    Args:
        settings: Backplane runtime configuration.

    Returns:
        Enabled upstreams and their per-client scope entitlements.
    """
    upstreams = get_private_upstreams(settings)
    if not settings.grafana_mcp_client_redirect_uri_patterns:
        return upstreams

    return (
        *upstreams,
        UpstreamMcpConfig(
            name="Grafana",
            url="http://127.0.0.1:8086/mcp",
            namespace="grafana",
            required_scope="backplane.grafana",
            allowed_client_redirect_uri_patterns=(
                settings.grafana_mcp_client_redirect_uri_patterns
            ),
        ),
    )
