"""CT channel glass card component — exactly 2 active SCT-013 CT channels."""

from typing import Any

from dash import html


def build_ct_device_card(
    circuit_id: str,
    display_name: str,
    circuit_data: dict[str, Any] | None,
    clickable_id: dict[str, str] | None = None,
    expandable_details: bool = False,
) -> html.Div:
    # Determine validity and measurement strings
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

    # Status pill appearance based on validity
    pill_cls = "status-pill online" if valid else "status-pill offline"
    pill_label = "Valid" if valid else "Unavailable"
    # Stable pattern ids allow the 5s refresh to patch values in place.
    status_id = {"type": "live-ct-status", "circuit": circuit_id}
    status_label_id = {"type": "live-ct-status-label", "circuit": circuit_id}

    # Build card body
    card_body = [
        # Header with circuit ID and display name + status pill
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
                                "color": "var(--accent-teal)",
                            },
                        ),
                        html.H3(
                            display_name,
                            className="glass-heading mb-0 mt-1",
                            style={"fontSize": "1.3rem"},
                        ),
                    ]
                ),
                html.Span(
                    [html.Span(className="status-dot"), html.Span(pill_label, id=status_label_id)],
                    id=status_id,
                    className=pill_cls,
                ),
            ],
        ),
        # Measurement row with CT Current and Estimated Power
        html.Div(
            className="row g-3",
            children=[
                html.Div(
                    className="col-6",
                    children=[
                        html.Div(
                            "CT Current",
                            style={"fontSize": "0.74rem", "color": "var(--text-muted)"},
                        ),
                        html.Div(
                            current_str,
                            id={"type": "live-ct-current", "circuit": circuit_id},
                            className="mono-value mt-1",
                            style={"fontSize": "1.2rem", "fontWeight": "600"},
                        ),
                    ],
                ),
                html.Div(
                    className="col-6",
                    children=[
                        html.Div(
                            "Estimated Power",
                            style={"fontSize": "0.74rem", "color": "var(--text-muted)"},
                        ),
                        html.Div(
                            power_str,
                            id={"type": "live-ct-power", "circuit": circuit_id},
                            className="mono-value mt-1",
                            style={"fontSize": "1.2rem", "fontWeight": "600"},
                        ),
                    ],
                ),
            ],
        ),
        # Subtle footer with sensor info and optional inspect arrow
        html.Div(
            className="mt-3 pt-2 border-top d-flex justify-content-between align-items-center",
            style={"borderColor": "rgba(255, 255, 255, 0.08)", "fontSize": "0.72rem", "color": "var(--text-muted)"},
            children=[
                html.Span("SCT-013 CT Clamp (Estimated = V × I)"),
                html.Span(
                    "Inspect →",
                    style={"color": "var(--accent-teal)", "fontWeight": "600"}
                    if clickable_id
                    else None,
                ),
            ],
        ),
    ]

    # Optional expandable details section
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
                        className="mt-2 p-3 glass-subpanel",
                        style={"fontSize": "0.8rem"},
                        children=[
                            html.Div(f"Channel ID: {circuit_id}"),
                            html.Div("Sensor: SCT-013 Current Transformer"),
                            html.Div(f"Measurement valid: {valid}"),
                        ],
                    ),
                ],
            )
        )

    # Build kwargs dict
    kwargs: dict[str, Any] = {"className": "glass-panel interactive h-100"}
    if clickable_id:
        kwargs["id"] = clickable_id
        kwargs["n_clicks"] = 0
        kwargs["style"] = {"cursor": "pointer"}
    return html.Div(children=card_body, **kwargs)
