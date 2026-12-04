"""Tests for Phase 3 Milestone 1 application shell and navigation."""

from app import create_app
from components.sidebar import NAV_ITEMS, ROUTE_META


def test_app_creates_with_eight_routes() -> None:
    app = create_app()
    assert app is not None
    assert len(NAV_ITEMS) == 8
    assert len(ROUTE_META) == 8


def test_sidebar_contains_all_expected_pages() -> None:
    labels = [item["label"] for item in NAV_ITEMS]
    assert labels == [
        "Overview",
        "Live Monitoring",
        "Analytics",
        "Relay Control",
        "Automation",
        "Alerts",
        "Devices",
        "Settings",
    ]
