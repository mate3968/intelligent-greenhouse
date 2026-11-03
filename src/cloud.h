// Firebase Realtime Database sync over plain HTTPS (REST API).
#pragma once

// True when secrets.h has a real database URL (not the template placeholder).
bool cloudConfigured();

// Starts the cloud task on core 0. Does nothing if not configured.
void startCloudTask();
