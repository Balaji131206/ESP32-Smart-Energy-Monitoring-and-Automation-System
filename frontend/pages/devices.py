"""Page 7 — Devices (1 ESP32, 2 CT Channels, 1 PZEM-004T v3.0, 4 Relays)."""

from __future__ import annotations

from typing import Any

import dash_bootstrap_components as dbc
from dash import html


def render_devices(
    devices: list[dict[str, Any]],
    telemetry_state: dict[str, Any],
    settings_data: dict[str, Any],
) -> html.Div:
    d1_name = settings_data.get("device_1_name", "Device 1 (CT 1)")
    d2_name = settings_data.get("device_2_name", "Device 2 (CT 2)")
    freshness = telemetry_state.get("freshness", "offline")

    esp = devices[0] if devices else None
    esp_id = esp.get("device_id") if esp else "ESP32_001"
    esp_status = esp.get("device_status") if esp else "Unavailable"
    esp_seen = (esp.get("last_seen") or "Unavailable")[:19].replace("T", " ") if esp else "Unavailable"

    hardware_cards = [
        ("ESP32-WROOM-32 Controller", esp_id, f"Status: {esp_status} ({freshness})", f"Last seen: {esp_seen}"),
        (d1_name, "circuit_1 (SCT-013 CT Clamp 1)", "ADC1 Pin: GPIO 32 (Provisional)", "Active CT channel 1"),
        (d2_name, "circuit_2 (SCT-013 CT Clamp 2)", "ADC1 Pin: GPIO 33 (Provisional)", "Active CT channel 2"),
        ("PZEM-004T v3.0 Energy Meter", "UART2 (GPIO 16/17)", "Overall voltage, current, power, energy", "Whole-system meter"),
        ("4× 5V Relay Outputs", "relay_1 .. relay_4", "GPIOs 18, 19, 23, 25 (Provisional)", "Monitoring-only in Phase 3"),
    ]

    cols = [
        dbc.Col(
            xs=12,
            md=6,
            children=[
                html.Div(
                    className=f"glass-panel interactive h-100 stagger-item stagger-{min(idx, 6)}",
                    children=[
                        html.Span(sub, style={"fontSize": "0.75rem", "fontWeight": "600", "color": "var(--accent-teal)"}),
                        html.H3(title, className="glass-heading mt-1 mb-2", style={"fontSize": "1.25rem"}),
                        html.Div(detail1, className="mono-value", style={"fontSize": "0.84rem"}),
                        html.Div(detail2, className="mt-1", style={"fontSize": "0.82rem", "color": "var(--text-secondary)"}),
                    ],
                )
            ],
        )
        for idx, (title, sub, detail1, detail2) in enumerate(hardware_cards)
    ]

    return html.Div(
        className="page-transition-wrap",
        children=[
            html.H2("Devices & Hardware", className="glass-heading mb-1", style={"fontSize": "2rem"}),
            html.P(
                "Registered hardware inventory: 1 ESP32, 2 active CT clamps, 1 PZEM-004T v3.0, and 4 relays.",
                className="mb-4",
                style={"color": "var(--text-secondary)"},
            ),
            dbc.Row(className="g-4", children=cols),
        ],
    )
