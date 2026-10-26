# Intelligent Greenhouse Monitoring and Automation System

Senior project, Computer Engineering, Mae Fah Luang University.

The ESP32 and its sensors run in the [Wokwi](https://wokwi.com) simulator.
The cloud platform and web dashboard (later phases) are real.

## Phase 1: local control (current)

| Part | Simulated by | ESP32 pin |
|---|---|---|
| Temperature + humidity | DHT22 | GPIO 32 |
| Light level | LDR sensor module (AO) | GPIO 34 |
| Soil moisture | Slide potentiometer | GPIO 35 |
| Ventilation fan | Servo (sweeps while on) | GPIO 18 |
| Irrigation pump | Stepper motor via A4988 driver (spins while on) | GPIO 2 (STEP) |
| Grow light | 16-LED NeoPixel ring (purple while on) | GPIO 15 |
| Status display | 16x2 LCD (I2C) | SDA 21, SCL 22 |

Automatic control rules (ON / OFF points):

| Device | Turns ON | Turns OFF |
|---|---|---|
| Fan | temperature > 30 °C | temperature < 28 °C |
| Pump | soil moisture < 35 % | soil moisture > 45 % |
| Grow light | light < 30 % | light > 40 % |

## Project layout

| File | Purpose |
|---|---|
| `src/main.cpp` | ESP32 program |
| `diagram.json` | Wokwi circuit |
| `platformio.ini` | Build settings and libraries (PlatformIO) |
| `wokwi.toml` | Tells the Wokwi VS Code extension which compiled firmware to run |

## Running it in VS Code

Needs the **PlatformIO IDE** and **Wokwi Simulator** extensions.

1. Open this folder (`greenhouse-system`) in VS Code.
2. Build: click the ✓ (Build) button in the PlatformIO toolbar at the bottom.
3. Open `diagram.json` and press ▶ in the Wokwi view.
   Click a sensor while running to change its value.

Rebuild (step 2) after every code change; Wokwi runs the last build.

## Running it on wokwi.com instead

1. Open <https://wokwi.com/projects/new/esp32>.
2. Paste `src/main.cpp` into `sketch.ino`, and `diagram.json` into `diagram.json`.
3. In **Library Manager**, add `DHT sensor library`, `Adafruit Unified Sensor`,
   `LiquidCrystal I2C`, `ESP32Servo` and `Adafruit NeoPixel`.
4. Press ▶.
