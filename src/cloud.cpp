// Firebase Realtime Database sync over plain HTTPS (REST API).
//
// Runs as its own FreeRTOS task on core 0 so slow network calls never stall
// the control loop, servo or stepper on core 1. Each cycle (every 2 s, or
// as fast as the network allows) it:
//   1. writes live readings and device states   PUT   /greenhouse/live
//   2. writes back a pump timeout, if any        PATCH /greenhouse/control
//   3. reads Auto/On/Off modes                   GET   /greenhouse/control
//   4. every 3rd cycle, reads thresholds         GET   /greenhouse/settings
// and every 60 s appends a history point          POST  /greenhouse/history
//
// Database layout:
//   greenhouse/live      { temp, humid, soil, lux, dhtOk, fan, pump, growLight,
//                          fanMode, pumpMode, growLightMode, fanForHeat,
//                          fanForHumidity, pumpManualLeftS, simulated,
//                          simClock, updatedAt }
//   greenhouse/settings  { fanOnTemp, fanOffTemp, fanOnHumid, fanOffHumid,
//                          pumpOnSoil, pumpOffSoil, lightOnLux, lightOffLux }
//   greenhouse/control   { fan, pump, growLight }   each "auto" | "on" | "off"
//   greenhouse/history/<push id>  { temp, humid, soil, lux, sim, ts }
//
// Timestamps use Firebase's server time ({".sv": "timestamp"}) because the
// ESP32 has no real-time clock.

#include "cloud.h"

#include <ArduinoJson.h>
#include <esp_task_wdt.h>
#include <HTTPClient.h>
#include <WiFi.h>
#include <WiFiClientSecure.h>

#include "secrets.h"
#include "shared.h"

