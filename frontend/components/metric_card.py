"""Premium glassmorphism metric card component — Smart Energy Monitor Redesign."""

from typing import Any

from dash import html


def build_metric_card(
    title: str,
    value: str,
    unit: str = "",
    subtitle: str = "",
    accent: str = "teal",
    icon_class: str = "bi bi-lightning",
    stagger_idx: int | None = None,
    metric_key: str | None = None,
    is_fresh: bool = False,
) -> html.Div:
    # Badge background color based on accent
    badge_bg = {
        "teal": "var(--accent-teal-soft)",
        "peach": "var(--status-warning-bg)",
        "terracotta": "var(--status-warning-bg)",
        "success": "var(--status-positive-bg)",
        "neutral": "var(--status-neutral-bg)",
    }.get(accent, "var(--accent-teal-soft)")

    # Badge foreground color based on accent
    badge_fg = {
        "teal": "var(--accent-teal)",
        "peach": "var(--text-secondary)",
        "terracotta": "var(--status-warning)",
        "success": "var(--status-positive)",
        "neutral": "var(--text-secondary)",
    }.get(accent, "var(--accent-teal)")

    # Determine the panel class with optional stagger animation
    panel_cls = "glass-panel interactive h-100"
    if stagger_idx is not None:
        panel_cls += f" stagger-item stagger-{min(stagger_idx, 6)}"

    # Build value display props if metric_key is provided
    value_props: dict[str, Any] = {}
    if metric_key:
        value_props["data-metric-key"] = metric_key
        value_props["data-fresh"] = "true" if is_fresh else "false"
        # Stable pattern id: lets the live-refresh callback patch just the value
        # text instead of rebuilding the whole card (no animation replay).
        value_props["id"] = {"type": "live-metric", "key": metric_key}

    # Build the card
    return html.Div(
        className=panel_cls,
        children=[
            # Header: title + icon badge
            html.Div(
                className="d-flex align-items-center justify-content-between mb-3",
                children=[
                    html.Span(
                        title,
                        style={
                            "fontSize": "0.84rem",
                            "fontWeight": "500",
                            "color": "var(--text-secondary)",
                        },
                    ),
                    html.Span(
                        html.I(className=icon_class),
                        style={
                            "width": "32px",
                            "height": "32px",
                            "borderRadius": "9px",
                            "background": badge_bg,
                            "color": badge_fg,
                            "border": "1px solid rgba(255, 255, 255, 0.08)",
                            "display": "inline-flex",
                            "alignItems": "center",
                            "justifyContent": "center",
                        },
                    ),
                ],
            ),
            # Value + unit display
            html.Div(
                className="d-flex align-items-baseline gap-2",
                children=[
                    html.Span(
                        value,
                        className="mono-value",
                        style={
                            "fontSize": "1.75rem",
                            "fontWeight": "600",
                            "color": "var(--text-primary)",
                            "lineHeight": "1.15",
                        },
                        **value_props,
                    ),
                    html.Span(
                        unit,
                        style={"fontSize": "0.85rem", "color": "var(--text-secondary)"},
                    )
                    if unit
                    else None,
                ],
            ),
            # Optional subtitle (e.g., "Est. at $0.15/kWh")
            html.Div(
                subtitle,
                className="mt-2",
                style={"fontSize": "0.75rem", "color": "var(--text-muted)"},
            )
            if subtitle
            else None,
        ],
    )
