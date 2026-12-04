"""Page 5 — Automation (Preview only — Coming in Phase 5)."""

from dash import html
import dash_bootstrap_components as dbc


def render_automation() -> html.Div:
    preview_rules = [
        ("Peak Load Shedding Preview", "If PZEM total power exceeds threshold, queue relay advisory.", "Threshold Rule"),
        ("Nighttime Idle Schedule Preview", "Scheduled window preview for Relay 1 & Relay 2.", "Schedule"),
    ]

    cards = [
        dbc.Col(
            xs=12,
            md=6,
            children=[
                html.Div(
                    className="editorial-card h-100",
                    children=[
                        html.Div(
                            className="d-flex justify-content-between align-items-center mb-2",
                            children=[
                                html.Span(kind, style={"fontSize": "0.75rem", "fontWeight": "600", "color": "var(--accent-terracotta)"}),
                                html.Span("Coming in Phase 5", className="status-pill neutral"),
                            ],
                        ),
                        html.H3(title, className="editorial-heading mb-2", style={"fontSize": "1.35rem"}),
                        html.P(desc, className="mb-0", style={"color": "var(--text-secondary)", "fontSize": "0.9rem"}),
                    ],
                )
            ],
        )
        for title, desc, kind in preview_rules
    ]

    return html.Div(
        className="page-transition-wrap",
        children=[
            html.Div(
                className="d-flex flex-wrap align-items-end justify-content-between gap-2 mb-4",
                children=[
                    html.Div(
                        [
                            html.H2("Automation", className="editorial-heading mb-1", style={"fontSize": "2.2rem"}),
                            html.P(
                                "Automation rule and schedule layout preview. No rules are active or executed in Phase 3.",
                                className="mb-0",
                                style={"color": "var(--text-secondary)"},
                            ),
                        ]
                    ),
                    html.Span("Coming in Phase 5", className="status-pill neutral"),
                ],
            ),
            dbc.Row(className="g-4", children=cards),
        ],
    )
