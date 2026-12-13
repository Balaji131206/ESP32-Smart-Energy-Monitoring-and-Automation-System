"""Premium sticky top navigation bar with glassmorphism status indicators."""

from dash import html

from components.sidebar import ROUTE_META


def build_status_pill(label: str, state: str, pill_id: str, pulse: bool = False) -> html.Span:
    """Build a status pill with background coloring based on state."""
    # Map state to status class for color styling
    state_classes = {
        "online": "online",
        "fresh": "online",
        "stale": "warning",
        "no_data": "neutral",
        "offline": "offline",
        "unknown": "neutral",
    }
    final_state = state_classes.get(state, "neutral")
    # Determine if pill should have pulse dot
    pulse_dot = "fresh-pulse-dot" if (state == "fresh" or state == "online") else "status-dot"
    return html.Span(
        id=pill_id,
        className=f"status-pill {final_state}",
        children=[html.Span(className=pulse_dot), html.Span(label)],
    )


def build_topbar(
    active_path: str = "/",
    backend_state: tuple[str, str] = ("Backend: Checking", "neutral"),
    device_state: tuple[str, str] = ("ESP32: Checking", "neutral"),
    last_updated: str = "Awaiting telemetry",
) -> html.Header:
    """Build the top bar with title, breadcrumb, status pills, and actions."""
    title, breadcrumb = ROUTE_META.get(active_path, ("Overview", "Dashboard / Overview"))
    return html.Header(
        className="app-topbar",
        children=[
            html.Div(
                className="d-flex align-items-center gap-3",
                children=[
                    html.Button(
                        html.I(className="bi bi-list"),
                        id="mobile-menu-btn",
                        className="icon-action-btn mobile-menu-btn",
                        title="Open navigation",
                        n_clicks=0,
                    ),
                    html.Div(
                        children=[
                            html.Div(
                                breadcrumb,
                                id="topbar-breadcrumb",
                                style={
                                    "fontSize": "0.75rem",
                                    "color": "var(--text-muted)",
                                    "letterSpacing": "0.02em",
                                },
                            ),
                            html.H1(
                                title,
                                id="topbar-title",
                                className="glass-heading mb-0",
                                style={"fontSize": "1.5rem", "lineHeight": "1.2"},
                            ),
                        ]
                    ),
                ],
            ),
            html.Div(
                className="d-flex align-items-center gap-2 topbar-meta-group",
                children=[
                    build_status_pill(
                        backend_state[0], backend_state[1], "topbar-backend-pill"
                    ),
                    build_status_pill(
                        device_state[0],
                        device_state[1],
                        "topbar-device-pill",
                        pulse=(device_state[1] == "online"),
                    ),
                    html.Span(
                        last_updated,
                        id="topbar-last-updated",
                        className="mono-value d-none d-md-inline",
                        style={"fontSize": "0.72rem", "color": "var(--text-secondary)"},
                    ),
                    html.Button(
                        html.I(className="bi bi-bell"),
                        id="topbar-notify-btn",
                        className="icon-action-btn",
                        title="Notifications",
                        n_clicks=0,
                    ),
                    html.A(
                        html.I(className="bi bi-gear"),
                        href="/settings",
                        className="icon-action-btn",
                        title="Settings",
                    ),
                ],
            ),
        ],
    )
