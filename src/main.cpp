// Intelligent Greenhouse Monitoring and Automation System
// Phase 1: read sensors and control devices locally (no cloud yet).
//
// Sensors (simulated in Wokwi):
//   DHT22         temperature + air humidity   GPIO 15
//   LDR module    light level (analog)         GPIO 34
//   Slide pot     soil moisture stand-in       GPIO 35
// Actuators (LEDs stand in for relays):
//   Fan           GPIO 26
//   Pump          GPIO 27
//   Grow light    GPIO 25
// Display: 16x2 LCD over I2C (SDA 21, SCL 22)
//
// Analog sensors use GPIO 34/35 because they are ADC1 pins.
// ADC2 pins stop working while Wi-Fi is on, and Wi-Fi comes in Phase 2.

#include <Arduino.h>
#include <DHTesp.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>

const int PIN_DHT = 15;
const int PIN_LIGHT = 34;
const int PIN_SOIL = 35;
const int PIN_FAN = 26;
const int PIN_PUMP = 27;
const int PIN_GROW_LIGHT = 25;

// Thresholds. Each device has an ON and an OFF point (hysteresis),
// so it does not flicker when a value sits right at the limit.
// In a later phase these will be set from the dashboard.
const float FAN_ON_TEMP = 30.0;     // fan on above 30 °C
const float FAN_OFF_TEMP = 28.0;    // fan off below 28 °C
const int PUMP_ON_SOIL = 35;        // pump on when soil is drier than 35 %
const int PUMP_OFF_SOIL = 45;       // pump off when soil is wetter than 45 %
const int LIGHT_ON_LEVEL = 30;      // grow light on when light is below 30 %
const int LIGHT_OFF_LEVEL = 40;     // grow light off when light is above 40 %

const unsigned long READ_INTERVAL_MS = 2000;  // DHT22 needs >= 2 s between reads

DHTesp dht;
LiquidCrystal_I2C lcd(0x27, 16, 2);

struct Readings {
  float temperature;
  float humidity;
  int soilPct;
  int lightPct;
  bool dhtOk;
};

bool fanOn = false;
bool pumpOn = false;
bool growLightOn = false;
unsigned long lastRead = 0;

Readings readSensors() {
  Readings r;
  TempAndHumidity th = dht.getTempAndHumidity();
  r.dhtOk = dht.getStatus() == DHTesp::ERROR_NONE;
  r.temperature = th.temperature;
  r.humidity = th.humidity;

  // ESP32 ADC is 12-bit: 0..4095.
  r.soilPct = map(analogRead(PIN_SOIL), 0, 4095, 0, 100);
  // The LDR module's output voltage drops as light gets brighter,
  // so invert it: 100 % = bright, 0 % = dark.
  r.lightPct = 100 - map(analogRead(PIN_LIGHT), 0, 4095, 0, 100);
  return r;
}

void updateDevices(const Readings &r) {
  if (r.dhtOk) {
    if (!fanOn && r.temperature > FAN_ON_TEMP) fanOn = true;
    else if (fanOn && r.temperature < FAN_OFF_TEMP) fanOn = false;
  }

  if (!pumpOn && r.soilPct < PUMP_ON_SOIL) pumpOn = true;
  else if (pumpOn && r.soilPct > PUMP_OFF_SOIL) pumpOn = false;

  if (!growLightOn && r.lightPct < LIGHT_ON_LEVEL) growLightOn = true;
  else if (growLightOn && r.lightPct > LIGHT_OFF_LEVEL) growLightOn = false;

  digitalWrite(PIN_FAN, fanOn ? HIGH : LOW);
  digitalWrite(PIN_PUMP, pumpOn ? HIGH : LOW);
  digitalWrite(PIN_GROW_LIGHT, growLightOn ? HIGH : LOW);
}

void printSerial(const Readings &r) {
  if (r.dhtOk) {
    Serial.printf("Temp %.1f C | Hum %.0f %% | ", r.temperature, r.humidity);
  } else {
    Serial.print("DHT22 read error | ");
  }
  Serial.printf("Soil %d %% | Light %d %% || Fan %s | Pump %s | Light %s\n",
                r.soilPct, r.lightPct,
                fanOn ? "ON" : "off", pumpOn ? "ON" : "off", growLightOn ? "ON" : "off");
}

void showOnLcd(const Readings &r) {
  char line1[17];
  char line2[17];
  if (r.dhtOk) {
    snprintf(line1, sizeof(line1), "T%4.1fC H%3.0f%%S%3d", r.temperature, r.humidity, r.soilPct);
  } else {
    snprintf(line1, sizeof(line1), "DHT ERR   S%3d%%", r.soilPct);
  }
  snprintf(line2, sizeof(line2), "L%3d%% %s %s %s", r.lightPct,
           fanOn ? "FAN" : "---", pumpOn ? "PMP" : "---", growLightOn ? "LGT" : "---");

  lcd.setCursor(0, 0);
  lcd.print(line1);
  lcd.setCursor(0, 1);
  lcd.print(line2);
}

void setup() {
  Serial.begin(115200);

  pinMode(PIN_FAN, OUTPUT);
  pinMode(PIN_PUMP, OUTPUT);
  pinMode(PIN_GROW_LIGHT, OUTPUT);
  analogReadResolution(12);

  dht.setup(PIN_DHT, DHTesp::DHT22);

  lcd.init();
  lcd.backlight();
  lcd.print("Smart Greenhouse");
  lcd.setCursor(0, 1);
  lcd.print("Starting...");

  Serial.println("Smart Greenhouse - Phase 1 (local control)");
}

void loop() {
  if (millis() - lastRead < READ_INTERVAL_MS) return;
  lastRead = millis();

  Readings r = readSensors();
  updateDevices(r);
  printSerial(r);
  showOnLcd(r);
}
