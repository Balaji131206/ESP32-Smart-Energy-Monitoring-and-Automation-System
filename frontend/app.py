"""Plotly Dash application entrypoint — Smart Energy Monitor."""

from __future__ import annotations

import os
import time
from datetime import timezone
from typing import Any

import dash_bootstrap_components as dbc
from dash import ALL, Dash, Input, Output, State, callback_context, dcc, html, no_update

from components.charts import (
    build_ct_comparison_chart,
    build_pzem_power_chart,
    build_voltage_current_chart,
)
from components.drawer import build_detail_drawer
from components.loading import build_initial_loading_view, build_page_skeleton
from components.sidebar import ROUTE_META, build_sidebar
from components.toast import build_toast_container, build_toast_item
from components.topbar import build_status_pill, build_topbar
from api.client import BackendApiClient
from pages.analytics import render_analytics
from pages.devices import render_devices
from pages.live_monitoring import render_live_monitoring
from pages.overview import render_overview
from pages.settings import render_settings
from services.device_service import (
    extract_devices_list,
    fetch_devices,
    fetch_esp32_device_status,
    fetch_health,
)
from services.reading_service import fetch_latest_with_fallback, fetch_readings, parse_iso_utc
from services.settings_service import DashboardSettings, load_settings, save_settings

GOOGLE_FONTS_URL = (
    "https://fonts.googleapis.com/css2?"
    "family=Inter:wght@400;500;600;700&"
    "family=JetBrains+Mono:wght@400;500;600&display=swap"
)

_FRESHNESS_PILL_CLASS = {
    "fresh": "online",
    "stale": "warning",
    "no_data": "neutral",
    "offline": "offline",
}

_LIVE_PILL_LABEL = {
    "fresh": "Fresh Telemetry (5s)",
    "stale": "Stale Telemetry — Preserving Last Valid",
    "no_data": "No Readings Stored",
    "offline": "Offline / Unavailable",
}


def _metric_text(key: str, reading: dict[str, Any] | None, settings_data: dict[str, Any]) -> str:
    """Format a live metric value without fabricating missing readings."""
    if not reading:
        return "Unavailable"
    try:
        if key.endswith("voltage"):
            return f"{float(reading['voltage']):.1f}"
        if key.endswith("current"):
            return f"{float(reading['total_current']):.3f}"
        if key.endswith("power"):
            return f"{float(reading['total_power']):.1f}"
        if key.endswith("energy"):
            return f"{float(reading['energy_kwh']):.5f}" if key.startswith("live-") else f"{float(reading['energy_kwh']):.4f}"
        if key.endswith("cost"):
            tariff = (settings_data or {}).get("tariff_per_kwh")
            currency = (settings_data or {}).get("currency_symbol", "$")
            if tariff is None:
                return "Unconfigured"
            return f"{currency}{float(reading['energy_kwh']) * float(tariff):.3f}"
    except (KeyError, TypeError, ValueError):
        return "Unavailable"
    return "Unavailable"


def _circuit_value(reading: dict[str, Any] | None, circuit_id: str, field: str) -> str:
    for item in (reading or {}).get("circuits", []) or []:
        if (item.get("circuit_id") or item.get("id")) == circuit_id:
            value = item.get(field)
            if value is None:
                return "Unavailable"
            return f"{float(value):.3f} A" if field == "current" else f"{float(value):.2f} W"
    return "Unavailable"


def _circuit_valid(reading: dict[str, Any] | None, circuit_id: str) -> bool:
    for item in (reading or {}).get("circuits", []) or []:
        if (item.get("circuit_id") or item.get("id")) == circuit_id:
            return bool(item.get("valid"))
    return False


def _live_figure(fig: Any) -> dict[str, Any]:
    """Serialize a figure for a live patch without replaying the entrance animation."""
    payload = fig.to_plotly_json()
    payload.setdefault("layout", {})["transition"] = {"duration": 0}
    return payload


def _table_rows(readings: list[dict[str, Any]]) -> list[Any]:
    rows = []
    for r in readings[:10]:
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
    return rows


