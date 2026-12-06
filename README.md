# Intelligent Greenhouse Monitoring and Automation System

Senior project, Bachelor of Engineering in Computer Engineering, School of Information
Technology, Mae Fah Luang University (2026). Author: Yossawat Bukbun.

An ESP32 measures temperature, humidity, soil moisture and light, and controls a
ventilation fan, an irrigation pump and an LED grow light with on/off rules and
hysteresis. It syncs with a Firebase Realtime Database, and a web dashboard shows live
readings and 24-hour charts, with sign-in, two user roles and manual Auto / On / Off
control.

The ESP32 and its parts run in the [Wokwi](https://wokwi.com) simulator; the firmware,
the cloud database and the dashboard are real and work over the internet.

- **Final report:** [documents/Final_Report.pdf](documents/Final_Report.pdf)
- **Slides:** [documents/Greenhouse_Final_Presentation.pptx](documents/Greenhouse_Final_Presentation.pptx)
- **Design decisions:** [docs/design-decisions.md](docs/design-decisions.md)

## Hardware (simulated in Wokwi)

| Part | Simulated by | ESP32 pin |
|---|---|---|
| Temperature + humidity | DHT22 | GPIO 32 |
| Light level | LDR sensor module (AO) | GPIO 34 |
| Soil moisture | Slide potentiometer | GPIO 35 |
| Sensors / simulated day | Slide switch | GPIO 13 |
| Ventilation fan | Servo (sweeps while on) | GPIO 18 |
| Irrigation pump | Stepper motor via A4988 driver | GPIO 2 (STEP) |
| Grow light | 16-LED NeoPixel ring | GPIO 15 |
| Status display | 16x2 LCD (I2C) | SDA 21, SCL 22 |

Default thresholds (the Administrator can change them on the dashboard):

| Device | Turns ON | Turns OFF |
|---|---|---|
| Fan | temperature > 30 °C or humidity > 85 % | temperature < 28 °C and humidity < 80 % |
| Pump | soil moisture < 35 % | soil moisture > 45 % |
| Grow light | light < 50 lux | light > 100 lux |

A manual pump On returns to Auto after 5 minutes. Without a cloud sync for 10 s, every
device returns to Auto and keeps working with the last thresholds (saved in flash).

## Repository layout

| Path | Contents |
|---|---|
| `src/` | ESP32 firmware (C++, Arduino framework): control loop (`main.cpp`), cloud sync (`cloud.cpp`), simulated day-and-night environment (`environment.cpp`), shared state and settings (`shared.cpp`) |
| `include/secrets.example.h` | Template for `secrets.h` (Wi-Fi, Firebase URL and keys). The real `secrets.h` is not in the repository |
| `diagram.json`, `wokwi.toml` | Wokwi circuit and simulator settings |
| `dashboard/` | Web dashboard (HTML, CSS, JavaScript, Firebase SDK, Chart.js) |
| `database.rules.json`, `firebase.json` | Database security rules and Firebase Hosting settings |
| `documents/` | Final report (PDF and Word), proposal, slides and presentation script |
| `report/` | Python scripts that build the report document, with its text, diagrams and screenshots |
| `slides/` | Script that builds the slides (pptxgenjs) |

## Running the simulation

Needs VS Code with the **PlatformIO IDE** and **Wokwi Simulator** extensions, and a free
Wokwi license (F1 → "Wokwi: Request a New License").

1. Copy `include/secrets.example.h` to `include/secrets.h` and fill in your Firebase values.
2. Build with PlatformIO (✓ in the status bar).
3. Open `diagram.json` and start the simulation. The LCD shows `*` when the system is online.
4. Move the slide switch right for the simulated day, left to set sensor values by hand.

## Dashboard

Deploy with the Firebase CLI from this folder: `firebase deploy`. Users sign in with
accounts created in the Firebase console; each account needs a role (`admin`, `user` or
`device`) under `/roles/<uid>` in the database.

## Notes

- In Wokwi the ESP32 cannot finish the encrypted sign-in to Firebase (the simulator is
  too slow), so there it uses the database secret from `secrets.h`. On a real ESP32 it
  signs in with its device account.
- Development was supported by an AI coding assistant (Claude); the author made the
  design decisions and tested the system.
- `slides/build_slides.js` needs `apply_theme.js` from the pptx tooling it was made with,
  which is not included; the finished deck is in `documents/`.
