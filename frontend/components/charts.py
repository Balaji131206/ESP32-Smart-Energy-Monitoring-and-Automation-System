"""Translucent glassmorphism Plotly chart builders (refined teal & warm-white palette)."""

from __future__ import annotations

from typing import Any

import plotly.graph_objects as go


def _base_layout(title: str, y_title: str, ui_rev: str = "chart") -> dict[str, Any]:
    return {
        "uirevision": ui_rev,
        "title": {
            "text": title,
            "font": {"family": "Inter, sans-serif", "size": 17, "color": "rgba(255, 255, 255, 0.94)"},
        },
        "paper_bgcolor": "rgba(0,0,0,0)",
        "plot_bgcolor": "rgba(0,0,0,0)",
        "font": {"family": "Inter, sans-serif", "color": "rgba(255, 255, 255, 0.72)", "size": 12},
        "margin": {"l": 48, "r": 20, "t": 48, "b": 40},
        "xaxis": {"gridcolor": "rgba(255, 255, 255, 0.09)", "zeroline": False},
        "yaxis": {"title": y_title, "gridcolor": "rgba(255, 255, 255, 0.09)", "zeroline": False},
        "legend": {
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "right",
            "x": 1,
            "font": {"color": "rgba(255, 255, 255, 0.80)"},
        },
        "hovermode": "x unified",
        "hoverlabel": {
            "bgcolor": "rgba(22, 25, 32, 0.90)",
            "bordercolor": "rgba(79, 209, 197, 0.45)",
            "font": {"color": "#FFFFFF"},
        },
        "transition": {"duration": 260, "easing": "cubic-in-out"},
    }


def build_empty_chart(title: str, message: str = "No telemetry readings available yet") -> go.Figure:
    fig = go.Figure()
    fig.update_layout(**_base_layout(title, ""))
    fig.add_annotation(
        text=message,
        xref="paper",
        yref="paper",
        x=0.5,
        y=0.5,
        showarrow=False,
        font={"size": 13, "color": "rgba(255, 255, 255, 0.52)"},
    )
    return fig


def build_pzem_power_chart(readings: list[dict[str, Any]], title: str = "Overall PZEM Power (W)") -> go.Figure:
    if not readings:
        return build_empty_chart(title)

    ordered = list(reversed(readings))
    xs = [r.get("received_at", "")[:19].replace("T", " ") for r in ordered]
    ys = [float(r["total_power"]) for r in ordered]

    fig = go.Figure(
        data=[
            go.Scatter(
                x=xs,
                y=ys,
                name="PZEM Total Power (W)",
                mode="lines+markers",
                line={"color": "#4FD1C5", "width": 2.5, "shape": "spline"},
                marker={"size": 5, "color": "#FFFFFF"},
                fill="tozeroy",
                fillcolor="rgba(79, 209, 197, 0.16)",
            )
        ]
    )
    fig.update_layout(**_base_layout(title, "Watts (W)", ui_rev="pzem-power"))
    return fig


def build_ct_comparison_chart(
    ct1_readings: list[dict[str, Any]],
    ct2_readings: list[dict[str, Any]],
    device_1_name: str = "Device 1 (CT 1)",
    device_2_name: str = "Device 2 (CT 2)",
    title: str = "CT Channel Comparison (Estimated W)",
) -> go.Figure:
    if not ct1_readings and not ct2_readings:
        return build_empty_chart(title)

    c1_ord = list(reversed(ct1_readings))
    c2_ord = list(reversed(ct2_readings))

    fig = go.Figure()
    if c1_ord:
        fig.add_trace(
            go.Scatter(
                x=[r.get("received_at", "")[:19].replace("T", " ") for r in c1_ord],
                y=[float(r["power"]) for r in c1_ord],
                name=f"{device_1_name} (Est. W)",
                mode="lines",
                line={"color": "#4FD1C5", "width": 2.3},
            )
        )
    if c2_ord:
        fig.add_trace(
            go.Scatter(
                x=[r.get("received_at", "")[:19].replace("T", " ") for r in c2_ord],
                y=[float(r["power"]) for r in c2_ord],
                name=f"{device_2_name} (Est. W)",
                mode="lines",
                line={"color": "rgba(255, 255, 255, 0.78)", "width": 2.3, "dash": "dot"},
            )
        )
    fig.update_layout(**_base_layout(title, "Estimated Watts (W)", ui_rev="ct-compare"))
    return fig


def build_voltage_current_chart(readings: list[dict[str, Any]]) -> go.Figure:
    if not readings:
        return build_empty_chart("PZEM Voltage (V) & Total Current (A)")

    ordered = list(reversed(readings))
    xs = [r.get("received_at", "")[:19].replace("T", " ") for r in ordered]
    volts = [float(r["voltage"]) for r in ordered]
    amps = [float(r["total_current"]) for r in ordered]

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=xs,
            y=volts,
            name="Voltage (V)",
            mode="lines",
            line={"color": "rgba(255, 255, 255, 0.85)", "width": 2.2},
            yaxis="y",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=xs,
            y=amps,
            name="Total Current (A)",
            mode="lines",
            line={"color": "#4FD1C5", "width": 2.2},
            yaxis="y2",
        )
    )
    layout = _base_layout("PZEM Voltage (V) & Total Current (A)", "Voltage (V)", ui_rev="voltage-current")
    layout["yaxis2"] = {
        "title": "Current (A)",
        "overlaying": "y",
        "side": "right",
        "gridcolor": "rgba(0,0,0,0)",
    }
    fig.update_layout(**layout)
    return fig
