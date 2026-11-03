#include "shared.h"

#include <Preferences.h>
#include <math.h>
#include <string.h>

SharedState shared;
SemaphoreHandle_t sharedMutex;

const Settings DEFAULT_SETTINGS = {
  30.0, 28.0,   // fan, temperature
  85.0, 80.0,   // fan, humidity
  35, 45,       // pump
  50.0, 100.0,  // grow light
};

bool validSettings(const Settings &s) {
  bool numbersOk = isfinite(s.fanOnTemp) && isfinite(s.fanOffTemp) &&
                   isfinite(s.fanOnHumid) && isfinite(s.fanOffHumid) &&
                   isfinite(s.lightOnLux) && isfinite(s.lightOffLux);
  return numbersOk &&
         s.fanOffTemp >= -40 && s.fanOnTemp <= 80 && s.fanOffTemp < s.fanOnTemp &&
         s.fanOffHumid >= 0 && s.fanOnHumid <= 100 && s.fanOffHumid < s.fanOnHumid &&
         s.pumpOnSoil >= 0 && s.pumpOffSoil <= 100 && s.pumpOnSoil < s.pumpOffSoil &&
         s.lightOnLux >= 0 && s.lightOffLux <= 100000 && s.lightOnLux < s.lightOffLux;
}

bool sameSettings(const Settings &a, const Settings &b) {
  return a.fanOnTemp == b.fanOnTemp && a.fanOffTemp == b.fanOffTemp &&
         a.fanOnHumid == b.fanOnHumid && a.fanOffHumid == b.fanOffHumid &&
         a.pumpOnSoil == b.pumpOnSoil && a.pumpOffSoil == b.pumpOffSoil &&
         a.lightOnLux == b.lightOnLux && a.lightOffLux == b.lightOffLux;
}

const char *modeName(Mode m) {
  switch (m) {
    case Mode::On: return "on";
    case Mode::Off: return "off";
    default: return "auto";
  }
}

Mode parseMode(const char *text) {
  if (text && strcmp(text, "on") == 0) return Mode::On;
  if (text && strcmp(text, "off") == 0) return Mode::Off;
  return Mode::Auto;
}

// Settings are kept in flash so a restart while offline still uses the
// last thresholds set from the dashboard instead of the defaults.
void loadSettingsFromFlash(Settings &out) {
  Preferences prefs;
  prefs.begin("greenhouse", true);
  Settings stored;
  bool found = prefs.getBytesLength("settings") == sizeof(Settings) &&
               prefs.getBytes("settings", &stored, sizeof(Settings)) == sizeof(Settings);
  prefs.end();
  out = (found && validSettings(stored)) ? stored : DEFAULT_SETTINGS;
}

void saveSettingsToFlash(const Settings &s) {
  Preferences prefs;
  prefs.begin("greenhouse", false);
  prefs.putBytes("settings", &s, sizeof(Settings));
  prefs.end();
}
