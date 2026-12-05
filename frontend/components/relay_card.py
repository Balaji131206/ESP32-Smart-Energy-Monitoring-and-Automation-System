"""Independent relay glass card component (monitoring-only in Phase 3)."""

from typing import Any

from dash import html

from services.relay_service import format_relay_actual_state


def build_relay_summary_card(relay: dict[str, Any], show_history_hint: bool = False) -> html.Div:
    relay_id = relay.get("relay_id") or relay.get("id") or "relay"
    commanded = relay.get("commanded_state")
    cmd_label = "ON" if commanded is True else ("OFF" if commanded is False else "Unknown")
    actual_label = format_relay_actual_state(relay)
    feedback_avail = bool(relay.get("feedback_available"))

    pill_cls = "status-pill online" if commanded else "status-pill neutral"

    return html.Div(
        className="glass-panel interactive h-100",
        children=[
            html.Div(
                className="d-flex align-items-center justify-content-between mb-2",
                children=[
                    html.Span(
                        relay_id.replace("_", " ").title(),
                        style={"fontWeight": "600", "fontSize": "0.95rem"},
                    ),
                    html.Span(
                        [html.Span(className="status-dot"), html.Span(f"Cmd: {cmd_label}")],
                        className=pill_cls,
                    ),
                ],
            ),
            html.Div(
                className="d-flex justify-content-between mt-3",
                style={"fontSize": "0.82rem"},
                children=[
                    html.Span("Actual State", style={"color": "var(--text-secondary)"}),
                    html.Span(actual_label, className="mono-value", style={"fontWeight": "600"}),
                ],
            ),
            html.Div(
                className="d-flex justify-content-between mt-1",
                style={"fontSize": "0.82rem"},
                children=[
                    html.Span("Physical Feedback", style={"color": "var(--text-secondary)"}),
                    html.Span(
                        "Available" if feedback_avail else "Unavailable",
                        style={"color": "var(--text-muted)"},
                    ),
                ],
            ),
            html.Div(
                "Monitoring only (Phase 3)",
                className="mt-2 pt-2 border-top",
                style={"borderColor": "rgba(255, 255, 255, 0.12)", "fontSize": "0.74rem", "color": "var(--text-muted)"},
            )
            if show_history_hint
            else None,
        ],
    )
