"""Plotly Dash application shell — Phase 3 Milestone 1."""

from __future__ import annotations

import os
from typing import Any

import dash_bootstrap_components as dbc
from dash import ALL, Dash, Input, Output, State, callback_context, dcc, html

from components.drawer import build_detail_drawer
from components.loading import build_skeleton_card
from components.sidebar import ROUTE_META, build_sidebar
from components.toast import build_toast_container, build_toast_item
from components.topbar import build_status_pill, build_topbar
from api.client import BackendApiClient
from pages.alerts import render_alerts
from pages.analytics import render_analytics
from pages.automation import render_automation
from pages.devices import render_devices
from pages.live_monitoring import render_live_monitoring
from pages.overview import render_overview
from pages.relay_control import render_relay_control
from pages.settings import render_settings
from services.alert_service import fetch_alerts
from services.device_service import fetch_devices, fetch_health
from services.reading_service import (
    fetch_circuit_readings,
    fetch_latest_with_fallback,
    fetch_readings,
)
from services.relay_service import fetch_relay_history, fetch_relays
from services.settings_service import DashboardSettings, load_settings, save_settings

GOOGLE_FONTS_URL = (
    "https://fonts.googleapis.com/css2?"
    "family=Inter:wght@400;500;600;700&"
    "family=JetBrains+Mono:wght@400;500;600&display=swap"
)


def _build_milestone1_placeholder(pathname: str) -> html.Div:
    title, _ = ROUTE_META.get(pathname, ("Overview", "Dashboard / Overview"))
    return html.Div(
        className="page-transition-wrap",
        children=[
            html.Div(
                className="editorial-card mb-4",
                children=[
                    html.Div(
                        className="d-flex flex-wrap align-items-center justify-content-between gap-3",
                        children=[
                            html.Div(
                                children=[
                                    html.Span(
                                        "PHASE 3 — MILESTONE 1 SHELL",
                                        style={
                                            "fontSize": "0.72rem",
                                            "fontWeight": "600",
                                            "letterSpacing": "0.08em",
                                            "color": "var(--accent-terracotta)",
                                        },
                                    ),
                                    html.H2(
                                        f"{title} Workspace",
                                        className="editorial-heading mt-1 mb-1",
                                        style={"fontSize": "2.1rem"},
                                    ),
                                    html.P(
                                        "Warm editorial light design system, sliding sidebar, "
                                        "right-side detail drawer, and motion primitives are active. "
                                        "Live FastAPI data integration begins in Milestone 2.",
                                        className="mb-0",
                                        style={"color": "var(--text-secondary)", "maxWidth": "680px"},
                                    ),
                                ]
                            ),
                            html.Button(
                                "Inspect Sample Drawer",
                                id="demo-open-drawer-btn",
                                className="btn",
                                style={
                                    "backgroundColor": "var(--accent-peach)",
                                    "color": "var(--text-primary)",
                                    "borderRadius": "12px",
                                    "fontWeight": "600",
                                    "padding": "10px 18px",
                                },
                                n_clicks=0,
                            ),
                        ],
                    )
                ],
            ),
            dbc.Row(
                className="g-4",
                children=[
                    dbc.Col(build_skeleton_card("110px"), xs=12, md=6, xl=4),
                    dbc.Col(build_skeleton_card("110px"), xs=12, md=6, xl=4),
                    dbc.Col(build_skeleton_card("110px"), xs=12, md=12, xl=4),
                ],
            ),
        ],
    )


