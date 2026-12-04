"""CT channel device card component (strictly 2 active CT channels)."""

from typing import Any

from dash import html


def build_ct_device_card(
    circuit_id: str,
    display_name: str,
    circuit_data: dict[str, Any] | None,
    clickable_id: dict[str, str] | None = None,
    expandable_details: bool = False,
) -> html.Div:
    valid = bool(circuit_data and circuit_data.get("valid"))
    current_str = (
        f"{float(circuit_data['current']):.3f} A"
        if circuit_data and circuit_data.get("current") is not None
        else "Unavailable"
    )
    power_str = (
        f"{float(circuit_data['power']):.2f} W"
        if circuit_data and circuit_data.get("power") is not None
        else "Unavailable"
    )

    pill_cls = "status-pill online" if valid else "status-pill neutral"
    pill_label = "Valid" if valid else "Unavailable"

    card_body = [
        html.Div(
            className="d-flex align-items-start justify-content-between gap-2 mb-3",
            children=[
                html.Div(
                    children=[
                        html.Span(
                            circuit_id.upper(),
                            style={
                                "fontSize": "0.72rem",
                                "fontWeight": "600",
                                "letterSpacing": "0.06em",
                                "color": "var(--accent-terracotta)",
                            },
                        ),
                        html.H3(
                            display_name,
                            className="editorial-heading mb-0 mt-1",
                            style={"fontSize": "1.45rem"},
                        ),
                    ]
                ),
                html.Span(
                    [html.Span(className="status-dot"), html.Span(pill_label)],
                    className=pill_cls,
                ),
            ],
        ),
        html.Div(
            className="row g-3",
            children=[
                html.Div(
                    className="col-6",
                    children=[
                        html.Div(
                            "CT Current",
                            style={"fontSize": "0.76rem", "color": "var(--text-muted)"},
                        ),
                        html.Div(
                            current_str,
                            className="mono-value mt-1",
                            style={"fontSize": "1.25rem", "fontWeight": "600"},
                        ),
                    ],
                ),
                html.Div(
                    className="col-6",
                    children=[
                        html.Div(
                            "Estimated Power",
                            style={"fontSize": "0.76rem", "color": "var(--text-muted)"},
                        ),
                        html.Div(
                            power_str,
                            className="mono-value mt-1",
                            style={"fontSize": "1.25rem", "fontWeight": "600"},
                        ),
                    ],
                ),
            ],
        ),
        html.Div(
            className="mt-3 pt-2 border-top d-flex justify-content-between align-items-center",
            style={"borderColor": "var(--border-subtle)", "fontSize": "0.76rem", "color": "var(--text-muted)"},
            children=[
                html.Span("SCT-013 CT Clamp (Estimated = V × I)"),
                html.Span("Inspect →", style={"color": "var(--accent-terracotta)", "fontWeight": "600"})
                if clickable_id
                else None,
            ],
        ),
    ]

    if expandable_details:
        card_body.append(
            html.Details(
                className="mt-2",
                children=[
                    html.Summary(
                        "Channel Details",
                        style={"fontSize": "0.8rem", "color": "var(--text-secondary)", "cursor": "pointer"},
                    ),
                    html.Div(
                        className="mt-2 p-2 rounded",
                        style={"background": "var(--bg-subtle)", "fontSize": "0.8rem"},
                        children=[
                            html.Div(f"Channel ID: {circuit_id}"),
                            html.Div(f"Sensor: SCT-013 Current Transformer"),
                            html.Div(f"Measurement valid: {valid}"),
                        ],
                    ),
                ],
            )
        )

    kwargs: dict[str, Any] = {"className": "editorial-card interactive h-100"}
    if clickable_id:
        kwargs["id"] = clickable_id
        kwargs["n_clicks"] = 0
        kwargs["style"] = {"cursor": "pointer"}
    return html.Div(children=card_body, **kwargs)
