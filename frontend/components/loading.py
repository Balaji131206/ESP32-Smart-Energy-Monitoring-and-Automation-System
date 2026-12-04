"""Skeleton loading cards with subtle shimmer."""

from dash import html


def build_skeleton_card(height: str = "130px") -> html.Div:
    return html.Div(
        className="editorial-card",
        children=[
            html.Div(className="skeleton-block mb-3", style={"height": "14px", "width": "42%"}),
            html.Div(className="skeleton-block", style={"height": height, "width": "100%"}),
        ],
    )
