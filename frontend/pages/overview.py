"""Page 1 — Overview (PZEM overall, 2 CT channels, and charts)."""

from __future__ import annotations

from typing import Any

import dash_bootstrap_components as dbc
from dash import dcc, html

from components.charts import build_ct_comparison_chart, build_pzem_power_chart
from components.device_card import build_ct_device_card
from components.metric_card import build_metric_card


def _find_circuit(reading: dict[str, Any] | None, circuit_id: str) -> dict[str, Any] | None:
    if not reading:
        return None
    for item in reading.get("circuits", []):
        if item.get("circuit_id") == circuit_id or item.get("id") == circuit_id:
            return item
    return None


def render_overview(
    telemetry_state: dict[str, Any],
    settings_data: dict[str, Any],
    recent_readings: list[dict[str, Any]],
    ct1_readings: list[dict[str, Any]],
    ct2_readings: list[dict[str, Any]],
) -> html.Div:
    reading = telemetry_state.get("reading")
    freshness = telemetry_state.get("freshness", "offline")
    is_stale = bool(telemetry_state.get("is_stale"))

    tariff = settings_data.get("tariff_per_kwh")
    currency = settings_data.get("currency_symbol", "$")
    d1_name = settings_data.get("device_1_name", "Device 1 (CT 1)")
    d2_name = settings_data.get("device_2_name", "Device 2 (CT 2)")

    voltage_str = f"{float(reading['voltage']):.1f}" if reading else "Unavailable"
    current_str = f"{float(reading['total_current']):.3f}" if reading else "Unavailable"
    power_str = f"{float(reading['total_power']):.1f}" if reading else "Unavailable"
    energy_val = float(reading["energy_kwh"]) if reading else None
    energy_str = f"{energy_val:.4f}" if energy_val is not None else "Unavailable"
    cost_str = (
        f"{currency}{energy_val * float(tariff):.3f}"
        if energy_val is not None and tariff is not None
        else "Unconfigured"
    )

    banner = None
    if is_stale:
        banner = html.Div(
            className="glass-panel warning-banner mb-4",
            children=[
                html.Strong("Stale Telemetry: "),
                html.Span(
                    telemetry_state.get("error")
                    or "Showing last valid reading while awaiting fresh ESP32 data."
                ),
            ],
        )
    elif not reading:
        banner = html.Div(
            className="glass-panel mb-4",
            children=[
                html.Strong("No Telemetry Yet: "),
                html.Span("Waiting for ESP32 readings via POST /api/telemetry."),
            ],
        )

    ct1 = _find_circuit(reading, "circuit_1")
    ct2 = _find_circuit(reading, "circuit_2")

    return html.Div(
        className="page-transition-wrap",
        children=[
            html.Div(
                className="d-flex flex-wrap align-items-end justify-content-between gap-2 mb-4",
                children=[
                    html.Div(
                        [
                            html.H2("Energy Overview", className="glass-heading mb-1", style={"fontSize": "2rem"}),
                            html.P(
                                "Your energy system at a glance.",
                                className="mb-0",
                                style={"color": "var(--text-secondary)"},
                            ),
                        ]
                    ),
                    html.Div(
                        className="d-flex align-items-center gap-2",
                        children=[
                            html.Span(
                                html.Span(
                                    f"Telemetry: {freshness.upper()}",
                                    id={"type": "live-freshness-label", "key": "main"},
                                ),
                                id={"type": "live-freshness-pill", "key": "main"},
                                className="status-pill neutral",
                            ),
                            html.Span(
                                f"{freshness.upper()}",
                                id={"type": "live-freshness-text", "key": "main"},
                                style={"fontSize": "0.75rem", "color": "var(--text-muted)"},
                            ),
                        ],
                    ),
                ],
            ),
            html.Div(
                id={"type": "live-banner", "key": "main"},
                children=[banner] if banner else [],
            ),
            html.H3("Overall Mains (PZEM-004T v3.0)", className="glass-heading mb-3", style={"fontSize": "1.2rem"}),
            dbc.Row(
                className="g-3 mb-4",
                children=[
                    dbc.Col(build_metric_card("Mains Voltage", voltage_str, "V" if reading else "", "PZEM-004T v3.0", "peach", "bi bi-lightning-charge", stagger_idx=0, metric_key="ov-voltage", is_fresh=(freshness == "fresh")), xs=12, sm=6, lg=4, xl=2),
                    dbc.Col(build_metric_card("Total Current", current_str, "A" if reading else "", "Whole-system load", "terracotta", "bi bi-speedometer2", stagger_idx=1, metric_key="ov-current", is_fresh=(freshness == "fresh")), xs=12, sm=6, lg=4, xl=2),
                    dbc.Col(build_metric_card("Total Power", power_str, "W" if reading else "", "Measured active power", "peach", "bi bi-plug", stagger_idx=2, metric_key="ov-power", is_fresh=(freshness == "fresh")), xs=12, sm=6, lg=4, xl=3),
                    dbc.Col(build_metric_card("Total Energy", energy_str, "kWh" if reading else "", "Accumulated PZEM", "success", "bi bi-battery-charging", stagger_idx=3, metric_key="ov-energy", is_fresh=(freshness == "fresh")), xs=12, sm=6, lg=6, xl=3),
                    dbc.Col(build_metric_card("Estimated Cost", cost_str, "", f"Est. at {currency}{tariff}/kWh" if tariff is not None else "Set tariff in Settings", "neutral", "bi bi-receipt", stagger_idx=4, metric_key="ov-cost"), xs=12, sm=12, lg=6, xl=2),
                ],
            ),
            html.H3("Monitored Devices (2 CT Channels)", className="glass-heading mb-3", style={"fontSize": "1.2rem"}),
            dbc.Row(
                className="g-4 mb-4",
                children=[
                    dbc.Col(
                        build_ct_device_card(
                            "circuit_1",
                            d1_name,
                            ct1,
                            clickable_id={"type": "ct-inspect-card", "circuit_id": "circuit_1"},
                        ),
                        xs=12,
                        md=6,
                    ),
                    dbc.Col(
                        build_ct_device_card(
                            "circuit_2",
                            d2_name,
                            ct2,
                            clickable_id={"type": "ct-inspect-card", "circuit_id": "circuit_2"},
                        ),
                        xs=12,
                        md=6,
                    ),
                ],
            ),
            dbc.Row(
                className="g-4 mb-4",
                children=[
                    dbc.Col(
                        html.Div(
                            className="glass-panel",
                            children=[dcc.Graph(id={"type": "live-chart", "key": "ov-pzem"}, figure=build_pzem_power_chart(recent_readings), config={"displayModeBar": False})],
                        ),
                        xs=12,
                        lg=6,
                    ),
                    dbc.Col(
                        html.Div(
                            className="glass-panel",
                            children=[dcc.Graph(id={"type": "live-chart", "key": "ov-ct"}, figure=build_ct_comparison_chart(ct1_readings, ct2_readings, d1_name, d2_name), config={"displayModeBar": False})],
                        ),
                        xs=12,
                        lg=6,
                    ),
                ],
            ),
        ],
    )
