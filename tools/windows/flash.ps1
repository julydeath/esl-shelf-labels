# One-command setup + upload for Windows (PowerShell 5.1 or 7).
# Run from the repo folder:
#   powershell -ExecutionPolicy Bypass -File tools\windows\flash.ps1
# Options:
#   -Sketch esl_mixed      which firmware folder to upload (default: esl_mixed = 3 e-papers + 2 LCDs)
#   -Port COM5             skip port auto-detection
#   -NewWifi               ask for the Wi-Fi name/password again (rewrites secrets.h)
#   -NoMonitor             don't open the serial log after uploading
# Guide: docs/DEMO-WINDOWS.md
param(
  [string]$Sketch = "esl_mixed",
  [string]$Port = "",
  [switch]$NewWifi,
  [switch]$NoMonitor
)
$ErrorActionPreference = "Stop"
$repo = Resolve-Path (Join-Path $PSScriptRoot "..\..")
$sketchDir = Join-Path $repo "firmware\$Sketch"
$fqbn = "esp32:esp32:esp32c3:CDCOnBoot=cdc"
if (-not (Test-Path $sketchDir)) { throw "No sketch folder firmware\$Sketch" }

function Step($t) { Write-Host ""; Write-Host "== $t" -ForegroundColor Cyan }

# 1. arduino-cli
Step "Checking arduino-cli"
if (-not (Get-Command arduino-cli -ErrorAction SilentlyContinue)) {
  Write-Host "arduino-cli not found. Installing it with winget..."
  winget install --id ArduinoSA.CLI -e --accept-source-agreements --accept-package-agreements
  $env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User")
  if (-not (Get-Command arduino-cli -ErrorAction SilentlyContinue)) {
    throw "arduino-cli installed but not on PATH yet. Close this window, open a new PowerShell and run the script again."
  }
}
arduino-cli version

# 2. ESP32 core + libraries (same versions that were tested on the Mac)
Step "Installing ESP32 support and libraries (first time takes a few minutes)"
arduino-cli core update-index
arduino-cli core install "esp32:esp32@3.3.13"
arduino-cli lib install "GxEPD2@1.6.9" "Adafruit GFX Library@1.13.0" "HT1621@2.1.2" "QRCodeGenerator@0.0.1"

# 3. Wi-Fi (secrets.h is git-ignored, so a fresh clone never has it)
$secrets = Join-Path $sketchDir "secrets.h"
$needsWifi = (Test-Path (Join-Path $sketchDir "secrets.example.h"))
if ($needsWifi -and ($NewWifi -or -not (Test-Path $secrets))) {
  Step "Wi-Fi for the board (2.4 GHz only; a phone hotspot works)"
  $ssid = Read-Host "Hotspot / Wi-Fi name (exactly as the phone shows it)"
  $sec = Read-Host "Hotspot / Wi-Fi password" -AsSecureString
  $pw = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($sec))
  function Esc($s) { return $s.Replace('\', '\\').Replace('"', '\"') }
  $text = "#pragma once`r`n#define WIFI_SSID     `"$(Esc $ssid)`"`r`n#define WIFI_PASSWORD `"$(Esc $pw)`"`r`n"
  [IO.File]::WriteAllText($secrets, $text, (New-Object Text.UTF8Encoding($false)))
  Write-Host "Saved firmware\$Sketch\secrets.h (git-ignored, stays on this PC)."
}

# 4. Find the board
Step "Finding the ESP32 (plug it into the board's 'USB' socket, not 'COM')"
if (-not $Port) {
  $list = arduino-cli board list --format json | ConvertFrom-Json
  $ports = @()
  if ($list.detected_ports) { $ports = @($list.detected_ports | Where-Object { $_.port.protocol -eq "serial" }) }
  $esp = @($ports | Where-Object { $_.port.properties.vid -match "303A" })   # Espressif native USB
  if ($esp.Count -ge 1) { $Port = $esp[0].port.address }
  elseif ($ports.Count -eq 1) { $Port = $ports[0].port.address }
  else {
    arduino-cli board list
    $Port = Read-Host "Type the COM port of the ESP32 (for example COM5)"
  }
}
Write-Host "Using port $Port"

# 5. Compile + upload
Step "Compiling and uploading firmware\$Sketch"
arduino-cli compile --upload -p $Port --fqbn $fqbn $sketchDir
if ($LASTEXITCODE -ne 0) {
  Write-Host ""
  Write-Host "Upload failed. Try: hold BOOT, tap RST, release BOOT, then run this script again." -ForegroundColor Yellow
  Write-Host "Also check Device Manager > Ports for the COM number, and close any open serial monitor." -ForegroundColor Yellow
  exit 1
}

# 6. Serial log (shows the IP to open on the phone)
if (-not $NoMonitor) {
  Step "Serial log. Look for 'Connected. Open http://...'. Press Ctrl+C to stop."
  Start-Sleep -Seconds 2
  arduino-cli monitor -p $Port -c baudrate=115200
}
