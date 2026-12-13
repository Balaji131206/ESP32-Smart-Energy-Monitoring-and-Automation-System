"""Page 7 — Devices (1 ESP32, 2 CT Channels, 1 PZEM-004T v3.0)."""

from __future__ import annotations

from typing import Any

import dash_bootstrap_components as dbc
from dash import html

from services.reading_service import parse_iso_utc


def render_devices(
    devices: list[dict[str, Any]],
    telemetry_state: dict[str, Any],
    settings_data: dict[str, Any],
    device_error: str | None = None,
) -> html.Div:
    d1_name = settings_data.get("device_1_name", "Device 1 (CT 1)")
    d2_name = settings_data.get("device_2_name", "Device 2 (CT 2)")
    freshness = telemetry_state.get("freshness", "offline")

    esp = next((d for d in devices if d.get("device_id") == "ESP32_001"), None)
    if esp is None and devices:
        esp = devices[0]

    esp_id = esp.get("device_id") if esp else "ESP32_001"
    if device_error:
        esp_status = f"API Error ({device_error})"
        esp_seen = "Unavailable"
    elif esp:
        raw_status = str(esp.get("device_status") or "").strip().lower()
        if raw_status == "online":
            esp_status = "ONLINE"
        elif raw_status == "offline":
            esp_status = "OFFLINE"
        else:
            esp_status = raw_status.upper() if raw_status else "Unavailable"
        raw_seen = esp.get("last_seen")
        parsed_seen = parse_iso_utc(raw_seen)
        esp_seen = (
            parsed_seen.strftime("%Y-%m-%d %H:%M:%S %Z")
            if parsed_seen is not None
            else (str(raw_seen)[:19].replace("T", " ") if raw_seen else "Unavailable")
        )
    else:
        esp_status = "Unavailable"
        esp_seen = "Unavailable"

    hardware_cards = [
        ("ESP32-WROOM-32 Controller", esp_id, f"Status: {esp_status} (telemetry: {freshness})", f"Last seen: {esp_seen}"),
        (d1_name, "circuit_1 (SCT-013 CT Clamp 1)", "ADC1 Pin: GPIO 32 (Provisional)", "Active CT channel 1"),
        (d2_name, "circuit_2 (SCT-013 CT Clamp 2)", "ADC1 Pin: GPIO 33 (Provisional)", "Active CT channel 2"),
        ("PZEM-004T v3.0 Energy Meter", "UART2 (GPIO 16/17)", "Overall voltage, current, power, energy", "Whole-system meter"),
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
                "Registered hardware inventory: 1 ESP32, 2 active CT clamps, and 1 PZEM-004T v3.0.",
                className="mb-4",
                style={"color": "var(--text-secondary)"},
            ),
            dbc.Row(className="g-4", children=cols),
        ],
    )
