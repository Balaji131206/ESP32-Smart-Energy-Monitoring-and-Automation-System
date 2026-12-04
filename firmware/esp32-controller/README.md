# ESP32 Controller Firmware

PlatformIO firmware project for the **ESP32 WROOM-32** (`board = esp32dev`, `framework = arduino`).

## Build (Windows PowerShell)

```powershell
cd C:\Projects\smart-energy-monitor\firmware\esp32-controller
& "$env:USERPROFILE\.platformio\penv\Scripts\pio.exe" run
```

## Upload & Monitor

```powershell
& "$env:USERPROFILE\.platformio\penv\Scripts\pio.exe" run --target upload
& "$env:USERPROFILE\.platformio\penv\Scripts\pio.exe" device monitor -b 115200
```
