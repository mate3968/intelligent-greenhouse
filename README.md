# Intelligent Greenhouse Monitoring and Automation System

Senior project, Computer Engineering, Mae Fah Luang University.

The ESP32 and its sensors run in the [Wokwi](https://wokwi.com) simulator.
The cloud platform and web dashboard (later phases) are real.

## Phase 1: local control (current)

| Part | Simulated by | ESP32 pin |
|---|---|---|
| Temperature + humidity | DHT22 | GPIO 15 |
| Light level | LDR sensor module (AO) | GPIO 34 |
| Soil moisture | Slide potentiometer | GPIO 35 |
| Ventilation fan | Blue LED | GPIO 26 |
| Irrigation pump | Cyan LED | GPIO 27 |
| Grow light | Purple LED | GPIO 25 |
| Status display | 16x2 LCD (I2C) | SDA 21, SCL 22 |

Automatic control rules (ON / OFF points):

| Device | Turns ON | Turns OFF |
|---|---|---|
| Fan | temperature > 30 °C | temperature < 28 °C |
| Pump | soil moisture < 35 % | soil moisture > 45 % |
| Grow light | light < 30 % | light > 40 % |

## Running it in Wokwi

1. Open <https://wokwi.com/projects/new/esp32>.
2. Replace `sketch.ino` and `diagram.json` with the files in [`wokwi/`](wokwi/).
3. In **Library Manager**, add `DHT sensor library for ESPx` and `LiquidCrystal I2C`
   (the same list as [`wokwi/libraries.txt`](wokwi/libraries.txt)).
4. Press the green ▶ button. Click a sensor while running to change its value.
