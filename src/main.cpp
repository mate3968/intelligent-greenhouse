// Intelligent Greenhouse Monitoring and Automation System
// Phase 2: local control + Firebase cloud sync.
//
// Sensors (simulated in Wokwi):
//   DHT22         temperature + air humidity   GPIO 32
//   LDR module    light level (analog)         GPIO 34
//   Slide pot     soil moisture stand-in       GPIO 35
//   Slide switch  left = sensors, right = simulated day/night model   GPIO 13
// Actuators:
//   Fan           servo, sweeps while on        GPIO 18
//   Pump          stepper via A4988, spins      GPIO 2 (STEP)
//   Grow light    16-LED NeoPixel ring          GPIO 15
// Display: 16x2 LCD over I2C (SDA 21, SCL 22)
//
// Analog sensors use GPIO 34/35 because they are ADC1 pins.
// ADC2 pins stop working while Wi-Fi is on.
//
// This file runs on core 1: sensors, control decisions, actuators, display.
// cloud.cpp runs on core 0 and exchanges data through `shared` (shared.h).

#include <Arduino.h>
#include <DHT.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include <ESP32Servo.h>
#include <Adafruit_NeoPixel.h>
#include <math.h>

#include "cloud.h"
#include "environment.h"
#include "shared.h"

const int PIN_DHT = 32;
const int PIN_LIGHT = 34;
const int PIN_SOIL = 35;
const int PIN_FAN = 18;
const int PIN_PUMP_STEP = 2;
const int PIN_GROW_LIGHT = 15;
// Switch right connects the pin to 3V3 = simulated. Left, or a missing or
// broken switch, leaves it pulled down = real sensors (the safe default).
const int PIN_MODE_SWITCH = 13;
const int GROW_LIGHT_PIXELS = 16;

// LDR module constants, matching the Wokwi part's defaults (rl10, gamma)
// and its 10 kΩ divider resistor. Used to convert the reading to lux.
const float LDR_GAMMA = 0.7;
const float LDR_RL10_KOHM = 50;
const float LDR_FIXED_OHM = 10000;
const float MAX_LUX = 100000;

// The DHT22 only allows one read every 2 s; between reads the library returns
// its last value, so temperature and humidity refresh every other update.
const unsigned long READ_INTERVAL_MS = 1000;
const unsigned long FAN_STEP_MS = 15;          // servo sweep speed
const int FAN_STEP_DEG = 4;
const unsigned long PUMP_STEP_US = 2500;       // 400 steps/s = 2 turns/s
// A manual "On" for the pump falls back to Auto after this long, so a
// forgotten override cannot flood the greenhouse.
const unsigned long PUMP_MANUAL_MAX_MS = 5UL * 60 * 1000;
// With no successful cloud sync for this long the system counts as offline:
// manual overrides are dropped and automatic control continues.
const unsigned long OFFLINE_AFTER_MS = 10000;

DHT dht(PIN_DHT, DHT22);
LiquidCrystal_I2C lcd(0x27, 16, 2);
Servo fanServo;
Adafruit_NeoPixel growLight(GROW_LIGHT_PIXELS, PIN_GROW_LIGHT, NEO_GRB + NEO_KHZ800);

// What automatic control alone would do (kept separately so hysteresis
// continues correctly when a device goes back from manual to Auto).
DeviceStates autoStates = {false, false, false};
// The fan has two reasons to run, each with its own hysteresis.
bool fanForHeat = false;
bool fanForHumidity = false;
// What the devices are actually doing after applying Auto/On/Off.
DeviceStates devices = {false, false, false};
DeviceModes activeModes = {Mode::Auto, Mode::Auto, Mode::Auto};

unsigned long lastRead = 0;
unsigned long lastFanStep = 0;
unsigned long lastPumpStep = 0;
unsigned long pumpManualSince = 0;
int fanAngle = 90;
int fanDirection = 1;
bool growLightShown = false;

float luxFromAdc(int raw) {
  float ratio = raw / 4095.0;  // AO voltage as a fraction of VCC
  if (ratio >= 0.999) return 0;
  if (ratio <= 0.0001) return MAX_LUX;
  float ldrOhm = LDR_FIXED_OHM * ratio / (1 - ratio);
  float lux = pow(LDR_RL10_KOHM * 1e3 * pow(10, LDR_GAMMA) / ldrOhm, 1 / LDR_GAMMA);
  return min(lux, MAX_LUX);
}

Readings readSensors() {
  Readings r;
  r.temperature = dht.readTemperature();
  r.humidity = dht.readHumidity();
  r.dhtOk = !isnan(r.temperature) && !isnan(r.humidity);

  // ESP32 ADC is 12-bit: 0..4095.
  r.soilPct = map(analogRead(PIN_SOIL), 0, 4095, 0, 100);
  r.lux = luxFromAdc(analogRead(PIN_LIGHT));
  return r;
}

