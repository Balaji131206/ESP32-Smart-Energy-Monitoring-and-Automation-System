"""Skeleton loading cards and initial glassmorphism loading view."""

import dash_bootstrap_components as dbc
from dash import html


def build_skeleton_card(height: str = "130px") -> html.Div:
    return html.Div(
        className="glass-panel",
        children=[
            html.Div(className="skeleton-block mb-3", style={"height": "14px", "width": "42%"}),
            html.Div(className="skeleton-block", style={"height": height, "width": "100%"}),
        ],
    )


def build_page_skeleton() -> html.Div:
    """Instant, layout-matched placeholder shown while a route's data loads.

    Rendered immediately on navigation so the page shell is visible without
    waiting for API responses; replaced in place by the real page.
    """
    return html.Div(
        children=[
            html.Div(className="skeleton-block mb-3", style={"height": "30px", "width": "260px"}),
            html.Div(className="skeleton-block mb-4", style={"height": "14px", "width": "420px", "maxWidth": "100%"}),
            dbc.Row(
                className="g-3 mb-4",
                children=[
                    dbc.Col(build_skeleton_card("84px"), xs=12, sm=6, xl=3),
                    dbc.Col(build_skeleton_card("84px"), xs=12, sm=6, xl=3),
                    dbc.Col(build_skeleton_card("84px"), xs=12, sm=6, xl=3),
                    dbc.Col(build_skeleton_card("84px"), xs=12, sm=6, xl=3),
                ],
            ),
            dbc.Row(
                className="g-4",
                children=[
                    dbc.Col(build_skeleton_card("180px"), xs=12, lg=6),
                    dbc.Col(build_skeleton_card("180px"), xs=12, lg=6),
                ],
            ),
        ],
    )


def build_initial_loading_view() -> html.Div:
    """Clean visionOS glassmorphism loading screen while initial API data loads."""
    return html.Div(
        className="page-transition-wrap",
        children=[
            html.Div(
                className="glass-panel mb-4",
                children=[
                    html.Div(
                        className="d-flex align-items-center gap-3",
                        children=[
                            html.Span(
                                html.I(className="bi bi-lightning-charge"),
                                className="brand-dot",
                            ),
                            html.Div(
                                [
                                    html.H2(
                                        "Smart Energy Monitor",
                                        className="glass-heading mb-1",
                                        style={"fontSize": "1.6rem"},
                                    ),
                                    html.Div(
                                        className="d-flex align-items-center gap-2",
                                        children=[
                                            html.Span(className="status-dot fresh-pulse-dot", style={"color": "var(--accent-teal)"}),
                                            html.Span(
                                                "Connecting to backend & telemetry...",
                                                style={"fontSize": "0.88rem", "color": "var(--text-secondary)"},
                                            ),
                                        ],
                                    ),
                                ]
                            ),
                        ],
                    )
                ],
            ),
            dbc.Row(
                className="g-3 mb-4",
                children=[
                    dbc.Col(build_skeleton_card("84px"), xs=12, sm=6, xl=3),
                    dbc.Col(build_skeleton_card("84px"), xs=12, sm=6, xl=3),
                    dbc.Col(build_skeleton_card("84px"), xs=12, sm=6, xl=3),
                    dbc.Col(build_skeleton_card("84px"), xs=12, sm=6, xl=3),
                ],
            ),
            dbc.Row(
                className="g-4",
                children=[
                    dbc.Col(build_skeleton_card("180px"), xs=12, lg=6),
                    dbc.Col(build_skeleton_card("180px"), xs=12, lg=6),
                ],
            ),
        ],
    )
