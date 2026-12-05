"""Right-side sliding detail drawer component."""

from dash import html


def build_detail_drawer() -> html.Div:
    """Render the reusable right-side sliding detail drawer and backdrop."""
    return html.Div(
        children=[
            html.Div(id="detail-drawer-backdrop", className="detail-drawer-backdrop", n_clicks=0),
            html.Aside(
                id="detail-drawer",
                className="detail-drawer",
                **{"aria-label": "Detail drawer"},
                children=[
                    html.Div(
                        className="d-flex align-items-center justify-content-between pb-3 border-bottom",
                        style={"borderColor": "rgba(255, 255, 255, 0.14)"},
                        children=[
                            html.H2(
                                "Details",
                                id="detail-drawer-title",
                                className="glass-heading mb-0",
                                style={"fontSize": "1.35rem"},
                            ),
                            html.Button(
                                html.I(className="bi bi-x-lg"),
                                id="close-detail-drawer-btn",
                                className="icon-action-btn",
                                title="Close drawer",
                                n_clicks=0,
                            ),
                        ],
                    ),
                    html.Div(
                        id="detail-drawer-body",
                        children=[
                            html.P(
                                "Select a circuit, device, or alert to inspect details.",
                                style={"color": "var(--text-secondary)"},
                            )
                        ],
                    ),
                ],
            ),
        ]
    )