namespace {

const unsigned long SYNC_INTERVAL_MS = 2000;
const unsigned long HISTORY_INTERVAL_MS = 60000;
// Thresholds change rarely, so they are read only every few cycles; this
// keeps each cycle short so manual On/Off buttons respond quickly.
// (Each HTTPS request takes ~1-2 s through the Wokwi network gateway.)
const unsigned SETTINGS_EVERY_N_CYCLES = 3;
const uint16_t HTTP_TIMEOUT_MS = 5000;

// TLS without certificate checking: traffic is encrypted, but the server's
// identity is not verified. Acceptable for the simulator demo; pinning
// Google's root certificate is planned with the Week 3 security work.
WiFiClientSecure tlsClient;
HTTPClient http;

// The ESP32 signs in to Firebase with its own account and sends the ID token
// it receives with every request; the database rules give that account the
// role "device". Tokens last one hour, so a new one is fetched before that.
const unsigned long TOKEN_LIFETIME_MS = 50UL * 60UL * 1000UL;
String idToken;
unsigned long tokenAt = 0;

bool deviceAccountConfigured() {
  return strlen(DEVICE_EMAIL) > 0;
}

// Signs in with the device account (Firebase Auth REST API).
bool signIn() {
  http.end();
  tlsClient.stop();  // the open connection is to the database, a different host

  JsonDocument request;
  request["email"] = DEVICE_EMAIL;
  request["password"] = DEVICE_PASSWORD;
  request["returnSecureToken"] = true;
  String body;
  serializeJson(request, body);

  String url = "https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key=";
  url += FIREBASE_API_KEY;
  if (!http.begin(tlsClient, url)) return false;
  http.addHeader("Content-Type", "application/json");
  unsigned long started = millis();
  int code = http.POST(body);
  unsigned long took = millis() - started;
  String response = code == 200 ? http.getString() : String();
  char tlsError[80] = "";
  if (code < 0) tlsClient.lastError(tlsError, sizeof(tlsError));
  http.end();
  tlsClient.stop();
  if (code != 200) {
    Serial.printf("\r\n[cloud] sign-in failed, HTTP %d %s after %lu ms (free memory %u)\r\n", code, tlsError, took,
                  (unsigned)ESP.getFreeHeap());
    return false;
  }

  JsonDocument filter;  // the reply also holds a long refresh token; keep only the ID token
  filter["idToken"] = true;
  JsonDocument doc;
  if (deserializeJson(doc, response, DeserializationOption::Filter(filter))) return false;
  idToken = doc["idToken"].as<String>();
  tokenAt = millis();
  return idToken.length() > 0;
}

// Sends one request to <db>/<path>.json. Returns the HTTP status code
// (negative on connection errors) and fills `response` if given.
int firebaseRequest(const char *method, const char *path, const String &body,
                    String *response = nullptr) {
  String url = String(FIREBASE_DB_URL) + path + ".json";
  if (idToken.length() > 0) url += "?auth=" + idToken;
  if (!http.begin(tlsClient, url)) return -1;
  http.addHeader("Content-Type", "application/json");
  int code = http.sendRequest(method, body);
  if (response && code == 200) *response = http.getString();
  http.end();
  if (code == 401) idToken = "";  // token rejected: sign in again on the next cycle
  static int lastReported = 200;
  if (code != 200 && code != lastReported) {  // report each kind of failure once
    Serial.printf("\r\n[cloud] %s %s failed, HTTP %d\r\n", method, path, code);
  }
  lastReported = code;
  return code;
}

bool putLive(const Readings &r, const DeviceStates &d, const DeviceModes &m,
             const DeviceReasons &why, bool simulated, const char *simClock) {
  JsonDocument doc;
  doc["simulated"] = simulated;
  if (simulated) doc["simClock"] = simClock;
  if (r.dhtOk) {
    doc["temp"] = serialized(String(r.temperature, 1));
    doc["humid"] = serialized(String(r.humidity, 0));
  }
  doc["soil"] = r.soilPct;
  doc["lux"] = serialized(String(r.lux, 0));
  doc["dhtOk"] = r.dhtOk;
  doc["fan"] = d.fan;
  doc["pump"] = d.pump;
  doc["growLight"] = d.growLight;
  doc["fanMode"] = modeName(m.fan);
  doc["pumpMode"] = modeName(m.pump);
  doc["growLightMode"] = modeName(m.growLight);
  doc["fanForHeat"] = why.fanForHeat;
  doc["fanForHumidity"] = why.fanForHumidity;
  if (why.pumpManualLeftS >= 0) doc["pumpManualLeftS"] = why.pumpManualLeftS;
  doc["updatedAt"][".sv"] = "timestamp";

  String body;
  serializeJson(doc, body);
  return firebaseRequest("PUT", "/greenhouse/live", body) == 200;
}

bool postHistory(const Readings &r, bool simulated) {
  JsonDocument doc;
  if (simulated) doc["sim"] = true;  // lets charts and the report tell model data apart
  if (r.dhtOk) {
    doc["temp"] = serialized(String(r.temperature, 1));
    doc["humid"] = serialized(String(r.humidity, 0));
  }
  doc["soil"] = r.soilPct;
  doc["lux"] = serialized(String(r.lux, 0));
  doc["ts"][".sv"] = "timestamp";

  String body;
  serializeJson(doc, body);
  return firebaseRequest("POST", "/greenhouse/history", body) == 200;
}

String settingsJson(const Settings &s) {
  JsonDocument doc;
  doc["fanOnTemp"] = s.fanOnTemp;
  doc["fanOffTemp"] = s.fanOffTemp;
  doc["fanOnHumid"] = s.fanOnHumid;
  doc["fanOffHumid"] = s.fanOffHumid;
  doc["pumpOnSoil"] = s.pumpOnSoil;
  doc["pumpOffSoil"] = s.pumpOffSoil;
  doc["lightOnLux"] = s.lightOnLux;
  doc["lightOffLux"] = s.lightOffLux;
  String body;
  serializeJson(doc, body);
  return body;
}

// Reads thresholds. If the database has none yet, publishes the current ones.
// Invalid values from the database are ignored and the last good ones kept.
bool syncSettings() {
  String response;
  int code = firebaseRequest("GET", "/greenhouse/settings", "", &response);
  if (code != 200) return false;

  Settings current;
  xSemaphoreTake(sharedMutex, portMAX_DELAY);
  current = shared.settings;
  xSemaphoreGive(sharedMutex);

  if (response == "null") {
    return firebaseRequest("PUT", "/greenhouse/settings", settingsJson(current)) == 200;
  }

  JsonDocument doc;
  if (deserializeJson(doc, response)) return true;  // malformed: keep current

  Settings incoming = {
    doc["fanOnTemp"] | current.fanOnTemp,
    doc["fanOffTemp"] | current.fanOffTemp,
    doc["fanOnHumid"] | current.fanOnHumid,
    doc["fanOffHumid"] | current.fanOffHumid,
    doc["pumpOnSoil"] | current.pumpOnSoil,
    doc["pumpOffSoil"] | current.pumpOffSoil,
    doc["lightOnLux"] | current.lightOnLux,
    doc["lightOffLux"] | current.lightOffLux,
  };
  if (!validSettings(incoming) || sameSettings(incoming, current)) return true;

  xSemaphoreTake(sharedMutex, portMAX_DELAY);
  shared.settings = incoming;
  xSemaphoreGive(sharedMutex);
  saveSettingsToFlash(incoming);
  return true;
}

// Reads Auto/On/Off modes. If the database has none yet, publishes all Auto.
bool syncControl() {
  String response;
  int code = firebaseRequest("GET", "/greenhouse/control", "", &response);
  if (code != 200) return false;

  if (response == "null") {
    return firebaseRequest("PUT", "/greenhouse/control",
                           "{\"fan\":\"auto\",\"pump\":\"auto\",\"growLight\":\"auto\"}") == 200;
  }

  JsonDocument doc;
  if (deserializeJson(doc, response)) return true;  // malformed: keep current

  xSemaphoreTake(sharedMutex, portMAX_DELAY);
  shared.modes.fan = parseMode(doc["fan"]);
  shared.modes.growLight = parseMode(doc["growLight"]);
  // While a pump timeout is waiting to be written back, the database still
  // says "on"; ignore it so the pump is not switched straight back on.
  if (!shared.pumpTimeoutPending) shared.modes.pump = parseMode(doc["pump"]);
  xSemaphoreGive(sharedMutex);
  return true;
}

bool writePumpTimeoutIfPending() {
  xSemaphoreTake(sharedMutex, portMAX_DELAY);
  bool pending = shared.pumpTimeoutPending;
  xSemaphoreGive(sharedMutex);
  if (!pending) return true;

  if (firebaseRequest("PATCH", "/greenhouse/control", "{\"pump\":\"auto\"}") != 200) return false;

  xSemaphoreTake(sharedMutex, portMAX_DELAY);
  shared.pumpTimeoutPending = false;
  xSemaphoreGive(sharedMutex);
  return true;
}

void setCloudStatus(CloudStatus status) {
  xSemaphoreTake(sharedMutex, portMAX_DELAY);
  shared.cloudStatus = status;
  if (status == CloudStatus::Ok) shared.lastSyncMs = millis();
  xSemaphoreGive(sharedMutex);
}

void cloudTask(void *) {
  // An encrypted connection is set up with long calculations that do not
  // pause. In the simulator they can take more than the watchdog's default
  // 5 s, which restarted the ESP32, so the watchdog is given a full minute.
  esp_task_wdt_config_t watchdog = {};
  watchdog.timeout_ms = 60000;
  watchdog.idle_core_mask = 1 << 0;
  watchdog.trigger_panic = true;
  esp_task_wdt_reconfigure(&watchdog);

  WiFi.mode(WIFI_STA);
  WiFi.setAutoReconnect(true);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD, WIFI_CHANNEL);

