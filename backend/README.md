# Smart Energy Monitor — Backend

Local FastAPI + PostgreSQL backend for the ESP32 Smart Energy Monitoring and Automation System.

## Setup (Windows PowerShell)

```powershell
cd C:\Projects\smart-energy-monitor\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` with your local PostgreSQL credentials (`127.0.0.1:5433`, database `smart_energy_monitor`). Never commit `.env`.

## Database Migrations (Alembic)

```powershell
.\.venv\Scripts\alembic.exe upgrade head
```

## Run FastAPI Server (LAN-accessible on port 8000)

```powershell
.\.venv\Scripts\uvicorn.exe app.main:app --host 0.0.0.0 --port 8000 --reload
```

Swagger UI: `http://localhost:8000/docs`

## Connecting the ESP32 Later

1. Find your laptop's local Wi-Fi IPv4 address in PowerShell:
   ```powershell
   ipconfig
   ```
   Look for **IPv4 Address** under your Wi-Fi adapter (e.g., `192.168.1.100`).
2. In `firmware/esp32-controller/include/wifi_secrets.h`, set:
   ```cpp
   #define TELEMETRY_ENDPOINT_URL "http://<LAPTOP_LAN_IP>:8000/api/telemetry"
   ```
3. Ensure Windows Defender Firewall allows inbound TCP on port `8000` on your Private/Home Wi-Fi network (and keep PostgreSQL port `5433`/`5432` bound to `localhost` only).

## Run Tests

```powershell
.\.venv\Scripts\pytest.exe -v
```
