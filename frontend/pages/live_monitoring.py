"""Page 2 — Live Monitoring (5-second real-time updates)."""

from __future__ import annotations

from typing import Any

import dash_bootstrap_components as dbc
from dash import dcc, html

from components.charts import build_pzem_power_chart, build_voltage_current_chart
from components.device_card import build_ct_device_card
from components.metric_card import build_metric_card


def _find_circuit(reading: dict[str, Any] | None, circuit_id: str) -> dict[str, Any] | None:
    if not reading:
        return None
    for item in reading.get("circuits", []):
        if item.get("circuit_id") == circuit_id or item.get("id") == circuit_id:
            return item
    return None


def render_live_monitoring(
    telemetry_state: dict[str, Any],
    settings_data: dict[str, Any],
    recent_readings: list[dict[str, Any]],
) -> html.Div:
    reading = telemetry_state.get("reading")
    freshness = telemetry_state.get("freshness", "offline")
    d1_name = settings_data.get("device_1_name", "Device 1 (CT 1)")
    d2_name = settings_data.get("device_2_name", "Device 2 (CT 2)")

    pill_map = {
        "fresh": ("Fresh Telemetry (5s)", "online", True),
        "stale": ("Stale Telemetry — Preserving Last Valid", "warning", False),
        "no_data": ("No Readings Stored", "neutral", False),
        "offline": ("Offline / Unavailable", "offline", False),
    }
    label, cls, pulse = pill_map.get(freshness, ("Offline", "offline", False))

    ct1 = _find_circuit(reading, "circuit_1")
    ct2 = _find_circuit(reading, "circuit_2")

    rows = []
    for r in recent_readings[:10]:
        rows.append(
            html.Tr(
                [
                    html.Td(r.get("reading_id", ""), className="mono-value"),
                    html.Td(r.get("received_at", "")[:19].replace("T", " "), className="mono-value"),
                    html.Td(f"{float(r['voltage']):.1f} V", className="mono-value"),
                    html.Td(f"{float(r['total_current']):.3f} A", className="mono-value"),
                    html.Td(f"{float(r['total_power']):.1f} W", className="mono-value"),
                    html.Td(f"{float(r['energy_kwh']):.5f} kWh", className="mono-value"),
                ]
            )
        )

    table_block = (
        dbc.Table(
            [
                html.Thead(html.Tr([html.Th("Reading ID"), html.Th("Received (UTC)"), html.Th("Voltage"), html.Th("Current"), html.Th("PZEM Power"), html.Th("Energy")])),
                html.Tbody(rows, id={"type": "live-tbody", "key": "main"}),
            ],
            responsive=True,
            hover=True,
            className="mb-0 align-middle",
            style={"fontSize": "0.86rem"},
        )
        if rows
        else html.P("No readings recorded yet.", className="mb-0", style={"color": "var(--text-muted)"})
    )

    return html.Div(
        className="page-transition-wrap",
        children=[
            html.Div(
                className="d-flex flex-wrap align-items-center justify-content-between gap-2 mb-4",
                children=[
                    html.Div(
                        [
                            html.H2("Live Monitoring", className="glass-heading mb-1", style={"fontSize": "2rem"}),
                            html.P(
                                "Real-time control-room monitoring of energy system.",
                                className="mb-0",
                                style={"color": "var(--text-secondary)"},
                            ),
                        ]
                    ),
                    html.Span(
                        [
                            html.Span(className="status-dot fresh-pulse-dot" if pulse else "status-dot"),
                            html.Span(label, id={"type": "live-freshness-label", "key": "main"}),
                        ],
                        id={"type": "live-freshness-pill", "key": "main"},
                        className=f"status-pill {cls}",
                    ),
                ],
            ),
            html.H3("Overall PZEM-004T v3.0 Live", className="glass-heading mb-3", style={"fontSize": "1.2rem"}),
            dbc.Row(
                className="g-3 mb-4",
                children=[
                    dbc.Col(build_metric_card("Voltage", f"{float(reading['voltage']):.1f}" if reading else "Unavailable", "V" if reading else "", "PZEM-004T v3.0", "peach", stagger_idx=0, metric_key="live-voltage", is_fresh=(freshness == "fresh")), xs=12, sm=6, xl=3),
                    dbc.Col(build_metric_card("Total Current", f"{float(reading['total_current']):.3f}" if reading else "Unavailable", "A" if reading else "", "Overall mains", "terracotta", stagger_idx=1, metric_key="live-current", is_fresh=(freshness == "fresh")), xs=12, sm=6, xl=3),
                    dbc.Col(build_metric_card("Total Power", f"{float(reading['total_power']):.1f}" if reading else "Unavailable", "W" if reading else "", "Measured active power", "peach", stagger_idx=2, metric_key="live-power", is_fresh=(freshness == "fresh")), xs=12, sm=6, xl=3),
                    dbc.Col(build_metric_card("Energy", f"{float(reading['energy_kwh']):.5f}" if reading else "Unavailable", "kWh" if reading else "", "Accumulated", "success", stagger_idx=3, metric_key="live-energy", is_fresh=(freshness == "fresh")), xs=12, sm=6, xl=3),
                ],
            ),
            html.H3("Active CT Channels (2)", className="glass-heading mb-3", style={"fontSize": "1.2rem"}),
            dbc.Row(
                className="g-4 mb-4",
                children=[
                    dbc.Col(build_ct_device_card("circuit_1", d1_name, ct1, expandable_details=True), xs=12, md=6),
                    dbc.Col(build_ct_device_card("circuit_2", d2_name, ct2, expandable_details=True), xs=12, md=6),
                ],
            ),
            dbc.Row(
                className="g-4 mb-4",
                children=[
                    dbc.Col(html.Div(className="glass-panel", children=[dcc.Graph(id={"type": "live-chart", "key": "live-pzem"}, figure=build_pzem_power_chart(recent_readings, "Live PZEM Power (W)"), config={"displayModeBar": False})]), xs=12, lg=6),
                    dbc.Col(html.Div(className="glass-panel", children=[dcc.Graph(id={"type": "live-chart", "key": "live-voltage"}, figure=build_voltage_current_chart(recent_readings), config={"displayModeBar": False})]), xs=12, lg=6),
                ],
            ),
            html.Div(
                className="glass-panel",
                children=[
                    html.H3("Latest Readings", className="glass-heading mb-3", style={"fontSize": "1.2rem"}),
                    table_block,
                ],
            ),
        ],
    )
