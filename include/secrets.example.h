// Template for secrets.h. Copy this file to secrets.h and fill in your values.
// secrets.h is ignored by Git so private values never get committed.
#pragma once

#define WIFI_SSID "Wokwi-GUEST"
#define WIFI_PASSWORD ""
// Wokwi-GUEST is on channel 6; giving the channel skips the scan and connects faster.
// Use 0 on real hardware to scan all channels.
#define WIFI_CHANNEL 6

// Realtime Database URL from the Firebase console (no trailing slash).
#define FIREBASE_DB_URL "https://YOUR-PROJECT-default-rtdb.asia-southeast1.firebasedatabase.app"

// Web API key of the Firebase project (Project settings > General). It identifies
// the project and is not secret; the dashboard uses the same key.
#define FIREBASE_API_KEY "YOUR-WEB-API-KEY"
// The ESP32's own Firebase account (Authentication > Users), with the role
// "device". Leave the email empty to send requests without signing in.
#define DEVICE_EMAIL ""
#define DEVICE_PASSWORD ""

// Database secret (Project settings > Service accounts > Database secrets).
// Used in the Wokwi simulator only, where signing in with the account above
// fails because the simulator is too slow. Leave empty on a real ESP32.
// Keep this value private: it gives full access to the database.
#define FIREBASE_DB_SECRET ""