def create_app() -> Dash:
    initial_settings = load_settings()
    app = Dash(
        __name__,
        external_stylesheets=[dbc.themes.BOOTSTRAP, dbc.icons.BOOTSTRAP, GOOGLE_FONTS_URL],
        suppress_callback_exceptions=True,
        title="Smart Energy Monitor — visionOS Glass Dashboard",
        meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"}],
    )

    app.layout = html.Div(
        id="app-shell",
        className="app-shell",
        children=[
            dcc.Location(id="url", refresh=False),
            dcc.Interval(
                id="live-refresh-interval",
                interval=initial_settings.refresh_interval_ms,
                n_intervals=0,
            ),
            dcc.Store(id="settings-store", data=initial_settings.model_dump()),
            dcc.Store(id="health-store", data={"backend_online": False, "database": "checking"}),
            dcc.Store(id="telemetry-store", data={"has_data": False, "freshness": "offline", "reading": None}),
            dcc.Store(id="sidebar-collapsed-store", data=False),
            dcc.Store(id="mobile-drawer-store", data=False),
            dcc.Store(id="detail-drawer-store", data={"open": False, "title": "Details", "body": ""}),
            html.Div(id="mobile-backdrop", className="mobile-backdrop", n_clicks=0),
            build_sidebar("/"),
            html.Div(
                className="app-main",
                children=[
                    build_topbar("/"),
                    html.Main(
                        id="page-content",
                        className="app-content",
                        children=_build_milestone1_placeholder("/"),
                    ),
                ],
            ),
            build_detail_drawer(),
            build_toast_container(),
        ],
    )

    @app.callback(
        Output("sidebar-collapsed-store", "data"),
        Input("sidebar-collapse-btn", "n_clicks"),
        State("sidebar-collapsed-store", "data"),
        prevent_initial_call=True,
    )
    def toggle_sidebar_collapse(n_clicks: int, collapsed: bool) -> bool:
        if not n_clicks:
            return collapsed
        return not collapsed

    @app.callback(
        Output("mobile-drawer-store", "data"),
        Input("mobile-menu-btn", "n_clicks"),
        Input("mobile-backdrop", "n_clicks"),
        Input("url", "pathname"),
        State("mobile-drawer-store", "data"),
        prevent_initial_call=True,
    )
    def handle_mobile_drawer(
        _menu_clicks: int, _backdrop_clicks: int, _pathname: str, is_open: bool
    ) -> bool:
        trigger = callback_context.triggered_id
        if trigger == "mobile-menu-btn":
            return not is_open
        return False

    @app.callback(
        Output("app-shell", "className"),
        Output("mobile-backdrop", "className"),
        Input("sidebar-collapsed-store", "data"),
        Input("mobile-drawer-store", "data"),
    )
    def sync_shell_classes(collapsed: bool, mobile_open: bool) -> tuple[str, str]:
        shell_classes = ["app-shell"]
        if collapsed:
            shell_classes.append("sidebar-collapsed")
        if mobile_open:
            shell_classes.append("mobile-drawer-open")
        backdrop_cls = "mobile-backdrop open" if mobile_open else "mobile-backdrop"
        return " ".join(shell_classes), backdrop_cls

    @app.callback(
        Output("page-content", "children"),
        Output("topbar-title", "children"),
        Output("topbar-breadcrumb", "children"),
        Output({"type": "sidebar-nav-link", "href": ALL}, "className"),
        Input("url", "pathname"),
        Input("telemetry-store", "data"),
        State("settings-store", "data"),
        State("health-store", "data"),
        State({"type": "sidebar-nav-link", "href": ALL}, "id"),
    )
    def render_route(
        pathname: str,
        telemetry_state: dict[str, Any],
        settings_data: dict[str, Any],
        health_data: dict[str, Any],
        nav_ids: list[dict[str, Any]],
    ) -> tuple[Any, str, str, list[str]]:
        path = pathname if pathname in ROUTE_META else "/"
        title, breadcrumb = ROUTE_META[path]
        nav_classes = [
            "nav-item-link active" if item["href"] == path else "nav-item-link"
            for item in nav_ids
        ]

        base_url = (settings_data or {}).get("backend_url", "http://127.0.0.1:8000")
        client = BackendApiClient(base_url=base_url)
        is_route_change = callback_context.triggered_id in (None, "url")

        def _wrap(node: Any) -> Any:
            if not is_route_change and hasattr(node, "className"):
                node.className = ""
            return node

        if path == "/":
            r_res = fetch_readings(client, limit=25)
            c1_res = fetch_circuit_readings(client, "circuit_1", limit=25)
            c2_res = fetch_circuit_readings(client, "circuit_2", limit=25)
            a_res = fetch_alerts(client, limit=5)
            content = render_overview(
                telemetry_state=telemetry_state or {},
                settings_data=settings_data or {},
                recent_readings=(r_res.data or {}).get("items", []) if r_res.ok else [],
                ct1_readings=c1_res.data if c1_res.ok and isinstance(c1_res.data, list) else [],
                ct2_readings=c2_res.data if c2_res.ok and isinstance(c2_res.data, list) else [],
                alerts=a_res.data if a_res.ok and isinstance(a_res.data, list) else [],
            )
            return _wrap(content), title, breadcrumb, nav_classes

        if path == "/live":
            r_res = fetch_readings(client, limit=25)
            content = render_live_monitoring(
                telemetry_state=telemetry_state or {},
                settings_data=settings_data or {},
                recent_readings=(r_res.data or {}).get("items", []) if r_res.ok else [],
            )
            return _wrap(content), title, breadcrumb, nav_classes

        if path == "/analytics":
            r_res = fetch_readings(client, limit=100)
            c1_res = fetch_circuit_readings(client, "circuit_1", limit=100)
            c2_res = fetch_circuit_readings(client, "circuit_2", limit=100)
            content = render_analytics(
                readings=(r_res.data or {}).get("items", []) if r_res.ok else [],
                ct1_readings=c1_res.data if c1_res.ok and isinstance(c1_res.data, list) else [],
                ct2_readings=c2_res.data if c2_res.ok and isinstance(c2_res.data, list) else [],
                settings_data=settings_data or {},
            )
            return _wrap(content), title, breadcrumb, nav_classes

        if path == "/relays":
            rel_res = fetch_relays(client)
            relays = rel_res.data if rel_res.ok and isinstance(rel_res.data, list) else []
            histories = {}
            for i in range(1, 5):
                rid = f"relay_{i}"
                h_res = fetch_relay_history(client, rid, limit=5)
                histories[rid] = h_res.data if h_res.ok and isinstance(h_res.data, list) else []
            return _wrap(render_relay_control(relays, histories)), title, breadcrumb, nav_classes

        if path == "/automation":
            return _wrap(render_automation()), title, breadcrumb, nav_classes

        if path == "/alerts":
            a_res = fetch_alerts(client, limit=50)
            alerts = a_res.data if a_res.ok and isinstance(a_res.data, list) else []
            return _wrap(render_alerts(alerts)), title, breadcrumb, nav_classes

        if path == "/devices":
            d_res = fetch_devices(client)
            devices = d_res.data if d_res.ok and isinstance(d_res.data, list) else []
            return _wrap(render_devices(devices, telemetry_state or {}, settings_data or {})), title, breadcrumb, nav_classes

        return _wrap(render_settings(settings_data or {}, health_data or {})), title, breadcrumb, nav_classes

    @app.callback(
        Output("detail-drawer-store", "data"),
        Input({"type": "ct-inspect-card", "circuit_id": ALL}, "n_clicks"),
        Input("demo-open-drawer-btn", "n_clicks"),
        Input("close-detail-drawer-btn", "n_clicks"),
        Input("detail-drawer-backdrop", "n_clicks"),
        State("telemetry-store", "data"),
        State("settings-store", "data"),
        State("detail-drawer-store", "data"),
        prevent_initial_call=True,
    )
    def toggle_detail_drawer(
        _ct_clicks: list[int],
        _open_clicks: int,
        _close_clicks: int,
        _backdrop_clicks: int,
        telemetry_state: dict[str, Any],
        settings_data: dict[str, Any],
        current: dict[str, Any],
    ) -> dict[str, Any]:
        trigger = callback_context.triggered_id
        if isinstance(trigger, dict) and trigger.get("type") == "ct-inspect-card":
            cid = trigger["circuit_id"]
            label = (
                (settings_data or {}).get("device_1_name", "Device 1 (CT 1)")
                if cid == "circuit_1"
                else (settings_data or {}).get("device_2_name", "Device 2 (CT 2)")
            )
            reading = (telemetry_state or {}).get("reading") or {}
            match = next(
                (c for c in reading.get("circuits", []) if (c.get("circuit_id") or c.get("id")) == cid),
                None,
            )
            if match:
                body = (
                    f"Channel: {cid} | Current: {float(match['current']):.3f} A | "
                    f"Estimated Power: {float(match['power']):.2f} W | Valid: {match['valid']}"
                )
            else:
                body = f"Channel {cid} currently has no telemetry readings."
            return {"open": True, "title": label, "body": body}

        if trigger == "demo-open-drawer-btn":
            return {
                "open": True,
                "title": "System Configuration",
                "body": "Hardware: 1 ESP32-WROOM-32, 2 CT Clamps (circuit_1, circuit_2), "
                "1 PZEM-004T v3.0, and 4 independent 5V relays.",
            }
        return {**current, "open": False}

    @app.callback(
        Output("detail-drawer", "className"),
        Output("detail-drawer-backdrop", "className"),
        Output("detail-drawer-title", "children"),
        Output("detail-drawer-body", "children"),
        Input("detail-drawer-store", "data"),
    )
    def sync_detail_drawer(store: dict[str, Any]) -> tuple[str, str, str, Any]:
        is_open = bool(store.get("open"))
        drawer_cls = "detail-drawer open" if is_open else "detail-drawer"
        backdrop_cls = "detail-drawer-backdrop open" if is_open else "detail-drawer-backdrop"
        title = store.get("title", "Details")
        body = html.P(store.get("body", ""), style={"color": "var(--text-secondary)"})
        return drawer_cls, backdrop_cls, title, body

    @app.callback(
        Output("health-store", "data"),
        Output("telemetry-store", "data"),
        Input("live-refresh-interval", "n_intervals"),
        State("settings-store", "data"),
        State("telemetry-store", "data"),
    )
    def poll_backend_state(
        _n: int,
        settings_data: dict[str, Any],
        prev_telemetry: dict[str, Any],
    ) -> tuple[dict[str, Any], dict[str, Any]]:
        base_url = (settings_data or {}).get("backend_url", "http://127.0.0.1:8000")
        stale_s = int((settings_data or {}).get("stale_threshold_s", 20))
        client = BackendApiClient(base_url=base_url)
        health = fetch_health(client)
        telemetry = fetch_latest_with_fallback(
            client, previous_state=prev_telemetry, stale_threshold_s=stale_s
        )
        return health, telemetry

    @app.callback(
        Output("topbar-backend-pill", "className"),
        Output("topbar-backend-pill", "children"),
        Output("topbar-device-pill", "className"),
        Output("topbar-device-pill", "children"),
        Output("topbar-last-updated", "children"),
        Input("health-store", "data"),
        Input("telemetry-store", "data"),
    )
    def update_topbar_status(
        health: dict[str, Any],
        telemetry: dict[str, Any],
    ) -> tuple[str, Any, str, Any, str]:
        if health.get("backend_online"):
            b_pill = build_status_pill("Backend: Online", "online", "topbar-backend-pill")
        else:
            b_pill = build_status_pill("Backend: Offline", "offline", "topbar-backend-pill")

        freshness = telemetry.get("freshness", "offline")
        if not health.get("backend_online"):
            d_pill = build_status_pill("ESP32: Offline", "offline", "topbar-device-pill")
        elif freshness == "fresh":
            d_pill = build_status_pill("ESP32: Online", "online", "topbar-device-pill", pulse=True)
        elif freshness == "stale":
            d_pill = build_status_pill("ESP32: Stale", "warning", "topbar-device-pill")
        elif freshness == "no_data":
            d_pill = build_status_pill("ESP32: No Data", "neutral", "topbar-device-pill")
        else:
            d_pill = build_status_pill("ESP32: Offline", "offline", "topbar-device-pill")

        reading = telemetry.get("reading") or {}
        received_at = reading.get("received_at")
        ts_label = f"Updated: {received_at[:19].replace('T', ' ')} UTC" if received_at else "Awaiting telemetry"
        return b_pill.className, b_pill.children, d_pill.className, d_pill.children, ts_label

    @app.callback(
        Output("settings-store", "data"),
        Output("live-refresh-interval", "interval"),
        Output("settings-inline-feedback", "children"),
        Output("toast-stack", "children", allow_duplicate=True),
        Input("save-settings-btn", "n_clicks"),
        State("setting-backend-url", "value"),
        State("setting-device-1-name", "value"),
        State("setting-device-2-name", "value"),
        State("setting-refresh-ms", "value"),
        State("setting-stale-s", "value"),
        State("setting-tariff", "value"),
        State("setting-currency", "value"),
        State("settings-store", "data"),
        prevent_initial_call=True,
    )
    def handle_save_settings(
        n_clicks: int,
        backend_url: str,
        d1_name: str,
        d2_name: str,
        refresh_ms: int,
        stale_s: int,
        tariff: float | None,
        currency: str,
        current_settings: dict[str, Any],
    ) -> tuple[dict[str, Any], int, Any, list[Any]]:
        if not n_clicks:
            return current_settings, int(current_settings.get("refresh_interval_ms", 5000)), None, []
        try:
            validated = DashboardSettings(
                backend_url=backend_url,
                device_1_name=d1_name,
                device_2_name=d2_name,
                refresh_interval_ms=int(refresh_ms),
                stale_threshold_s=int(stale_s),
                tariff_per_kwh=float(tariff) if tariff is not None else None,
                currency_symbol=currency,
            )
            save_settings(validated)
            return (
                validated.model_dump(),
                validated.refresh_interval_ms,
                html.Small("Settings saved.", style={"color": "var(--status-success)"}),
                [build_toast_item("Settings Saved", "Preferences persisted locally.", "success")],
            )
        except Exception as exc:
            return (
                current_settings,
                int(current_settings.get("refresh_interval_ms", 5000)),
                html.Small(f"Invalid setting: {exc}", style={"color": "var(--status-critical)"}),
                [build_toast_item("Validation Error", str(exc), "error")],
            )

    @app.callback(
        Output("toast-stack", "children"),
        Input("topbar-notify-btn", "n_clicks"),
        prevent_initial_call=True,
    )
    def show_notification_toast(n_clicks: int) -> list[Any]:
        if not n_clicks:
            return []
        return [
            build_toast_item(
                "Notifications",
                "Live FastAPI alert streaming will be connected in Milestone 2.",
                variant="success",
            )
        ]

    return app


app = create_app()
server = app.server

if __name__ == "__main__":
    host = os.environ.get("DASH_HOST", "0.0.0.0")
    port = int(os.environ.get("DASH_PORT", "8050"))
    app.run(host=host, port=port, debug=False)
