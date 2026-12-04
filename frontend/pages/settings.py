"""Page 8 — Settings (Validated & persisted local JSON preferences)."""

from __future__ import annotations

from typing import Any

import dash_bootstrap_components as dbc
from dash import dcc, html


def render_settings(settings_data: dict[str, Any], health: dict[str, Any]) -> html.Div:
    return html.Div(
        className="page-transition-wrap",
        children=[
            html.H2("Settings", className="editorial-heading mb-1", style={"fontSize": "2.2rem"}),
            html.P(
                "Configure FastAPI endpoint, 2-CT display names, refresh cadence, and electricity tariff.",
                className="mb-4",
                style={"color": "var(--text-secondary)"},
            ),
            dbc.Row(
                className="g-4",
                children=[
                    dbc.Col(
                        xs=12,
                        lg=7,
                        children=[
                            html.Div(
                                className="editorial-card",
                                children=[
                                    html.H3("Dashboard Preferences", className="editorial-heading mb-3", style={"fontSize": "1.4rem"}),
                                    dbc.Row(
                                        className="g-3",
                                        children=[
                                            dbc.Col(
                                                xs=12,
                                                children=[
                                                    dbc.Label("FastAPI Backend URL"),
                                                    dbc.Input(
                                                        id="setting-backend-url",
                                                        type="url",
                                                        value=settings_data.get("backend_url", "http://127.0.0.1:8000"),
                                                    ),
                                                ],
                                            ),
                                            dbc.Col(
                                                xs=12,
                                                md=6,
                                                children=[
                                                    dbc.Label("Device 1 Name (CT Channel 1)"),
                                                    dbc.Input(
                                                        id="setting-device-1-name",
                                                        type="text",
                                                        value=settings_data.get("device_1_name", "Device 1 (CT 1)"),
                                                    ),
                                                ],
                                            ),
                                            dbc.Col(
                                                xs=12,
                                                md=6,
                                                children=[
                                                    dbc.Label("Device 2 Name (CT Channel 2)"),
                                                    dbc.Input(
                                                        id="setting-device-2-name",
                                                        type="text",
                                                        value=settings_data.get("device_2_name", "Device 2 (CT 2)"),
                                                    ),
                                                ],
                                            ),
                                            dbc.Col(
                                                xs=12,
                                                md=6,
                                                children=[
                                                    dbc.Label("Refresh Interval"),
                                                    dcc.Dropdown(
                                                        id="setting-refresh-ms",
                                                        options=[
                                                            {"label": "2 seconds", "value": 2000},
                                                            {"label": "5 seconds (Default)", "value": 5000},
                                                            {"label": "10 seconds", "value": 10000},
                                                            {"label": "30 seconds", "value": 30000},
                                                        ],
                                                        value=settings_data.get("refresh_interval_ms", 5000),
                                                        clearable=False,
                                                    ),
                                                ],
                                            ),
                                            dbc.Col(
                                                xs=12,
                                                md=6,
                                                children=[
                                                    dbc.Label("Stale Threshold (seconds)"),
                                                    dbc.Input(
                                                        id="setting-stale-s",
                                                        type="number",
                                                        min=5,
                                                        max=300,
                                                        value=settings_data.get("stale_threshold_s", 20),
                                                    ),
                                                ],
                                            ),
                                            dbc.Col(
                                                xs=12,
                                                md=6,
                                                children=[
                                                    dbc.Label("Electricity Tariff (per kWh)"),
                                                    dbc.Input(
                                                        id="setting-tariff",
                                                        type="number",
                                                        step="0.01",
                                                        min=0,
                                                        value=settings_data.get("tariff_per_kwh", 0.15),
                                                    ),
                                                ],
                                            ),
                                            dbc.Col(
                                                xs=12,
                                                md=6,
                                                children=[
                                                    dbc.Label("Currency Symbol"),
                                                    dbc.Input(
                                                        id="setting-currency",
                                                        type="text",
                                                        maxLength=4,
                                                        value=settings_data.get("currency_symbol", "$"),
                                                    ),
                                                ],
                                            ),
                                        ],
                                    ),
                                    html.Div(id="settings-inline-feedback", className="mt-3"),
                                    html.Button(
                                        "Save Settings",
                                        id="save-settings-btn",
                                        className="btn mt-3",
                                        style={
                                            "backgroundColor": "var(--accent-peach)",
                                            "color": "var(--text-primary)",
                                            "borderRadius": "12px",
                                            "fontWeight": "600",
                                            "padding": "10px 22px",
                                        },
                                        n_clicks=0,
                                    ),
                                ],
                            )
                        ],
                    ),
                    dbc.Col(
                        xs=12,
                        lg=5,
                        children=[
                            html.Div(
                                className="editorial-card h-100",
                                children=[
                                    html.H3("System Information", className="editorial-heading mb-3", style={"fontSize": "1.4rem"}),
                                    html.Div(f"Backend Status: {'Online' if health.get('backend_online') else 'Offline'}", className="mb-2 mono-value"),
                                    html.Div(f"Database: {health.get('database', 'unknown')}", className="mb-2 mono-value"),
                                    html.Div(f"Backend Version: {health.get('version', 'unknown')}", className="mb-3 mono-value"),
                                    html.Hr(style={"borderColor": "var(--border-subtle)"}),
                                    html.Div("Hardware Profile", style={"fontWeight": "600", "marginBottom": "6px"}),
                                    html.Ul(
                                        className="mb-0",
                                        style={"color": "var(--text-secondary)", "fontSize": "0.88rem"},
                                        children=[
                                            html.Li("1 × ESP32 WROOM-32 controller"),
                                            html.Li("2 × SCT-013 CT clamps (circuit_1, circuit_2)"),
                                            html.Li("1 × PZEM-004T v3.0 overall meter"),
                                            html.Li("4 × Independent 5V relay outputs"),
                                        ],
                                    ),
                                ],
                            )
                        ],
                    ),
                ],
            ),
        ],
    )