void updateAutoStates(const Readings &r, const Settings &s) {
  if (r.dhtOk) {
    if (!fanForHeat && r.temperature > s.fanOnTemp) fanForHeat = true;
    else if (fanForHeat && r.temperature < s.fanOffTemp) fanForHeat = false;

    if (!fanForHumidity && r.humidity > s.fanOnHumid) fanForHumidity = true;
    else if (fanForHumidity && r.humidity < s.fanOffHumid) fanForHumidity = false;
  }
  autoStates.fan = fanForHeat || fanForHumidity;

  if (!autoStates.pump && r.soilPct < s.pumpOnSoil) autoStates.pump = true;
  else if (autoStates.pump && r.soilPct > s.pumpOffSoil) autoStates.pump = false;

  if (!autoStates.growLight && r.lux < s.lightOnLux) autoStates.growLight = true;
  else if (autoStates.growLight && r.lux > s.lightOffLux) autoStates.growLight = false;
}

bool applyMode(Mode mode, bool autoState) {
  if (mode == Mode::On) return true;
  if (mode == Mode::Off) return false;
  return autoState;
}

// Picks the modes to use: the dashboard's while online, all Auto while
// offline. Also enforces the pump's manual time limit.
DeviceModes chooseModes(const DeviceModes &fromCloud, bool online, unsigned long now,
                        bool &pumpTimedOut) {
  DeviceModes modes = online ? fromCloud : DeviceModes{Mode::Auto, Mode::Auto, Mode::Auto};

  pumpTimedOut = false;
  if (modes.pump == Mode::On) {
    if (activeModes.pump != Mode::On) pumpManualSince = now;
    if (now - pumpManualSince >= PUMP_MANUAL_MAX_MS) {
      modes.pump = Mode::Auto;
      pumpTimedOut = true;
    }
  }
  return modes;
}

void showGrowLight() {
  if (devices.growLight == growLightShown) return;
  growLightShown = devices.growLight;
  growLight.fill(growLightShown ? growLight.Color(180, 0, 255) : 0);
  growLight.show();
}

// The servo cannot spin continuously, so while the fan is on it sweeps
// back and forth like an oscillating fan. When off it rests at 90°.
void runFan(unsigned long now) {
  if (!devices.fan) {
    if (fanAngle != 90) {
      fanAngle = 90;
      fanServo.write(fanAngle);
    }
    return;
  }
  if (now - lastFanStep < FAN_STEP_MS) return;
  lastFanStep = now;

  fanAngle += fanDirection * FAN_STEP_DEG;
  if (fanAngle >= 180 || fanAngle <= 0) {
    fanAngle = constrain(fanAngle, 0, 180);
    fanDirection = -fanDirection;
  }
  fanServo.write(fanAngle);
}

// Each pulse on STEP turns the stepper one step (1.8°).
void runPump() {
  if (!devices.pump) return;
  unsigned long now = micros();
  if (now - lastPumpStep < PUMP_STEP_US) return;
  lastPumpStep = now;

  digitalWrite(PIN_PUMP_STEP, HIGH);
  delayMicroseconds(2);
  digitalWrite(PIN_PUMP_STEP, LOW);
}

const char *cloudLabel(CloudStatus status, bool online) {
  switch (status) {
    case CloudStatus::Disabled: return "off";
    case CloudStatus::ConnectingWifi: return "wifi";
    default: return online ? "ok" : "err";
  }
}

// "ON"/"off", with * when set manually from the dashboard.
const char *deviceLabel(bool on, Mode mode) {
  if (mode == Mode::Auto) return on ? "ON" : "off";
  return on ? "ON*" : "off*";
}

void printSerialHeader() {
  Serial.print("\r\n  Temp  Humid   Soil     Light | Fan  Pump Light | Cloud | Sim\r\n");
  Serial.print("-------------------------------+-----------------+-------+------\r\n");
}

// Rows start with \r and have no line ending, so each one overwrites the
// last and the table stays on one live line. All rows must be the same width.
// The Sim column shows the simulated time of day, or "off" for real sensors.
void printSerial(const Readings &r, const char *cloud, const char *simClock) {
  Serial.print("\r");
  if (r.dhtOk) {
    Serial.printf("%5.1fC   %3.0f%%", r.temperature, r.humidity);
  } else {
    Serial.print(" --.-C    --%");
  }
  Serial.printf("   %3d%%  %6.0flx | %-4s %-4s %-5s | %-5s | %-5s",
                r.soilPct, r.lux,
                deviceLabel(devices.fan, activeModes.fan),
                deviceLabel(devices.pump, activeModes.pump),
                deviceLabel(devices.growLight, activeModes.growLight),
                cloud, simClock ? simClock : "off");
}

