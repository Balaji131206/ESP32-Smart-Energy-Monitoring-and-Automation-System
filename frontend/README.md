# Smart Energy Monitor — Frontend Dashboard (Plotly Dash)

visionOS-inspired glassmorphism dashboard for the ESP32 Smart Energy Monitoring and Automation System (`2` CT channels + `1` PZEM-004T v3.0 + `4` independent relays).

## Setup (Windows PowerShell)

```powershell
cd C:\Projects\smart-energy-monitor\frontend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

## Run Dashboard (`http://127.0.0.1:8050`)

```powershell
.\.venv\Scripts\python.exe app.py
```

## Run Tests

```powershell
.\.venv\Scripts\pytest.exe -v
```