  tlsClient.setInsecure();
  tlsClient.setHandshakeTimeout(40);  // seconds; the simulator is slow at encryption
  http.setConnectTimeout(40000);
  http.setReuse(true);  // keep the TLS connection open between requests
  http.setTimeout(HTTP_TIMEOUT_MS);

  unsigned long lastHistory = 0;
  bool historySent = false;
  unsigned cycle = 0;

  for (;;) {
    unsigned long cycleStart = millis();

    if (WiFi.status() != WL_CONNECTED) {
      setCloudStatus(CloudStatus::ConnectingWifi);
      vTaskDelay(pdMS_TO_TICKS(500));
      continue;
    }

    // In the Wokwi simulator the sign-in connection is too slow and gets cut
    // off, so there the database secret is sent in place of an ID token.
    bool useSecret = strlen(FIREBASE_DB_SECRET) > 0;
    if (useSecret) idToken = FIREBASE_DB_SECRET;
    bool tokenOld = idToken.length() == 0 || millis() - tokenAt > TOKEN_LIFETIME_MS;
    if (!useSecret && deviceAccountConfigured() && tokenOld && !signIn()) {
      setCloudStatus(CloudStatus::Error);
      vTaskDelay(pdMS_TO_TICKS(5000));
      continue;
    }

    xSemaphoreTake(sharedMutex, portMAX_DELAY);
    bool hasReadings = shared.hasReadings;
    Readings readings = shared.readings;
    DeviceStates devices = shared.devices;
    DeviceModes modes = shared.modes;
    DeviceReasons reasons = shared.reasons;
    bool simulated = shared.simulated;
    char simClock[sizeof(shared.simClock)];
    memcpy(simClock, shared.simClock, sizeof(simClock));
    xSemaphoreGive(sharedMutex);

    bool ok = true;
    if (hasReadings) ok = putLive(readings, devices, modes, reasons, simulated, simClock) && ok;
    ok = writePumpTimeoutIfPending() && ok;
    ok = syncControl() && ok;
    if (cycle++ % SETTINGS_EVERY_N_CYCLES == 0) ok = syncSettings() && ok;

    if (hasReadings && (!historySent || millis() - lastHistory >= HISTORY_INTERVAL_MS)) {
      if (postHistory(readings, simulated)) {
        lastHistory = millis();
        historySent = true;
      } else {
        ok = false;
      }
    }

    setCloudStatus(ok ? CloudStatus::Ok : CloudStatus::Error);

    unsigned long elapsed = millis() - cycleStart;
    if (elapsed < SYNC_INTERVAL_MS) vTaskDelay(pdMS_TO_TICKS(SYNC_INTERVAL_MS - elapsed));
  }
}

}  // namespace

bool cloudConfigured() {
  String url = FIREBASE_DB_URL;
  return url.length() > 0 && url.indexOf("YOUR-PROJECT") < 0;
}

void startCloudTask() {
  if (!cloudConfigured()) return;
  // TLS needs a larger stack than the default.
  xTaskCreatePinnedToCore(cloudTask, "cloud", 12288, nullptr, 1, nullptr, 0);
}