def _banner_for(telemetry_state: dict[str, Any]) -> Any:
    freshness = telemetry_state.get("freshness", "offline")
    reading = telemetry_state.get("reading")
    if telemetry_state.get("is_stale"):
        return html.Div(
            className="glass-panel warning-banner mb-4",
            children=[
                html.Strong("Stale Telemetry: "),
                html.Span(
                    telemetry_state.get("error")
                    or "Showing last valid reading while awaiting fresh ESP32 data."
                ),
            ],
        )
    if not reading and freshness in ("offline", "no_data"):
        return html.Div(
            className="glass-panel mb-4",
            children=[
                html.Strong("No Telemetry Yet: "),
                html.Span("Waiting for ESP32 readings via POST /api/telemetry."),
            ],
        )
    return None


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
            dcc.Store(
                id="device-store",
                data={"api_ok": False, "status": "checking", "device_id": "ESP32_001", "last_seen": None, "error": None},
            ),
            dcc.Store(id="telemetry-store", data={"has_data": False, "freshness": "offline", "reading": None}),
            # Navigation token: lets the shell render before page data is fetched.
            dcc.Store(id="page-route-store", data={"path": "/", "token": 0}),
            # Last reading rendered into the charts (avoids refetching unchanged history).
            dcc.Store(id="chart-cache-store", data={}),
            dcc.Store(id="live-fingerprint-store", data=""),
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
                        children=build_initial_loading_view(),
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
        Output("page-route-store", "data"),
        Input("url", "pathname"),
        State({"type": "sidebar-nav-link", "href": ALL}, "id"),
    )
    def render_route(pathname: str, nav_ids: list[dict[str, Any]]) -> tuple[Any, str, str, list[str], dict[str, Any]]:
        """Navigation shell: paints immediately, no API calls, preserved sidebar/topbar."""
        path = pathname if pathname in ROUTE_META else "/"
        title, breadcrumb = ROUTE_META[path]
        nav_classes = [
            "nav-item-link active" if item["href"] == path else "nav-item-link"
            for item in nav_ids
        ]
        shell = html.Div(id="page-body", children=[build_page_skeleton()])
        return shell, title, breadcrumb, nav_classes, {"path": path, "token": time.monotonic_ns()}

    @app.callback(
        Output("page-body", "children"),
        Input("page-route-store", "data"),
        Input("settings-store", "data"),
        State("telemetry-store", "data"),
        State("health-store", "data"),
    )
    def load_page(
        route: dict[str, Any],
        settings_data: dict[str, Any],
        telemetry_state: dict[str, Any],
        health_data: dict[str, Any],
    ) -> Any:
        """Page-specific data, fetched only for the destination route."""
        path = (route or {}).get("path", "/")
        base_url = (settings_data or {}).get("backend_url", "http://127.0.0.1:8000")
        client = BackendApiClient(base_url=base_url)
        telemetry_state = telemetry_state or {}
        settings_data = settings_data or {}

        if path == "/":
            r_res, c1_res, c2_res = client.get_many([
                ("/api/readings", {"limit": 25, "offset": 0, "sort_order": "desc"}),
                ("/api/circuits/circuit_1/readings", {"limit": 25}),
                ("/api/circuits/circuit_2/readings", {"limit": 25}),
            ])
            return render_overview(
                telemetry_state=telemetry_state,
                settings_data=settings_data,
                recent_readings=(r_res.data or {}).get("items", []) if r_res.ok else [],
                ct1_readings=c1_res.data if c1_res.ok and isinstance(c1_res.data, list) else [],
                ct2_readings=c2_res.data if c2_res.ok and isinstance(c2_res.data, list) else [],
            )

        if path == "/live":
            r_res = fetch_readings(client, limit=25)
            return render_live_monitoring(
                telemetry_state=telemetry_state,
                settings_data=settings_data,
                recent_readings=(r_res.data or {}).get("items", []) if r_res.ok else [],
            )

        if path == "/analytics":
            r_res, c1_res, c2_res = client.get_many([
                ("/api/readings", {"limit": 100, "offset": 0, "sort_order": "desc"}),
                ("/api/circuits/circuit_1/readings", {"limit": 100}),
                ("/api/circuits/circuit_2/readings", {"limit": 100}),
            ])
            return render_analytics(
                readings=(r_res.data or {}).get("items", []) if r_res.ok else [],
                ct1_readings=c1_res.data if c1_res.ok and isinstance(c1_res.data, list) else [],
                ct2_readings=c2_res.data if c2_res.ok and isinstance(c2_res.data, list) else [],
                settings_data=settings_data,
            )

        if path == "/devices":
            d_res = fetch_devices(client)
            devices: list[dict[str, Any]] = []
            device_error: str | None = None
            if not d_res.ok:
                device_error = d_res.error or f"HTTP {d_res.status_code}"
            else:
                try:
                    devices = extract_devices_list(d_res.data)
                except ValueError as exc:
                    device_error = str(exc)
            return render_devices(devices, telemetry_state, settings_data, device_error=device_error)

        return render_settings(settings_data, health_data or {})

    @app.callback(
        Output({"type": "live-metric", "key": ALL}, "children"),
        Output({"type": "live-metric", "key": ALL}, "data-fresh"),
        Output({"type": "live-ct-current", "circuit": ALL}, "children"),
        Output({"type": "live-ct-power", "circuit": ALL}, "children"),
        Output({"type": "live-ct-status", "circuit": ALL}, "className"),
        Output({"type": "live-ct-status-label", "circuit": ALL}, "children"),
        Output({"type": "live-freshness-pill", "key": ALL}, "className"),
        Output({"type": "live-freshness-label", "key": ALL}, "children"),
        Output({"type": "live-freshness-text", "key": ALL}, "children"),
        Output({"type": "live-banner", "key": ALL}, "children"),
        Output({"type": "live-chart", "key": ALL}, "figure"),
        Output({"type": "live-tbody", "key": ALL}, "children"),
        Output("chart-cache-store", "data"),
        Output("live-fingerprint-store", "data"),
        Input("telemetry-store", "data"),
        State("url", "pathname"),
        State("settings-store", "data"),
        State("chart-cache-store", "data"),
        State("live-fingerprint-store", "data"),
        State({"type": "live-metric", "key": ALL}, "id"),
        State({"type": "live-ct-current", "circuit": ALL}, "id"),
        State({"type": "live-ct-powered", "circuit": ALL}, "id"),
        State({"type": "live-ct-status", "circuit": ALL}, "id"),
        State({"type": "live-ct-status-label", "circuit": ALL}, "id"),
        State({"type": "live-freshness-pill", "key": ALL}, "id"),
        State({"type": "live-freshness-label", "key": ALL}, "id"),
        State({"type": "live-freshness-text", "key": ALL}, "id"),
        State({"type": "live-banner", "key": ALL}, "id"),
        State({"type": "live-chart", "key": ALL}, "id"),
        State({"type": "live-tbody", "key": ALL}, "id"),
        prevent_initial_call=True,
    )
    def refresh_live_view(
        telemetry_state: dict[str, Any],
        pathname: str,
        settings_data: dict[str, Any],
        chart_cache: dict[str, Any],
        fingerprint: str,
        metric_ids: list[dict[str, Any]],
        _ct_current_ids: list[dict[str, Any]],
        _ct_power_ids: list[dict[str, Any]],
        ct_status_ids: list[dict[str, Any]],
        ct_status_label_ids: list[dict[str, Any]],
        _freshness_pill_ids: list[dict[str, Any]],
        _freshness_label_ids: list[dict[str, Any]],
        _freshness_text_ids: list[dict[str, Any]],
        banner_ids: list[dict[str, Any]],
        chart_ids: list[dict[str, Any]],
        tbody_ids: list[dict[str, Any]],
    ) -> tuple[Any, ...]:
        """Patch only the leaves whose data changed — never rebuild the page."""
        telemetry_state = telemetry_state or {}
        settings_data = settings_data or {}
        path = pathname if pathname in ROUTE_META else "/"
        reading = telemetry_state.get("reading")
        freshness = telemetry_state.get("freshness", "offline")
        is_fresh = freshness == "fresh"

        # Metric values (text only: no card rebuild, no entrance animation replay).
        metric_values = [
            _metric_text(item["key"], reading, settings_data) for item in metric_ids
        ]
        metric_fresh = ["true" if is_fresh else "false" for _ in metric_ids]

        # CT channel values and validity pills.
        ct_current = [_circuit_value(reading, item["circuit"], "current") for item in _ct_current_ids]
        ct_power = [_circuit_value(reading, item["circuit"], "power") for item in _ct_current_ids]
        ct_status = [
            "status-pill online" if _circuit_valid(reading, item["circuit"]) else "status-pill offline"
            for item in ct_status_ids
        ]
        ct_status_labels = [
            "Valid" if _circuit_valid(reading, item["circuit"]) else "Unavailable"
            for item in ct_status_label_ids
        ]

        freshness_class = "status-pill " + _FRESHNESS_PILL_CLASS.get(freshness, "offline")
        freshness_label = (
            _LIVE_PILL_LABEL.get(freshness, "Offline")
            if path == "/live"
            else f"Telemetry: {freshness.upper()}"
        )

        # Banner changes rarely; skip the DOM update when unchanged.
        new_fingerprint = f"{freshness}|{bool(reading)}|{(telemetry_state.get('error') or '')[:80]}"
        fingerprint_unchanged = new_fingerprint == (fingerprint or "")

        if banner_ids:
            if fingerprint_unchanged:
                banner_out: list[Any] = [no_update for _ in banner_ids]
            else:
                banner = _banner_for(telemetry_state)
                banner_out = [[banner] if banner else [] for _ in banner_ids]
        else:
            banner_out = []

        # Charts: refetch history only when a new stored reading actually arrived.
        chart_keys = [item["key"] for item in chart_ids]
        chart_out: list[Any] = [no_update for _ in chart_keys]
        tbody_out: list[Any] = [no_update for _ in tbody_ids]
        cache_out: Any = no_update
        reading_id = (reading or {}).get("reading_id")
        cache_matches = (
            bool(chart_cache)
            and chart_cache.get("path") == path
            and reading_id is not None
            and chart_cache.get("reading_id") == reading_id
        )

        if chart_keys and path in ("/", "/live") and reading_id and not cache_matches:
            base_url = settings_data.get("backend_url", "http://127.0.0.1:8000")
            client = BackendApiClient(base_url=base_url)
            r_res = fetch_readings(client, limit=25)
            items = (r_res.data or {}).get("items", []) if r_res.ok else []
            if r_res.ok:
                figures: dict[str, Any] = {}
                if path == "/":
                    c1_res, c2_res = client.get_many([
                        ("/api/circuits/circuit_1/readings", {"limit": 25}),
                        ("/api/circuits/circuit_2/readings", {"limit": 25}),
                    ])
                    ct1 = c1_res.data if c1_res.ok and isinstance(c1_res.data, list) else []
                    ct2 = c2_res.data if c2_res.ok and isinstance(c2_res.data, list) else []
                    figures["ov-pzem"] = _live_figure(build_pzem_power_chart(items))
                    figures["ov-ct"] = _live_figure(
                        build_ct_comparison_chart(
                            ct1,
                            ct2,
                            settings_data.get("device_1_name", "Device 1 (CT 1)"),
                            settings_data.get("device_2_name", "Device 2 (CT 2)"),
                        )
                    )
                else:
                    figures["live-pzem"] = _live_figure(
                        build_pzem_power_chart(items, "Live PZEM Power (W)")
                    )
                    figures["live-voltage"] = _live_figure(build_voltage_current_chart(items))
                    tbody_out = [_table_rows(items) for _ in tbody_ids]
                chart_out = [figures.get(key, no_update) for key in chart_keys]
                cache_out = {"path": path, "reading_id": reading_id}

        return (
            metric_values if metric_ids else [],
            metric_fresh if metric_ids else [],
            ct_current if _ct_current_ids else [],
            ct_power if _ct_current_ids else [],
            ct_status if ct_status_ids else [],
            ct_status_labels if ct_status_label_ids else [],
            [freshness_class for _ in _freshness_pill_ids] if _freshness_pill_ids else [],
            [freshness_label for _ in _freshness_label_ids] if _freshness_label_ids else [],
            [freshness.upper() for _ in _freshness_text_ids] if _freshness_text_ids else [],
            banner_out,
            chart_out if chart_ids else [],
            tbody_out if tbody_ids else [],
            cache_out,
            new_fingerprint if fingerprint_unchanged else new_fingerprint,
        )

    @app.callback(
        Output("detail-drawer-store", "data"),
        Input({"type": "ct-inspect-card", "circuit_id": ALL}, "n_clicks"),
        Input("close-detail-drawer-btn", "n_clicks"),
        Input("detail-drawer-backdrop", "n_clicks"),
        State("telemetry-store", "data"),
        State("settings-store", "data"),
        State("detail-drawer-store", "data"),
        prevent_initial_call=True,
    )
    def toggle_detail_drawer(
        _ct_clicks: list[int],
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
        Output("device-store", "data"),
        Input("live-refresh-interval", "n_intervals"),
        State("settings-store", "data"),
        State("telemetry-store", "data"),
        State("health-store", "data"),
        State("device-store", "data"),
    )
    def poll_backend_state(
        _n: int,
        settings_data: dict[str, Any],
        prev_telemetry: dict[str, Any],
        prev_health: dict[str, Any],
        prev_device: dict[str, Any],
    ) -> tuple[Any, Any, Any]:
        """One health probe (cached 15s), one latest reading, and /api/devices status per tick.

        Returns no_update when nothing changed, so unchanged state never triggers
        downstream re-renders.
        """
        base_url = (settings_data or {}).get("backend_url", "http://127.0.0.1:8000")
        stale_s = int((settings_data or {}).get("stale_threshold_s", 20))
        client = BackendApiClient(base_url=base_url)
        health = fetch_health(client)
        telemetry = fetch_latest_with_fallback(
            client, previous_state=prev_telemetry, stale_threshold_s=stale_s
        )
        device_state = fetch_esp32_device_status(client, "ESP32_001")

        prev = prev_telemetry or {}
        prev_reading_id = (prev.get("reading") or {}).get("reading_id")
        new_reading_id = (telemetry.get("reading") or {}).get("reading_id")
        telemetry_unchanged = (
            new_reading_id == prev_reading_id
            and telemetry.get("freshness") == prev.get("freshness")
            and telemetry.get("has_data") == prev.get("has_data")
            and telemetry.get("error") == prev.get("error")
        )
        health_unchanged = health == (prev_health or {})
        device_unchanged = device_state == (prev_device or {})
        return (
            no_update if health_unchanged else health,
            no_update if telemetry_unchanged else telemetry,
            no_update if device_unchanged else device_state,
        )

    @app.callback(
        Output("topbar-backend-pill", "className"),
        Output("topbar-backend-pill", "children"),
        Output("topbar-device-pill", "className"),
        Output("topbar-device-pill", "children"),
        Output("topbar-last-updated", "children"),
        Input("health-store", "data"),
        Input("telemetry-store", "data"),
        Input("device-store", "data"),
    )
    def update_topbar_status(
        health: dict[str, Any],
        telemetry: dict[str, Any],
        device_state: dict[str, Any] | None = None,
    ) -> tuple[str, Any, str, Any, str]:
        if health.get("backend_online"):
            b_pill = build_status_pill("Backend: Online", "online", "topbar-backend-pill")
        else:
            b_pill = build_status_pill("Backend: Offline", "offline", "topbar-backend-pill")

        dev = device_state or {}
        dev_status = str(dev.get("status") or "").lower()
        if not health.get("backend_online"):
            d_pill = build_status_pill("ESP32: Offline", "offline", "topbar-device-pill")
        elif dev.get("api_ok"):
            if dev_status == "online":
                d_pill = build_status_pill("ESP32: ONLINE", "online", "topbar-device-pill", pulse=True)
            elif dev_status == "offline":
                d_pill = build_status_pill("ESP32: OFFLINE", "offline", "topbar-device-pill")
            elif dev_status == "not_found":
                d_pill = build_status_pill("ESP32: Not Found", "neutral", "topbar-device-pill")
            else:
                d_pill = build_status_pill(f"ESP32: {dev_status.upper()}", "unknown", "topbar-device-pill")
        elif dev_status in ("api_error", "parse_error"):
            d_pill = build_status_pill("ESP32: API Error", "stale", "topbar-device-pill")
        else:
            d_pill = build_status_pill("ESP32: Checking", "neutral", "topbar-device-pill")

        reading = telemetry.get("reading") or {}
        raw_ts = reading.get("received_at") or dev.get("last_seen")
        parsed_ts = parse_iso_utc(raw_ts)
        if parsed_ts is not None:
            ts_label = f"Updated: {parsed_ts.astimezone(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')} UTC"
        elif raw_ts:
            ts_label = f"Updated: {str(raw_ts)[:19].replace('T', ' ')}"
        else:
            ts_label = "Awaiting telemetry"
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
        State("health-store", "data"),
        State("telemetry-store", "data"),
        prevent_initial_call=True,
    )
    def show_notification_toast(
        n_clicks: int,
        health: dict[str, Any],
        telemetry: dict[str, Any],
    ) -> list[Any]:
        if not n_clicks:
            return []
        if not (health or {}).get("backend_online"):
            return [build_toast_item("System Status", "Backend is currently offline.", variant="error")]
        freshness = (telemetry or {}).get("freshness", "offline")
        return [
            build_toast_item(
                "Telemetry Status",
                f"Backend connected. Telemetry state: {freshness}.",
                variant="success" if freshness == "fresh" else "warning",
            )
        ]

    return app


app = create_app()
server = app.server

if __name__ == "__main__":
    host = os.environ.get("DASH_HOST", "0.0.0.0")
    port = int(os.environ.get("DASH_PORT", "8050"))
    app.run(host=host, port=port, debug=False)
