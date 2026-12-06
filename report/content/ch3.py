"""Chapter 3: Analysis and Design."""

from pathlib import Path

TITLE = 'ANALYSIS AND DESIGN'
FIGURES = Path(__file__).resolve().parent.parent / 'figures'
SHOTS = Path(__file__).resolve().parent.parent / 'screenshots'


def fig(name):
    return str(FIGURES / name)


def build(b):
    b.chapter_title(TITLE)

    # ------------------------------------------------------------ 3.1
    b.h2('3.1', 'Existing System')
    b.p('In a traditional small greenhouse, the farmer checks the conditions and operates the '
        'devices by hand. The farmer measures or estimates the temperature, the humidity and the '
        'soil moisture, then waters the plants, opens or closes the ventilation and turns the '
        'lights on or off. Some greenhouses use simple timers for watering, which run at fixed '
        'times whether the soil is dry or not.')
    b.p('This manual method needs the farmer to be present, reacts late when the conditions '
        'change, and keeps no record of the conditions over time. The use case diagram of the '
        'existing system is shown in Figure 3.1.')
    b.figure(fig('fig_3_1_usecase_existing.png'), 'Use case diagram of the existing system')

    # ------------------------------------------------------------ 3.2
    b.h2('3.2', 'New System')
    b.p('The new system measures the conditions of the greenhouse automatically and controls the '
        'devices according to threshold values, while the user monitors and controls it from a '
        'web dashboard. It has three layers, as shown in Figure 1.1: the device layer (the ESP32 '
        'with its sensors and devices, simulated in Wokwi), the cloud layer (Firebase Realtime '
        'Database) and the application layer (the web dashboard on Firebase Hosting).')

    b.h3('3.2.1', 'Block Diagram')
    b.p('Figure 3.2 shows the hardware of the device layer and the pin of the ESP32 that each '
        'part is connected to. The analog sensors use GPIO 34 and GPIO 35 because these pins '
        'belong to the first analog-to-digital converter of the ESP32. The second converter '
        'cannot be used while Wi-Fi is on. The pin assignment is listed in Table 3.1.')
    b.figure(fig('fig_3_2_block_diagram.png'), 'Block diagram of the device layer')
    b.table('Pin assignment of the ESP32', [
        ['Part', 'ESP32 pin', 'Signal', 'Purpose'],
        ['DHT22', 'GPIO 32', 'Digital (one wire)', 'Temperature and humidity'],
        ['LDR module', 'GPIO 34', 'Analog input', 'Light level'],
        ['Slide potentiometer', 'GPIO 35', 'Analog input', 'Soil moisture'],
        ['Slide switch', 'GPIO 13', 'Digital input', 'Sensors or simulated environment'],
        ['Servo motor', 'GPIO 18', 'PWM output', 'Ventilation fan'],
        ['A4988 and stepper', 'GPIO 2', 'Step pulses', 'Irrigation pump'],
        ['NeoPixel ring', 'GPIO 15', 'Serial data', 'LED grow light'],
        ['LCD 16x2', 'GPIO 21, 22', 'I2C (SDA, SCL)', 'Display'],
    ], [110, 70, 95, 140])

    b.h3('3.2.2', 'Circuit in the Wokwi Simulator')
    b.p('The circuit is built in the Wokwi simulator and saved in the file diagram.json of the '
        'project. Wokwi runs the same firmware file that would be uploaded to a real ESP32. The '
        'slide switch chooses the source of the readings: on the left, the firmware reads the '
        'sensor parts, whose values can be changed by hand in the simulator; on the right, it '
        'uses the simulated day-and-night environment described in Section 3.5.4. A missing or '
        'disconnected switch reads as the left position, so the system falls back to the real '
        'sensors.')
    b.p('Figure 3.3 shows the circuit running in Wokwi with the simulated environment selected: '
        'the LCD shows SIM, the simulated time 09:12 and the readings, and the mark at the end '
        'of the first line shows that the system is online.')
    b.figure(str(SHOTS / 'wokwi_circuit.png'), 'The circuit running in the Wokwi simulator')

    # ------------------------------------------------------------ 3.3
    b.h2('3.3', 'Use Case Diagram')
    b.p('Figure 3.4 shows the use case diagram of the new system. A General User can sign in, '
        'view the live readings, the 24-hour charts and the alerts, and control the devices. The '
        'Administrator can do everything a General User can do, and can also set the threshold '
        'values and manage the user accounts. The ESP32 takes part as a device account: it sends '
        'the readings and controls the devices automatically.')
    b.figure(fig('fig_3_3_usecase_new.png'), 'Use case diagram of the new system')
    b.p('The permissions of each role are summarized in Table 3.2. They are enforced by the '
        'security rules of the database, not only by the dashboard, so they cannot be bypassed '
        'by changing the web page.')
    b.table('Permissions of each role', [
        ['Action', 'General User', 'Administrator', 'ESP32 (device)'],
        ['Read readings, history, settings', 'Yes', 'Yes', 'Yes'],
        ['Change Auto / On / Off modes', 'Yes', 'Yes', 'Yes'],
        ['Change threshold values', 'No', 'Yes', 'First time only'],
        ['Write readings and history', 'No', 'No', 'Yes'],
        ['Create accounts, assign roles', 'No', 'In the Firebase console', 'No'],
    ], [155, 75, 105, 80], align=['left', 'center', 'center', 'center'])

    # ------------------------------------------------------------ 3.4
    b.h2('3.4', 'Database Design')
    b.p('The Firebase Realtime Database stores all data as one JSON tree, shown in Figure 3.5. '
        'The node roles holds the role of each account. The node greenhouse holds four parts: '
        'live (the latest readings and device states, replaced every cycle), history (one point '
        'per minute), settings (the threshold values) and control (the Auto, On or Off mode of '
        'each device). Times are written with the server time of Firebase, because the ESP32 has '
        'no real-time clock.')
    b.figure(fig('fig_3_4_database.png'), 'Structure of the Realtime Database')
    b.p('The fields of the settings node and their default values are listed in Table 3.3. The '
        'ESP32 writes these defaults when the node does not exist yet. Settings are checked on '
        'the dashboard and again on the ESP32: each OFF value must be on the correct side of its '
        'ON value and within the range of the sensor. Invalid settings are rejected and the last '
        'valid ones are kept. The ESP32 also saves the settings in its flash memory, so a restart '
        'without internet keeps the thresholds set on the dashboard.')
    b.table('Threshold settings and their default values', [
        ['Field', 'Meaning', 'Default'],
        ['fanOnTemp / fanOffTemp', 'Fan on above / off below this temperature', '30 / 28 °C'],
        ['fanOnHumid / fanOffHumid', 'Fan on above / off below this humidity', '85 / 80 %'],
        ['pumpOnSoil / pumpOffSoil', 'Pump on below / off above this soil moisture', '35 / 45 %'],
        ['lightOnLux / lightOffLux', 'Light on below / off above this light level', '50 / 100 lux'],
    ], [130, 205, 80], align=['left', 'left', 'center'])
    b.p('A history point is about 100 bytes, so one day of history is about 150 kB. The free plan '
        'of Firebase allows 1 GB of storage, which is enough for several years of history.')

    # ------------------------------------------------------------ 3.5
    b.h2('3.5', 'Control Design')
    b.h3('3.5.1', 'Automatic Control')
    b.p('Each device is controlled by on-off control with hysteresis (Section 2.1.3) using the '
        'two thresholds in Table 3.3. The fan has two separate reasons to run, heat and high '
        'humidity, each with its own pair of thresholds, and it runs while either reason '
        'applies. Ventilating humid air helps to prevent fungal disease. The pump runs while the '
        'soil is dry, and the grow light runs while the light level is low.')
    b.p('The control loop runs on core 1 of the ESP32 once every second, as shown in Figure 3.6. '
        'It reads the sensors, or calculates the readings when the simulated environment is '
        'selected, applies the rules, chooses the mode of each device and then drives the '
        'devices and the display.')
    b.figure(fig('fig_3_5_control_flowchart.png'), 'Flowchart of the control loop', width=360)

    b.h3('3.5.2', 'Manual Control and Safety')
    b.p('From the dashboard, each device can be set to Auto, On or Off. In Auto mode the device '
        'follows its rule; On and Off override the rule. Two safety rules limit the manual '
        'modes.')
    b.items(['A manual On for the pump returns to Auto after 5 minutes, so a forgotten override '
             'cannot flood the greenhouse. The dashboard shows the time remaining.',
             'When the ESP32 has not synchronized with the cloud for 10 seconds, it counts as '
             'offline. Manual modes are then dropped and every device returns to Auto, so the '
             'greenhouse keeps being controlled with the last thresholds until the connection '
             'returns. The LCD shows the offline state.'], marker='{n})')

    b.h3('3.5.3', 'Display at the Greenhouse')
    b.p('The LCD shows the temperature, humidity, soil moisture and light level, with a mark '
        'that shows whether the system is online. When the simulated environment is selected, '
        'it shows SIM and the simulated time instead. The same values are printed on the serial '
        'terminal, on one line that is updated every second.')

    b.h3('3.5.4', 'Simulated Environment')
    b.p('With physical sensors, the readings change only when the slider of each part is moved '
        'by hand in the simulator, which cannot show how the system behaves over a whole day. A '
        'simulated environment, also called a digital twin, was therefore added to the firmware. '
        'One simulated day lasts 12 real minutes and starts at 06:00. A virtual sun rises at '
        '06:00 and sets at 18:00 and produces the light level, up to 30,000 lux at noon, with '
        'random clouds. The outside temperature follows a daily curve between 17 and 31 °C, '
        'and sunlight heats the greenhouse further.')
    b.p('The devices act on the simulated environment. The fan removes heat and brings in drier '
        'air; the pump wets the soil and raises the humidity. The soil dries according to the '
        'vapor pressure deficit (Equations 1 and 2) and the sunlight, so it dries several times '
        'faster on a hot and dry afternoon than on a cool and humid night. The grow light is not '
        'seen by the simulated light sensor; otherwise it would switch itself off as soon as it '
        'turned on. Readings from the simulated environment are marked as simulated in the '
        'database, on the LCD and on the dashboard, so they cannot be mistaken for sensor '
        'readings.')

    # ------------------------------------------------------------ 3.6
    b.h2('3.6', 'Cloud Communication')
    b.p('The communication with Firebase runs as a separate task on core 0 of the ESP32, so a '
        'slow network cannot delay the control loop on core 1. The two tasks exchange data '
        'through a shared memory area protected by a mutex. The cloud task uses the REST API of '
        'the Realtime Database over HTTPS and repeats the steps in Figure 3.7 every 2 seconds, '
        'or as fast as the network allows.')
    b.figure(fig('fig_3_6_cloud_flowchart.png'), 'Flowchart of the cloud task', width=360)
    b.p('The dashboard does not ask the database for new values. It keeps a connection open with '
        'the Firebase JavaScript SDK and receives every change immediately. Figure 3.8 shows what '
        'happens when a user switches the pump on from the dashboard. The delay until the pump '
        'starts depends mainly on the next cycle of the ESP32.')
    b.figure(fig('fig_3_7_manual_sequence.png'), 'Sequence diagram of manual control')

    # ------------------------------------------------------------ 3.7
    b.h2('3.7', 'Web Dashboard Design')
    b.p('The dashboard is a single web page that works on a computer and on a mobile phone. It '
        'opens with a sign-in form. After signing in, the user sees the following parts.')
    b.items(['A status bar with the online or offline state, the time of the last update, a '
             'badge when the simulated environment is running, and the signed-in user and role',
             'Alerts when the temperature is above 35 °C or below 10 °C, the soil '
             'moisture is below 20 %, the DHT22 has failed or the system is offline',
             'Cards with the live temperature, humidity, soil moisture and light level',
             'A card for each device with its state, the reason for it in plain words (for '
             'example "Auto · too humid (87 %), runs until below 80 %") and the Auto, On '
             'and Off buttons',
             'Charts of the last 24 hours',
             'The threshold form, which only the Administrator can change'], marker='{n})')
    b.p('The sign-in page is shown in Figure 3.9, and the dashboard of the Administrator in '
        'Figures 3.10 and 3.11. At the moment of Figure 3.10 the simulated time is 09:58 and the '
        'temperature has reached 30.0 °C, so the fan runs in Auto mode because of the heat, '
        'and its card explains this in words.')
    b.figure(str(SHOTS / 'sign_in.png'), 'Sign-in page of the dashboard')
    b.figure(str(SHOTS / 'dashboard_top.png'), 'Dashboard: status, live readings and devices')
    b.figure(str(SHOTS / 'dashboard_bottom.png'), 'Dashboard: 24-hour charts and threshold settings')

    # ------------------------------------------------------------ 3.8
    b.h2('3.8', 'Security Design')
    b.p('Users sign in with an email address and a password through Firebase Authentication. '
        'There is no self sign-up: the Administrator creates each account in the Firebase '
        'console and gives it a role. The security rules of the database allow access only to '
        'accounts with a role, and allow each role only the actions in Table 3.2.')
    b.p('The ESP32 has its own account with the role device. On a real ESP32 it signs in with '
        'this account and sends the token it receives with each request. In the Wokwi simulator, '
        'however, the encrypted connection to the sign-in service is set up too slowly and the '
        'service closes it, so the simulated ESP32 uses the database secret of the project '
        'instead. The secret is kept in a configuration file that is not stored in the source '
        'code repository. All traffic is encrypted with HTTPS. The ESP32 does not yet check the '
        'certificate of the server, which is noted as a limitation.')
