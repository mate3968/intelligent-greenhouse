"""Chapter 5: Conclusion and Discussion."""

TITLE = 'CONCLUSION AND DISCUSSION'


def build(b):
    b.chapter_title(TITLE)

    # ------------------------------------------------------------ 5.1
    b.h2('5.1', 'Conclusion')
    b.p('This project developed an Intelligent Greenhouse Monitoring and Automation System based '
        'on the Internet of Things. An ESP32 microcontroller measures temperature, humidity, soil '
        'moisture and light intensity, and controls a ventilation fan, an irrigation pump and an '
        'LED grow light with on-off control and hysteresis. It exchanges data with a Firebase '
        'Realtime Database, and a web dashboard on Firebase Hosting shows the live readings and '
        '24-hour charts and lets users control the devices and change the thresholds. Because '
        'the hardware could not be obtained in time, the ESP32 and its components were '
        'simulated in Wokwi, while the firmware, the cloud database and the dashboard are real '
        'and work over the internet.')
    b.p('The objectives in Section 1.2 were achieved as follows.')
    b.items(['An IoT-based monitoring system was designed and developed with four environmental '
             'sensors (Objective 1.2.1).',
             'Temperature, humidity, light intensity and soil moisture are measured every second '
             'and shown on the LCD and the dashboard in real time (Objective 1.2.2).',
             'The fan, the pump and the grow light are controlled automatically with threshold '
             'values that the Administrator can change; all automatic control tests passed '
             '(Objective 1.2.3).',
             'The readings are sent to the cloud every few seconds, and one history point is '
             'stored every minute of simulated time (Objective 1.2.4).',
             'A web dashboard that works on a computer and a mobile phone shows the data, the '
             'device states and alerts, with sign-in and two user roles (Objective 1.2.5).'],
            marker='{n})')
    b.p('Beyond the plan in the proposal, the fan is also controlled by humidity, the system '
        'keeps controlling the greenhouse when the internet connection is lost, a manual On of '
        'the pump ends by itself after 5 minutes, and a simulated day-and-night environment makes '
        'it possible to demonstrate a full day of automatic control in a short time.')

    # ------------------------------------------------------------ 5.2
    b.h2('5.2', 'Discussion')
    b.p('Simulating the hardware made it possible to develop and test the complete system without '
        'equipment cost and before any hardware was available. Every test could be repeated with '
        'exactly the same values, and the simulated environment showed how the control rules '
        'behave over whole days, which would take days to observe in a real greenhouse.')
    b.p('Simulation also has limits. The behavior of real components, such as sensor noise, '
        'loose wiring, power supply limits and the reaction of real plants, is not reproduced. '
        'The simulated environment is a simplified model, not a measured greenhouse, so its '
        'readings show how the control behaves rather than how a particular greenhouse would '
        'behave. The response times in Table 4.3 are longer than on a real ESP32, because every '
        'request passes through the network gateway of the simulator, and the simulation ran at '
        'about half of real-time speed.')
    b.p('Firebase suited the project well. The Realtime Database delivers every change to the '
        'dashboard at once, the free plan covers the needs of the project, and the security '
        'rules allowed user roles to be enforced on the server without writing a separate '
        'backend. Using the REST API on the ESP32 kept the firmware short, at the cost of polling '
        'for commands instead of receiving them immediately.')

    # ------------------------------------------------------------ 5.3
    b.h2('5.3', 'Problems and Solutions')
    b.table('Problems and solutions', [
        ['Problem', 'Solution'],
        ['The required hardware could not be obtained in time.',
         'The ESP32, sensors and devices were simulated in Wokwi with the same firmware.'],
        ['The DHT22 library first used did not work with the newer ESP32 software.',
         'Another DHT22 library was used.'],
        ['Changing the sensor values by hand could not show a whole day.',
         'A simulated day-and-night environment was added.'],
        ['Requests through the simulator took 1 to 2 s, so manual commands were slow.',
         'Thresholds are read only every third cycle, keeping the cycle short.'],
        ['The simulated ESP32 could not sign in to Firebase because encryption was too slow.',
         'The simulated ESP32 uses the database secret; real hardware can use its account.'],
        ['Slow encryption caused watchdog restarts of the ESP32.',
         'The watchdog timeout was increased to 60 s.'],
        ['The database was open to anyone in test mode, which would expire.',
         'Sign-in, user roles and security rules were added.'],
    ], [210, 205])

    # ------------------------------------------------------------ 5.4
    b.h2('5.4', 'Future Work')
    b.items(['Build the system on real hardware with the same firmware and compare the results '
             'with the simulation.',
             'Send alerts to a mobile phone, for example with Telegram, when a value is outside '
             'its safe range or a sensor fails.',
             'Verify the certificate of the Firebase server on the ESP32 to protect against '
             'impersonation, and use the device account instead of the database secret on real '
             'hardware.',
             'Use a memory layout with a larger program area, so that further features fit in '
             'the firmware.',
             'Support more than one greenhouse, with a set of sensors and devices for each.',
             'Use the stored history to predict the conditions and adjust the control, for '
             'example watering before a hot afternoon.'], marker='{n})')
