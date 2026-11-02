// Intelligent Greenhouse Monitoring and Automation System
// Phase 1: read sensors and control devices locally (no cloud yet).
//
// Sensors (simulated in Wokwi):
//   DHT22         temperature + air humidity   GPIO 32
//   LDR module    light level (analog)         GPIO 34
//   Slide pot     soil moisture stand-in       GPIO 35
// Actuators:
//   Fan           servo, sweeps while on        GPIO 18
//   Pump          stepper via A4988, spins      GPIO 2 (STEP)
//   Grow light    16-LED NeoPixel ring          GPIO 15
// Display: 16x2 LCD over I2C (SDA 21, SCL 22)
//
// Analog sensors use GPIO 34/35 because they are ADC1 pins.
// ADC2 pins stop working while Wi-Fi is on, and Wi-Fi comes in Phase 2.

#include <Arduino.h>
#include <DHT.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include <ESP32Servo.h>
#include <Adafruit_NeoPixel.h>

const int PIN_DHT = 32;
const int PIN_LIGHT = 34;
const int PIN_SOIL = 35;
const int PIN_FAN = 18;
const int PIN_PUMP_STEP = 2;
const int PIN_GROW_LIGHT = 15;
const int GROW_LIGHT_PIXELS = 16;

// Thresholds. Each device has an ON and an OFF point (hysteresis),
// so it does not flicker when a value sits right at the limit.
// In a later phase these will be set from the dashboard.
const float FAN_ON_TEMP = 30.0;     // fan on above 30 °C
const float FAN_OFF_TEMP = 28.0;    // fan off below 28 °C
const int PUMP_ON_SOIL = 35;        // pump on when soil is drier than 35 %
const int PUMP_OFF_SOIL = 45;       // pump off when soil is wetter than 45 %
const int LIGHT_ON_LEVEL = 30;      // grow light on when light is below 30 %
const int LIGHT_OFF_LEVEL = 40;     // grow light off when light is above 40 %

// The DHT22 only allows one read every 2 s; between reads the library returns
// its last value, so temperature and humidity refresh every other update.
const unsigned long READ_INTERVAL_MS = 1000;
const unsigned long FAN_STEP_MS = 15;          // servo sweep speed
const int FAN_STEP_DEG = 4;
const unsigned long PUMP_STEP_US = 2500;       // 400 steps/s = 2 turns/s

DHT dht(PIN_DHT, DHT22);
LiquidCrystal_I2C lcd(0x27, 16, 2);
Servo fanServo;
Adafruit_NeoPixel growLight(GROW_LIGHT_PIXELS, PIN_GROW_LIGHT, NEO_GRB + NEO_KHZ800);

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
unsigned long lastFanStep = 0;
unsigned long lastPumpStep = 0;
int fanAngle = 90;
int fanDirection = 1;

Readings readSensors() {
  Readings r;
  r.temperature = dht.readTemperature();
  r.humidity = dht.readHumidity();
  r.dhtOk = !isnan(r.temperature) && !isnan(r.humidity);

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

  bool wasGrowLightOn = growLightOn;
  if (!growLightOn && r.lightPct < LIGHT_ON_LEVEL) growLightOn = true;
  else if (growLightOn && r.lightPct > LIGHT_OFF_LEVEL) growLightOn = false;

  if (growLightOn != wasGrowLightOn) {
    growLight.fill(growLightOn ? growLight.Color(180, 0, 255) : 0);
    growLight.show();
  }
}

// The servo cannot spin continuously, so while the fan is on it sweeps
// back and forth like an oscillating fan. When off it rests at 90°.
void runFan(unsigned long now) {
  if (!fanOn) {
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
  if (!pumpOn) return;
  unsigned long now = micros();
  if (now - lastPumpStep < PUMP_STEP_US) return;
  lastPumpStep = now;

  digitalWrite(PIN_PUMP_STEP, HIGH);
  delayMicroseconds(2);
  digitalWrite(PIN_PUMP_STEP, LOW);
}

void printSerialHeader() {
  Serial.print("\r\n  Temp   Humid   Soil  Light |  Fan  Pump  Light\r\n");
  Serial.print("-------------------------------+------------------\r\n");
}

// Rows start with \r and have no line ending, so each one overwrites the
// last and the table stays on one live line. All rows must be the same width.
void printSerial(const Readings &r) {
  Serial.print("\r");
  if (r.dhtOk) {
    Serial.printf("%5.1fC   %3.0f%%", r.temperature, r.humidity);
  } else {
    Serial.print(" --.-C    --%");
  }
  Serial.printf("   %3d%%   %3d%% |  %-4s %-4s  %-4s",
                r.soilPct, r.lightPct,
                fanOn ? "ON" : "off", pumpOn ? "ON" : "off", growLightOn ? "ON" : "off");
}

void showOnLcd(const Readings &r) {
  char text[17];
  char line[17];

  if (r.dhtOk) {
    snprintf(text, sizeof(text), "T:%4.1fC H:%3.0f%%", r.temperature, r.humidity);
  } else {
    snprintf(text, sizeof(text), "T: --.-C H: --%%");
  }
  snprintf(line, sizeof(line), "%-16s", text);
  lcd.setCursor(0, 0);
  lcd.print(line);

  snprintf(text, sizeof(text), "S:%3d%%  L:%3d%%", r.soilPct, r.lightPct);
  snprintf(line, sizeof(line), "%-16s", text);
  lcd.setCursor(0, 1);
  lcd.print(line);
}

void setup() {
  Serial.begin(115200);
  // ANSI codes: clear the terminal of the previous run and the boot messages.
  Serial.print("\033[2J\033[3J\033[H");

  pinMode(PIN_PUMP_STEP, OUTPUT);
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

  Serial.print("Smart Greenhouse - Phase 1 (local control)\r\n");
  printSerialHeader();
}

void loop() {
  unsigned long now = millis();

  if (now - lastRead >= READ_INTERVAL_MS) {
    lastRead = now;
    Readings r = readSensors();
    updateDevices(r);
    printSerial(r);
    showOnLcd(r);
  }

  runFan(now);
  runPump();
}
