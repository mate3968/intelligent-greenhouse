// Types and state shared between the control loop (core 1) and the
// cloud task (core 0). Always hold sharedMutex while touching `shared`.
#pragma once

#include <Arduino.h>
#include <freertos/FreeRTOS.h>
#include <freertos/semphr.h>

enum class Mode : uint8_t { Auto, On, Off };

enum class CloudStatus : uint8_t { Disabled, ConnectingWifi, Ok, Error };

// Control thresholds. Each device has an ON and an OFF point (hysteresis).
struct Settings {
  float fanOnTemp;     // fan on above this (°C)
  float fanOffTemp;    // fan off below this (°C)
  float fanOnHumid;    // fan also on above this (% RH), against fungal disease
  float fanOffHumid;   // ...and off below this (% RH)
  int pumpOnSoil;      // pump on below this (%)
  int pumpOffSoil;     // pump off above this (%)
  float lightOnLux;    // grow light on below this (lux)
  float lightOffLux;   // grow light off above this (lux)
};

struct Readings {
  float temperature;
  float humidity;
  int soilPct;
  float lux;
  bool dhtOk;
};

struct DeviceModes {
  Mode fan;
  Mode pump;
  Mode growLight;
};

struct DeviceStates {
  bool fan;
  bool pump;
  bool growLight;
};

// Why the devices are in their current state, for the dashboard.
struct DeviceReasons {
  bool fanForHeat;         // automatic fan rule: too hot
  bool fanForHumidity;     // automatic fan rule: too humid
  long pumpManualLeftS;    // seconds until a manual pump "On" returns to Auto, -1 if none
};

struct SharedState {
  Readings readings;
  bool hasReadings;
  DeviceStates devices;
  DeviceReasons reasons;
  Settings settings;
  DeviceModes modes;            // as last received from the dashboard
  bool pumpTimeoutPending;      // control loop reset pump to Auto; cloud must write it back
  bool simulated;               // readings come from the day/night model
  char simClock[6];             // simulated time "HH:MM" (when simulated)
  CloudStatus cloudStatus;
  unsigned long lastSyncMs;     // millis() of the last fully successful cloud cycle
};

extern SharedState shared;
extern SemaphoreHandle_t sharedMutex;

extern const Settings DEFAULT_SETTINGS;

bool validSettings(const Settings &s);
bool sameSettings(const Settings &a, const Settings &b);
const char *modeName(Mode m);
Mode parseMode(const char *text);  // unknown or missing text -> Auto

void loadSettingsFromFlash(Settings &out);
void saveSettingsToFlash(const Settings &s);
