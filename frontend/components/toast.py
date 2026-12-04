"""Top-right toast notification component."""

from dash import html


def build_toast_item(title: str, message: str, variant: str = "success") -> html.Div:
    return html.Div(
        className=f"toast-item {variant}",
        role="status",
        children=[
            html.Div(
                title,
                style={"fontWeight": "600", "fontSize": "0.88rem", "color": "var(--text-primary)"},
            ),
            html.Div(
                message,
                style={"fontSize": "0.82rem", "color": "var(--text-secondary)", "marginTop": "2px"},
            ),
        ],
    )


def build_toast_container() -> html.Div:
    return html.Div(id="toast-stack", className="toast-stack", **{"aria-live": "polite"})