// Last character of line 1: * online, ! offline/connecting, - cloud not set up.
// In simulated mode line 1 starts with "SIM" and the simulated time.
void showOnLcd(const Readings &r, CloudStatus status, bool online, const char *simClock) {
  char text[17];
  char line[17];
  char cloudMark = status == CloudStatus::Disabled ? '-' : (online ? '*' : '!');

  if (simClock) {
    snprintf(text, sizeof(text), "SIM %s T%4.1f", simClock, r.temperature);
    snprintf(line, sizeof(line), "%-15.15s%c", text, cloudMark);
    lcd.setCursor(0, 0);
    lcd.print(line);
    snprintf(text, sizeof(text), "H%3.0f S%3d L%5.0f", r.humidity, r.soilPct, min(r.lux, 99999.0f));
    snprintf(line, sizeof(line), "%-16.16s", text);
    lcd.setCursor(0, 1);
    lcd.print(line);
    return;
  }

  if (r.dhtOk) {
    snprintf(text, sizeof(text), "T:%4.1fC H:%3.0f%%", r.temperature, r.humidity);
  } else {
    snprintf(text, sizeof(text), "T: --.-C H: --%%");
  }
  snprintf(line, sizeof(line), "%-15.15s%c", text, cloudMark);
  lcd.setCursor(0, 0);
  lcd.print(line);

  snprintf(text, sizeof(text), "S:%3d%% L:%5.0flx", r.soilPct, min(r.lux, 99999.0f));
  snprintf(line, sizeof(line), "%-16s", text);
  lcd.setCursor(0, 1);
  lcd.print(line);
}

void controlCycle(unsigned long now) {
  // The model reacts to the devices' states from the previous cycle.
  bool simulated = digitalRead(PIN_MODE_SWITCH) == HIGH;
  Readings r = simulated ? envStep(devices, now) : readSensors();
  char simClock[6];
  if (simulated) envClock(simClock, sizeof(simClock));

  xSemaphoreTake(sharedMutex, portMAX_DELAY);
  Settings settings = shared.settings;
  DeviceModes cloudModes = shared.modes;
  CloudStatus status = shared.cloudStatus;
  bool online = status == CloudStatus::Ok && now - shared.lastSyncMs < OFFLINE_AFTER_MS;
  xSemaphoreGive(sharedMutex);

  bool pumpTimedOut;
  updateAutoStates(r, settings);
  activeModes = chooseModes(cloudModes, online, now, pumpTimedOut);
  devices.fan = applyMode(activeModes.fan, autoStates.fan);
  devices.pump = applyMode(activeModes.pump, autoStates.pump);
  devices.growLight = applyMode(activeModes.growLight, autoStates.growLight);

  DeviceReasons reasons = {
    fanForHeat, fanForHumidity,
    activeModes.pump == Mode::On ? (long)((PUMP_MANUAL_MAX_MS - (now - pumpManualSince)) / 1000) : -1,
  };

  xSemaphoreTake(sharedMutex, portMAX_DELAY);
  shared.readings = r;
  shared.hasReadings = true;
  shared.devices = devices;
  shared.reasons = reasons;
  shared.simulated = simulated;
  if (simulated) memcpy(shared.simClock, simClock, sizeof(simClock));
  if (pumpTimedOut) {
    shared.modes.pump = Mode::Auto;
    shared.pumpTimeoutPending = true;
  }
  xSemaphoreGive(sharedMutex);

  showGrowLight();
  printSerial(r, cloudLabel(status, online), simulated ? simClock : nullptr);
  showOnLcd(r, status, online, simulated ? simClock : nullptr);
}

void setup() {
  Serial.begin(115200);
  // ANSI codes: clear the terminal of the previous run and the boot messages.
  Serial.print("\033[2J\033[3J\033[H");

  sharedMutex = xSemaphoreCreateMutex();
  shared = {};
  shared.modes = {Mode::Auto, Mode::Auto, Mode::Auto};
  shared.cloudStatus = cloudConfigured() ? CloudStatus::ConnectingWifi : CloudStatus::Disabled;
  loadSettingsFromFlash(shared.settings);

  pinMode(PIN_PUMP_STEP, OUTPUT);
  pinMode(PIN_MODE_SWITCH, INPUT_PULLDOWN);
  analogReadResolution(12);

  dht.begin();

  fanServo.setPeriodHertz(50);
  fanServo.attach(PIN_FAN, 500, 2400);
  fanServo.write(fanAngle);

  growLight.begin();
  growLight.setBrightness(120);
  growLight.clear();
  growLight.show();

  lcd.init();
  lcd.backlight();
  lcd.print("Smart Greenhouse");
  lcd.setCursor(0, 1);
  lcd.print("Starting...");

  Serial.print("Smart Greenhouse - Phase 2 (local control + cloud)\r\n");
  if (!cloudConfigured()) {
    Serial.print("Cloud off: set FIREBASE_DB_URL in include/secrets.h\r\n");
  }
  printSerialHeader();

  startCloudTask();
}

void loop() {
  unsigned long now = millis();

  if (now - lastRead >= READ_INTERVAL_MS) {
    lastRead = now;
    controlCycle(now);
  }

  runFan(now);
  runPump();
}
