# Phase 3 Dashboard Architecture & Visual System

## Design System

- **Theme:** Warm editorial light (`#FAF8F5` off-white background, `#F2EFE9` warm grey secondary, `#FFFFFF` cards, `#242220` charcoal text, `#F5D5C6` soft peach, `#C47A5A` terracotta, `#7D5A44` warm brown).
- **Typography:** `Instrument Serif` (headings), `Plus Jakarta Sans` (UI/navigation), `JetBrains Mono` (electrical readings & timestamps).
- **CSS Modules (`frontend/assets/css/`):** `theme.css`, `layout.css`, `components.css`, `animations.css`, `responsive.css` (all respecting `prefers-reduced-motion`).

## Hardware & Data Alignment

- **1** ESP32 WROOM-32 controller (`ESP32_001`)
- **2** Active SCT-013 CT channels (`circuit_1`, `circuit_2`) — power explicitly labeled as *Estimated = V × I*
- **1** PZEM-004T v3.0 overall meter (`voltage`, `total_current`, `total_power`, `energy_kwh`)
- **4** Independent relay outputs (`relay_1`..`relay_4`, monitoring-only in Phase 3; `actual_state` displays `Unknown` when `feedback_available` is `false`)

## Running Locally (Windows PowerShell)

1. Start FastAPI backend (`http://127.0.0.1:8000`):
   ```powershell
   cd C:\Projects\smart-energy-monitor\backend
   .\.venv\Scripts\uvicorn.exe app.main:app --host 0.0.0.0 --port 8000
   ```
2. Start Plotly Dash frontend (`http://127.0.0.1:8050`):
   ```powershell
   cd C:\Projects\smart-energy-monitor\frontend
   .\.venv\Scripts\python.exe app.py
   ```
