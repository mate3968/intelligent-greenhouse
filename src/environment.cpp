// Simulated environment ("digital twin").
//
// A virtual sun rises at 06:00 and sets at 18:00. From it:
//   Light        follows the sun's height, with random passing clouds.
//                It measures sunlight only, as a real greenhouse light sensor
//                is placed so the grow light does not switch itself off.
//   Temperature  outside air (coolest ~03:00, warmest ~15:00) plus solar
//                heating inside the greenhouse. The fan vents most of the
//                solar heat away.
//   Humidity     falls as temperature rises (warm air holds more water), rises
//                with water evaporating from the soil and while the pump runs,
//                and falls while the fan swaps in drier outside air.
//   Soil         dries by evaporation, driven by sunlight and by the vapour
//                pressure deficit (VPD): how much more water the air could
//                hold. VPD grows exponentially with temperature and shrinks
//                with humidity, so hot dry air (above ~30 °C) dries the soil
//                several times faster than a cool humid night. The pump wets it.
// Values change gradually (exponential approach), never in jumps.

#include "environment.h"

#include <Arduino.h>
#include <math.h>

namespace {

const float DAY_SECONDS = 24 * 3600.0;
const float REAL_SECONDS_PER_DAY = 12 * 60.0;
const float SIM_SPEED = DAY_SECONDS / REAL_SECONDS_PER_DAY;  // simulated s per real s
const float MAX_STEP_REAL_S = 5;  // cap a long pause so the model does not leap

const float START_HOUR = 6;
const float PEAK_LUX = 30000;     // clear midday inside the greenhouse
const float TWILIGHT_LUX = 30;
const float NIGHT_LUX = 0.5;

bool started = false;
unsigned long lastMs = 0;
float simSeconds = START_HOUR * 3600;  // simulated time since day 1, 00:00
float temperature, humidity, soil;
float cloud = 1, cloudTarget = 1;      // 1 = clear sky, lower = cloudier
float nextCloudChange;

float randomBetween(float lo, float hi) {
  return lo + (hi - lo) * (esp_random() / 4294967295.0f);
}

// Saturation vapour pressure in kPa (Tetens formula).
float saturationVapourPressure(float tempC) {
  return 0.6108f * expf(17.27f * tempC / (tempC + 237.3f));
}

// Moves `value` toward `target`; `tauMinutes` is how quickly (simulated time).
float approach(float value, float target, float tauMinutes, float dtSeconds) {
  return target + (value - target) * expf(-dtSeconds / (tauMinutes * 60));
}

}  // namespace

Readings envStep(const DeviceStates &devices, unsigned long nowMs) {
  if (!started) {
    started = true;
    lastMs = nowMs;
    temperature = 19;
    humidity = 82;
    soil = 55;
    nextCloudChange = simSeconds + randomBetween(1800, 5400);
  }

  float dt = min((nowMs - lastMs) / 1000.0f, MAX_STEP_REAL_S) * SIM_SPEED;
  lastMs = nowMs;
  simSeconds += dt;

  float dayFraction = fmodf(simSeconds, DAY_SECONDS) / DAY_SECONDS;
  float sun = sinf(2 * PI * (dayFraction - 0.25f));  // 0 at 06:00, 1 at noon

  // Clouds: every 20-80 simulated minutes the sky changes; 60 % chance clear.
  if (simSeconds >= nextCloudChange) {
    cloudTarget = randomBetween(0, 1) < 0.6 ? 1.0 : randomBetween(0.25, 0.6);
    nextCloudChange = simSeconds + randomBetween(1200, 4800);
  }
  cloud = approach(cloud, cloudTarget, 8, dt);

  float daylight = sun > 0 ? PEAK_LUX * powf(sun, 1.3) * cloud : 0;
  float twilight = TWILIGHT_LUX * constrain((sun + 0.1f) / 0.1f, 0.0f, 1.0f);
  float lux = (NIGHT_LUX + twilight + daylight) * randomBetween(0.98, 1.02);

  float outside = 24 + 7 * sinf(2 * PI * (dayFraction - 0.375f));
  float solarHeat = 8 * daylight / PEAK_LUX;
  float tempTarget = outside + (devices.fan ? 0.25f : 1.0f) * solarHeat;
  temperature = approach(temperature, tempTarget, devices.fan ? 10 : 25, dt) +
                randomBetween(-0.05, 0.05);

  // Evaporation (% soil moisture per simulated hour): ~0.8 on a cool humid
  // night, ~5 at a hot dry noon.
  float vpd = saturationVapourPressure(temperature) * (1 - humidity / 100);
  float dryingPerHour = 0.3f + 1.6f * vpd + 2.0f * daylight / PEAK_LUX;

  float humidTarget = 85 - 1.6f * (temperature - 17)
                      + 1.0f * (dryingPerHour - 1)   // evaporated water enters the air
                      + (devices.pump ? 5 : 0)
                      - (devices.fan ? 6 : 0);       // venting brings in drier air
  humidity = constrain(approach(humidity, humidTarget, 15, dt) + randomBetween(-0.3, 0.3),
                       20.0f, 100.0f);

  float hours = dt / 3600;
  float wateringPerHour = devices.pump ? 30 : 0;
  soil = constrain(soil + (wateringPerHour - dryingPerHour) * hours, 0.0f, 100.0f);

  return Readings{temperature, humidity, (int)roundf(soil), lux, true};
}

void envClock(char *buf, size_t size) {
  int minutes = (int)(fmodf(simSeconds, DAY_SECONDS) / 60);
  snprintf(buf, size, "%02d:%02d", minutes / 60, minutes % 60);
}
