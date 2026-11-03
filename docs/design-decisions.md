# Design Decisions

Decisions for the cloud phase, agreed on 3 Nov 2026. Source material for the
report's Analysis and Design chapter.

## Approach

The ESP32 and sensors run in the Wokwi simulator because the hardware could not
be obtained in time. The firmware is real ESP32 code, and the cloud database and
web dashboard are real services, so only the physical sensors are simulated.
The same firmware can run on a real ESP32 later.

## Platform

| Decision | Choice | Reason |
|---|---|---|
| Cloud database | Firebase Realtime Database | One live JSON tree, built for small values that change often; changes reach every open dashboard within about a second |
| Plan | Spark (free) | Covers the project's usage; no credit card. Cloud Functions are therefore not used |
| Owner account | Personal Google account | Survives graduation; advisor can be added as a viewer |
| Project / location | `smart-greenhouse`, Singapore (asia-southeast1) | Closest region to Thailand |
| Dashboard hosting | Firebase Hosting | Same platform as the database |
| Dashboard technology | Plain HTML + JavaScript, Firebase JS SDK, Chart.js | No build step; every file is readable and explainable |

## ESP32 ↔ cloud

| Decision | Choice | Reason |
|---|---|---|
| Protocol | HTTPS requests to the Realtime Database REST API | Short, explainable code instead of a large library |
| Live upload | Every 2 s (matches the DHT22's refresh limit) | Live feel without wasting quota |
| Getting dashboard changes | Polling in the same cycle as the upload; Auto/On/Off every cycle, thresholds every 3rd cycle | Simpler and more stable than a streaming connection. Measured in Wokwi (3 Nov): each HTTPS request takes ~1–2 s through the simulator's network gateway, so a cycle took 4–6 s and a manual On took ~7 s to apply. Reading thresholds less often shortens the cycle; a real ESP32 on local Wi-Fi is expected to be faster |
| History | One point every 60 s, kept indefinitely (≈150 KB/day) | Enough for 24 h charts; years before the 1 GB free limit |
| Timestamps | Firebase server time | The ESP32 has no real-time clock |
| Secrets | `include/secrets.h`, ignored by Git; `secrets.example.h` committed | No private values in the repository |
| Concurrency | Cloud sync runs as a FreeRTOS task on core 0; control loop on core 1 | Network delays cannot stall the motors or the control logic |

Database layout:

```
greenhouse/
  live/      temp, humid, soil, lux, dhtOk, fan, pump, growLight,
             fanMode, pumpMode, growLightMode, updatedAt
  settings/  fanOnTemp, fanOffTemp, fanOnHumid, fanOffHumid,
             pumpOnSoil, pumpOffSoil, lightOnLux, lightOffLux
  control/   fan, pump, growLight          ("auto" | "on" | "off")
  history/<id>  temp, humid, soil, lux, ts
```

## Control behaviour

| Decision | Choice |
|---|---|
| Manual control | Per device: Auto / On / Off |
| Pump safety | A manual "On" for the pump returns to Auto after 5 minutes |
| Loss of connection | Offline after 10 s without a successful sync: automatic control continues with the last settings, manual overrides drop to Auto, LCD and terminal show offline, reconnection is automatic |
| Light unit | Lux, converted from the LDR reading with the sensor's datasheet formula |
| Setting validation | Checked on the dashboard and again on the ESP32; invalid values are rejected and the last good settings kept |
| Settings persistence | Saved in ESP32 flash, so a restart while offline keeps the dashboard's thresholds |

The fan has two independent reasons to run, each with its own hysteresis:
heat, and high humidity (ventilating humid air prevents fungal disease).
It runs while either one applies. Added 3 Nov 2026, which makes humidity a
controlled value rather than monitored only.

Default thresholds (ON / OFF points, hysteresis):

| Device | ON | OFF |
|---|---|---|
| Fan (heat) | temperature > 30 °C | temperature < 28 °C |
| Fan (humidity) | humidity > 85 % | humidity < 80 % |
| Pump | soil moisture < 35 % | soil moisture > 45 % |
| Grow light | light < 50 lux | light > 100 lux |

## Simulated environment mode (digital twin)

Added 3 Nov 2026 so a full day of automation can be shown without touching
the sensor parts.

| Decision | Choice |
|---|---|
| Switch | Slide switch in the diagram (GPIO 13, internal pull-down, right side to 3V3): left = sensors, right = simulated. A missing or disconnected switch reads as sensors, the safe default |
| Day length | 1 simulated day = 12 real minutes; starts at 06:00 when first switched on |
| Model | Virtual sun (06:00–18:00) drives light (peak 30,000 lux, random clouds) and temperature (outside 17–31 °C plus solar heating) |
| Humidity ↔ soil | Soil evaporation = 0.3 + 1.6 × VPD + 2.0 × sunlight fraction (%/h), where VPD = saturation vapour pressure (Tetens formula) × (1 − RH). Hot dry air dries soil several times faster than a cool humid night (≈0.8 → ≈5 %/h). Humidity falls as temperature rises and rises with evaporated water |
| Feedback | Fan vents solar heat and brings in drier air; pump wets soil (+30 %/h) and raises humidity |
| Grow light | Not seen by the light reading: the sensor measures sunlight only, otherwise the grow light would switch itself off and flicker |
| Sensor parts | Ignored while simulated |
| Labelling | LCD shows `SIM` and the clock; terminal Sim column; dashboard badge and notice; `live.simulated`, `live.simClock`, and `sim: true` on history points |

Offline check of the model over two simulated days with the default
thresholds: temperature 17–32.4 °C, humidity 58–85 %, VPD up to 2.0 kPa,
fan on ≈9.5 h/day (late morning to evening for heat, plus ≈1 h before dawn
for humidity), pump ≈4 cycles/day, soil never below 34 %, grow light on
from dusk to just after sunrise.

## Dashboard

One responsive page in English: status bar (online/offline, last update,
user), live cards, device controls (Auto / On / Off with current state and
a plain-language reason, e.g. "Auto · too humid (87 %), runs until below
80 %" or "Manual On · returns to Auto in 4 min 12 s"),
24-hour charts (temperature + humidity, soil, light), Admin-only settings,
alert banner. Shows "Offline" when no update has arrived for 10 s.

## Security and users (Week 3)

- Until Week 3 the database runs in test mode (open to anyone with the URL,
  expires after 30 days).
- Then: email + password login, no self sign-up. The project owner is the only
  Admin (can change thresholds). Users are created by the Admin and can view
  data and use manual control. The ESP32 has its own account.
- Database security rules enforce these roles.
- Known limitation until then: the ESP32 encrypts traffic but does not verify
  Firebase's certificate. Certificate pinning is planned with the security work.

## Alerts (Week 3)

Dashboard banner plus Telegram messages sent by the ESP32 when:
temperature > 35 °C or < 10 °C, soil < 20 %, the DHT22 has failed for 30 s,
or the pump has run for 10 minutes non-stop. At most one message per problem
every 15 minutes, plus a "back to normal" message when it clears.

## Timeline

- Until 8 Nov: cloud sync, dashboard, manual control, settings; testing,
  backup demo video, proposal update (sections 1.3, 1.4, 1.7)
- 9–10 Nov: advisor demo
- After: login, security rules, Telegram alerts, then the report
