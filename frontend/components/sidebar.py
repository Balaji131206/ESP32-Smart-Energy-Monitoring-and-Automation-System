"""Premium glassmorphism sidebar — 240px wide, collapsible, Lucide-style icons."""

from dash import html

NAV_ITEMS = [
    {"label": "Overview", "href": "/", "icon": "grid"},
    {"label": "Live Monitoring", "href": "/live", "icon": "activity"},
    {"label": "Analytics", "href": "/analytics", "icon": "bar-chart-line"},
    {"label": "Devices", "href": "/devices", "icon": "cpu"},
    {"label": "Settings", "href": "/settings", "icon": "sliders"},
]

ROUTE_META = {
    "/": ("Overview", "Dashboard / Overview"),
    "/live": ("Live Monitoring", "Dashboard / Live Monitoring"),
    "/analytics": ("Analytics", "Dashboard / Analytics"),
    "/devices": ("Devices", "Dashboard / Devices"),
    "/settings": ("Settings", "Dashboard / Settings"),
}


def build_sidebar(active_path: str = "/") -> html.Aside:
    """Build the fixed collapsible left sidebar with glassmorphism design."""
    links = []
    for item in NAV_ITEMS:
        is_active = item["href"] == active_path
        # Use Lucide-style icon names (mapped from Bootstrap icons)
        icon_map = {
            "grid": "bi bi-square-grid",
            "activity": "bi bi-speedometer",
            "bar-chart-line": "bi bi-bar-chart",
            "cpu": "bi bi-computer",
            "sliders": "bi bi-list-ul",
        }
        lucide_icon = icon_map.get(item["icon"], item["icon"])
        is_active = item["href"] == active_path
        cls = "nav-item-link"  # base class; active styling added via inline style or ARIA
        links.append(
            html.A(
                [
                    html.I(className=f"{lucide_icon} nav-icon"),
                    html.Span(item["label"], className="nav-label"),
                ],
                href=item["href"],
                id={"type": "sidebar-nav-link", "href": item["href"]},
                className=cls,
                **{"aria-current": "page" if is_active else "false",
                     "style": {"color": "var(--text-primary)" if is_active else "var(--text-secondary)"}},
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
                style={"borderColor": "rgba(255, 255, 255, 0.08)"},
                children=[
                    html.Small(
                        "2 CT + 1 PZEM",
                        style={"color": "var(--text-muted)", "fontSize": "0.72rem"},
                    )
                ],
            ),
        ],
    )
