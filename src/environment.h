// Simulated environment ("digital twin"): a day/night model that produces
// readings instead of the sensor parts. One simulated day lasts 12 minutes.
#pragma once

#include <stddef.h>

#include "shared.h"

// Advances the model to `nowMs` and returns its readings. The devices'
// current states feed back into it: the fan cools, the pump wets the soil.
// The first call starts the day at 06:00.
Readings envStep(const DeviceStates &devices, unsigned long nowMs);

// Simulated time of day as "HH:MM".
void envClock(char *buf, size_t size);
