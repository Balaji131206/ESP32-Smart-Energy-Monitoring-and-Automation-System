"""Editorial metric card component."""

from dash import html


def build_metric_card(
    title: str,
    value: str,
    unit: str = "",
    subtitle: str = "",
    accent: str = "peach",
    icon_class: str = "bi bi-lightning",
) -> html.Div:
    badge_bg = {
        "peach": "var(--accent-peach-soft)",
        "terracotta": "#f7eae4",
        "success": "var(--status-success-bg)",
        "neutral": "var(--bg-secondary)",
    }.get(accent, "var(--accent-peach-soft)")

    badge_fg = {
        "peach": "var(--accent-brown)",
        "terracotta": "var(--accent-terracotta)",
        "success": "var(--status-success)",
        "neutral": "var(--text-secondary)",
    }.get(accent, "var(--accent-brown)")

    return html.Div(
        className="editorial-card interactive h-100",
        children=[
            html.Div(
                className="d-flex align-items-center justify-content-between mb-3",
                children=[
                    html.Span(
                        title,
                        style={
                            "fontSize": "0.84rem",
                            "fontWeight": "600",
                            "color": "var(--text-secondary)",
                        },
                    ),
                    html.Span(
                        html.I(className=icon_class),
                        style={
                            "width": "34px",
                            "height": "34px",
                            "borderRadius": "10px",
                            "background": badge_bg,
                            "color": badge_fg,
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
                            "fontSize": "1.85rem",
                            "fontWeight": "600",
                            "color": "var(--text-primary)",
                            "lineHeight": "1.15",
                        },
                    ),
                    html.Span(
                        unit,
                        style={"fontSize": "0.9rem", "color": "var(--text-secondary)"},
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
