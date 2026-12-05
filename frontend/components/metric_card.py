"""visionOS glassmorphism metric card component."""

from dash import html


def build_metric_card(
    title: str,
    value: str,
    unit: str = "",
    subtitle: str = "",
    accent: str = "teal",
    icon_class: str = "bi bi-lightning",
) -> html.Div:
    badge_bg = {
        "teal": "var(--accent-teal-soft)",
        "peach": "var(--accent-teal-soft)",
        "terracotta": "var(--status-warning-bg)",
        "success": "var(--status-success-bg)",
        "neutral": "var(--status-neutral-bg)",
    }.get(accent, "var(--accent-teal-soft)")

    badge_fg = {
        "teal": "var(--accent-teal)",
        "peach": "var(--accent-teal)",
        "terracotta": "var(--status-warning)",
        "success": "var(--status-success)",
        "neutral": "var(--text-secondary)",
    }.get(accent, "var(--accent-teal)")

    return html.Div(
        className="glass-panel interactive h-100",
        children=[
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
                            "width": "34px",
                            "height": "34px",
                            "borderRadius": "11px",
                            "background": badge_bg,
                            "color": badge_fg,
                            "border": "1px solid rgba(255, 255, 255, 0.14)",
                            "display": "inline-flex",
                            "alignItems": "center",
                            "justifyContent": "center",
                        },
                    ),
                ],
            ),
            html.Div(
                className="d-flex align-items-baseline gap-2",
                children=[
                    html.Span(
                        value,
                        className="mono-value",
                        style={
                            "fontSize": "1.8rem",
                            "fontWeight": "600",
                            "color": "var(--text-primary)",
                            "lineHeight": "1.15",
                        },
                    ),
                    html.Span(
                        unit,
                        style={"fontSize": "0.88rem", "color": "var(--text-secondary)"},
                    )
                    if unit
                    else None,
                ],
            ),
            html.Div(
                subtitle,
                className="mt-2",
                style={"fontSize": "0.78rem", "color": "var(--text-muted)"},
            )
            if subtitle
            else None,
        ],
    )
