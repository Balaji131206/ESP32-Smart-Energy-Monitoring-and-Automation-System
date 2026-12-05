"""Page 3 — Analytics (real historical readings, 2-CT comparison, estimated cost)."""

from __future__ import annotations

from typing import Any

import dash_bootstrap_components as dbc
from dash import dcc, html

from components.charts import build_ct_comparison_chart, build_pzem_power_chart
from components.metric_card import build_metric_card
from services.analytics_service import summarize_readings


def render_analytics(
    readings: list[dict[str, Any]],
    ct1_readings: list[dict[str, Any]],
    ct2_readings: list[dict[str, Any]],
    settings_data: dict[str, Any],
    active_period: str = "daily",
) -> html.Div:
    tariff = settings_data.get("tariff_per_kwh")
    currency = settings_data.get("currency_symbol", "$")
    d1_name = settings_data.get("device_1_name", "Device 1 (CT 1)")
    d2_name = settings_data.get("device_2_name", "Device 2 (CT 2)")

    summary = summarize_readings(readings, tariff_per_kwh=tariff)
    has_data = summary["has_data"]

    peak_str = f"{summary['peak_power_w']:.1f}" if summary["peak_power_w"] is not None else "No data"
    avg_str = f"{summary['avg_power_w']:.1f}" if summary["avg_power_w"] is not None else "No data"
    energy_str = f"{summary['energy_span_kwh']:.4f}" if summary["energy_span_kwh"] is not None else "No data"
    cost_str = (
        f"{currency}{summary['estimated_cost']:.3f}"
        if summary["estimated_cost"] is not None
        else "Unavailable"
    )

    tabs = dbc.Tabs(
        id="analytics-period-tabs",
        active_tab=active_period,
        className="mb-4",
        children=[
            dbc.Tab(label="Daily", tab_id="daily"),
            dbc.Tab(label="Weekly", tab_id="weekly"),
            dbc.Tab(label="Monthly", tab_id="monthly"),
        ],
    )

    return html.Div(
        className="page-transition-wrap",
        children=[
            html.Div(
                className="d-flex flex-wrap align-items-end justify-content-between gap-2 mb-3",
                children=[
                    html.Div(
                        [
                            html.H2("Analytics", className="glass-heading mb-1", style={"fontSize": "2rem"}),
                            html.P(
                                "Historical PZEM trends and Device 1 vs Device 2 comparison derived strictly from stored readings.",
                                className="mb-0",
                                style={"color": "var(--text-secondary)"},
                            ),
                        ]
                    ),
                    html.Span(f"Samples: {summary['count']}", className="status-pill neutral"),
                ],
            ),
            tabs,
            dbc.Row(
                className="g-3 mb-4",
                children=[
                    dbc.Col(build_metric_card("Peak PZEM Power", peak_str, "W" if has_data else "", "Observed max", "terracotta", stagger_idx=0), xs=12, sm=6, xl=3),
                    dbc.Col(build_metric_card("Average PZEM Power", avg_str, "W" if has_data else "", "Observed mean", "peach", stagger_idx=1), xs=12, sm=6, xl=3),
                    dbc.Col(build_metric_card("Energy Span", energy_str, "kWh" if has_data else "", "Stored reading delta", "success", stagger_idx=2), xs=12, sm=6, xl=3),
                    dbc.Col(build_metric_card("Estimated Cost", cost_str, "", f"Est. at {currency}{tariff}/kWh" if tariff is not None else "Set tariff in Settings", "neutral", stagger_idx=3), xs=12, sm=6, xl=3),
                ],
            ),
            dbc.Row(
                className="g-4",
                children=[
                    dbc.Col(
                        html.Div(
                            className="glass-panel",
                            children=[dcc.Graph(figure=build_pzem_power_chart(readings, "Historical PZEM Power (W)"), config={"displayModeBar": False})],
                        ),
                        xs=12,
                        lg=6,
                    ),
                    dbc.Col(
                        html.Div(
                            className="glass-panel",
                            children=[dcc.Graph(figure=build_ct_comparison_chart(ct1_readings, ct2_readings, d1_name, d2_name, "Device 1 vs Device 2 (Estimated W)"), config={"displayModeBar": False})],
                        ),
                        xs=12,
                        lg=6,
                    ),
                ],
            ),
        ],
    )
