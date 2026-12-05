"""Collapsible editorial sidebar and mobile slide-in drawer."""

from dash import html

NAV_ITEMS = [
    {"label": "Overview", "href": "/", "icon": "bi bi-grid-1x2"},
    {"label": "Live Monitoring", "href": "/live", "icon": "bi bi-activity"},
    {"label": "Analytics", "href": "/analytics", "icon": "bi bi-bar-chart-line"},
    {"label": "Relay Control", "href": "/relays", "icon": "bi bi-toggles"},
    {"label": "Automation", "href": "/automation", "icon": "bi bi-clock-history"},
    {"label": "Alerts", "href": "/alerts", "icon": "bi bi-bell"},
    {"label": "Devices", "href": "/devices", "icon": "bi bi-cpu"},
    {"label": "Settings", "href": "/settings", "icon": "bi bi-sliders"},
]

ROUTE_META = {
    "/": ("Overview", "Dashboard / Overview"),
    "/live": ("Live Monitoring", "Dashboard / Live Monitoring"),
    "/analytics": ("Analytics", "Dashboard / Analytics"),
    "/relays": ("Relay Control", "Dashboard / Relay Control"),
    "/automation": ("Automation", "Dashboard / Automation"),
    "/alerts": ("Alerts", "Dashboard / Alerts"),
    "/devices": ("Devices", "Dashboard / Devices"),
    "/settings": ("Settings", "Dashboard / Settings"),
}


def build_sidebar(active_path: str = "/") -> html.Aside:
    """Build the fixed collapsible left sidebar."""
    links = []
    for item in NAV_ITEMS:
        is_active = item["href"] == active_path
        cls = "nav-item-link active" if is_active else "nav-item-link"
        links.append(
            html.A(
                [
                    html.I(className=f"{item['icon']} nav-icon"),
                    html.Span(item["label"], className="nav-label"),
                ],
                href=item["href"],
                id={"type": "sidebar-nav-link", "href": item["href"]},
                className=cls,
                **{"aria-current": "page" if is_active else "false"},
            )
        )

    return html.Aside(
        id="app-sidebar",
        className="app-sidebar",
        children=[
            html.Div(
                className="sidebar-brand",
                children=[
                    html.Div(
                        className="sidebar-brand-mark",
                        children=[
                            html.Span(
                                html.I(className="bi bi-lightning-charge"),
                                className="brand-dot",
                            ),
                            html.Span("Smart Energy Monitor", className="brand-title"),
                        ],
                    ),
                    html.Button(
                        html.I(className="bi bi-layout-sidebar-inset"),
                        id="sidebar-collapse-btn",
                        className="sidebar-toggle-btn desktop-collapse-btn",
                        title="Toggle sidebar",
                        n_clicks=0,
                    ),
                ],
            ),
            html.Nav(links, className="sidebar-nav", **{"aria-label": "Main navigation"}),
            html.Div(
                className="pt-3 border-top sidebar-footer-text",
                style={"borderColor": "rgba(255, 255, 255, 0.12)"},
                children=[
                    html.Small(
                        "2 CT + 1 PZEM + 4 Relays",
                        style={"color": "var(--text-muted)", "fontSize": "0.75rem"},
                    )
                ],
            ),
        ],
    )
