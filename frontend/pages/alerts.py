"""Page 6 — Alerts (Real backend /api/alerts timeline)."""

from __future__ import annotations

from typing import Any

import dash_bootstrap_components as dbc
from dash import html

from components.metric_card import build_metric_card


def render_alerts(alerts: list[dict[str, Any]]) -> html.Div:
    total = len(alerts)
    critical = sum(1 for a in alerts if str(a.get("severity", "")).lower() == "critical")
    warning = sum(1 for a in alerts if str(a.get("severity", "")).lower() == "warning")

    severity_class = {
        "critical": "offline",
        "warning": "warning",
        "info": "neutral",
    }

    timeline = (
        [
            html.Div(
                className="glass-panel mb-3 alert-row-enter",
                children=[
                    html.Div(
                        className="d-flex flex-wrap justify-content-between align-items-center gap-2",
                        children=[
                            html.Div(
                                [
                                    html.Span(
                                        str(a.get("severity", "info")).upper(),
                                        className=f"status-pill {severity_class.get(str(a.get('severity', '')).lower(), 'neutral')} me-2",
                                    ),
                                    html.Strong(a.get("alert_type", "Alert")),
                                ]
                            ),
                            html.Span(
                                str(a.get("created_at", ""))[:19].replace("T", " "),
                                className="mono-value",
                                style={"fontSize": "0.8rem", "color": "var(--text-muted)"},
                            ),
                        ],
                    ),
                    html.P(a.get("message", ""), className="mt-2 mb-0", style={"color": "var(--text-secondary)"}),
                ],
            )
            for a in alerts
        ]
        if alerts
        else [
            html.Div(
                className="glass-panel text-center py-5",
                children=[
                    html.I(className="bi bi-check-circle", style={"fontSize": "2rem", "color": "var(--status-success)"}),
                    html.H3("No Alerts", className="glass-heading mt-2 mb-1"),
                    html.P("No alerts have been recorded by the backend.", className="mb-0", style={"color": "var(--text-muted)"}),
                ],
            )
        ]
    )

    return html.Div(
        className="page-transition-wrap",
        children=[
            html.H2("Alerts", className="glass-heading mb-1", style={"fontSize": "2rem"}),
            html.P(
                "System, PZEM, CT channel, and relay alerts from the FastAPI backend.",
                className="mb-4",
                style={"color": "var(--text-secondary)"},
            ),
            dbc.Row(
                className="g-3 mb-4",
                children=[
                    dbc.Col(build_metric_card("Total Alerts", str(total), "", "Recorded events", "neutral", stagger_idx=0), xs=12, md=4),
                    dbc.Col(build_metric_card("Critical", str(critical), "", "High severity", "terracotta", stagger_idx=1), xs=12, md=4),
                    dbc.Col(build_metric_card("Warnings", str(warning), "", "Attention needed", "peach", stagger_idx=2), xs=12, md=4),
                ],
            ),
            *timeline,
        ],
    )
