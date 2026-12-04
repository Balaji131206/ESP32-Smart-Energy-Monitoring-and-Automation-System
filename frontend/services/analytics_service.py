"""Analytics calculations derived strictly from stored backend readings."""

from __future__ import annotations

from typing import Any


def summarize_readings(
    readings: list[dict[str, Any]],
    tariff_per_kwh: float | None = None,
) -> dict[str, Any]:
    """Compute summary metrics without inventing missing data."""
    if not readings:
        return {
            "has_data": False,
            "count": 0,
            "peak_power_w": None,
            "avg_power_w": None,
            "energy_span_kwh": None,
            "estimated_cost": None,
        }

    powers = [float(r["total_power"]) for r in readings if r.get("total_power") is not None]
    energies = [float(r["energy_kwh"]) for r in readings if r.get("energy_kwh") is not None]

    peak_power = max(powers) if powers else None
    avg_power = (sum(powers) / len(powers)) if powers else None
    energy_span = (max(energies) - min(energies)) if len(energies) >= 2 else (energies[0] if energies else None)
    est_cost = (
        round(energy_span * tariff_per_kwh, 4)
        if energy_span is not None and tariff_per_kwh is not None
        else None
    )

    return {
        "has_data": True,
        "count": len(readings),
        "peak_power_w": round(peak_power, 2) if peak_power is not None else None,
        "avg_power_w": round(avg_power, 2) if avg_power is not None else None,
        "energy_span_kwh": round(energy_span, 6) if energy_span is not None else None,
        "estimated_cost": est_cost,
    }
