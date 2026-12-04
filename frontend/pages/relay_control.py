"""Page 4 — Relay Control (Monitoring-only in Phase 3, 4 independent relays)."""

from __future__ import annotations

from typing import Any

import dash_bootstrap_components as dbc
from dash import html

from components.relay_card import build_relay_summary_card
from services.relay_service import format_relay_actual_state


def render_relay_control(
    relays: list[dict[str, Any]],
    relay_histories: dict[str, list[dict[str, Any]]],
) -> html.Div:
    relay_list = relays if relays else [
        {"relay_id": f"relay_{i}", "commanded_state": None, "feedback_available": False, "actual_state": None}
        for i in range(1, 5)
    ]

    cards = []
    for relay in relay_list[:4]:
        rid = relay.get("relay_id") or relay.get("id") or "relay"
        history = relay_histories.get(rid, [])
        history_rows = [
            html.Div(
                className="d-flex justify-content-between py-1 border-bottom mono-value",
                style={"borderColor": "var(--border-subtle)", "fontSize": "0.78rem"},
                children=[
                    html.Span(h.get("received_at", "")[:19].replace("T", " ")),
                    html.Span(f"Cmd: {'ON' if h.get('commanded_state') else 'OFF'}"),
                    html.Span(f"Actual: {format_relay_actual_state(h)}"),
                ],
            )
            for h in history[:5]
        ] or [html.Small("No relay history recorded yet.", style={"color": "var(--text-muted)"})]

        cards.append(
            dbc.Col(
                xs=12,
                md=6,
                children=[
                    build_relay_summary_card(relay, show_history_hint=True),
                    html.Details(
                        className="mt-2 px-2",
                        children=[
                            html.Summary(
                                f"Recent {rid.replace('_', ' ').title()} History",
                                style={"fontSize": "0.82rem", "color": "var(--text-secondary)", "cursor": "pointer"},
                            ),
                            html.Div(className="mt-2", children=history_rows),
                        ],
                    ),
                ],
            )
        )

    return html.Div(
        className="page-transition-wrap",
        children=[
            html.Div(
                className="d-flex flex-wrap align-items-end justify-content-between gap-2 mb-4",
                children=[
                    html.Div(
                        [
                            html.H2("Relay Control", className="editorial-heading mb-1", style={"fontSize": "2.2rem"}),
                            html.P(
                                "Four independent 5V relay outputs. Monitoring-only in Phase 3; actual state shows Unknown without physical feedback.",
                                className="mb-0",
                                style={"color": "var(--text-secondary)"},
                            ),
                        ]
                    ),
                    html.Span("Phase 3: Monitoring Only", className="status-pill warning"),
                ],
            ),
            dbc.Row(className="g-4", children=cards),
        ],
    )
