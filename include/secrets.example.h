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
