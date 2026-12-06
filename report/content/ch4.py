"""Chapter 4: Experiment and Results."""

from pathlib import Path

TITLE = 'EXPERIMENT AND RESULTS'
ROOT = Path(__file__).resolve().parent.parent
FIGURES, SHOTS = ROOT / 'figures', ROOT / 'screenshots'

TESTS = [
    ('Sensor reading', 'Set the DHT22 to 32 °C in Wokwi',
     'LCD and dashboard show 32 °C'),
    ('Fan, temperature', 'Temperature 31, then 29, then 27 °C',
     'Fan on at 31, stays on at 29, off at 27'),
    ('Fan, humidity', 'Humidity 90 %, then 78 % (temperature 25 °C)',
     'Fan on at 90 %, off at 78 %'),
    ('Pump', 'Soil moisture about 20 %, then about 50 %', 'Pump on, then off'),
    ('Grow light', 'Light 20 lux, then 500 lux', 'Grow light on, then off'),
    ('Manual control', 'Press On for the fan on the dashboard while it is off',
     'Fan starts; dashboard shows Running'),
    ('Pump time limit', 'Press On for the pump and wait 5 minutes',
     'Countdown shown; pump returns to Auto'),
    ('Threshold change', 'As Administrator, set "fan on above" to 25 °C (temperature '
     '26 °C)', 'Fan turns on'),
    ('General User role', 'Sign in with the General User account',
     'Threshold form cannot be changed'),
    ('No sign-in', 'Read the database without signing in', 'Request refused'),
    ('Connection loss', 'Turn off the Wi-Fi of the computer for 30 s, then on again',
     'Offline mark within 10 s; Auto control continues; online again'),
    ('Simulated day', 'Select the simulated environment and let it run',
     'Day and night cycle; devices follow their rules'),
]


def build(b):
    b.chapter_title(TITLE)
    b.p('This chapter presents the system that was developed and the results of testing it. '
        'All tests were carried out with the Wokwi simulator in Visual Studio Code on a personal '
        'computer, connected to the real Firebase project over the internet.')

    # ------------------------------------------------------------ 4.1
    b.h2('4.1', 'Development Result')
    b.p('The parts of the system that were developed are listed in Table 4.1.')
    b.table('Parts of the developed system', [
        ['Part', 'Result'],
        ['ESP32 firmware', 'C++ program built with PlatformIO: sensor reading, automatic and '
                           'manual control, LCD, cloud synchronization, simulated environment'],
        ['Circuit', 'Wokwi diagram with the ESP32, three sensors, a mode switch, three devices '
                    'and an LCD (Figure 3.3)'],
        ['Cloud database', 'Firebase Realtime Database with role-based security rules'],
        ['Web dashboard', 'Sign-in page and dashboard on Firebase Hosting '
                          '(Figures 3.9 to 3.11)'],
        ['User accounts', 'One Administrator, one General User and one device account'],
    ], [110, 305])
    b.p('The dashboard is available at https://smart-greenhouse-8aaf8.web.app and works on a '
        'computer and on a mobile phone. Live data appears while the simulation is running on '
        'the development computer.')

    # ------------------------------------------------------------ 4.2
    b.h2('4.2', 'Functional Tests')
    b.p('Each function of the system was tested with the steps in Table 4.2. In tests 1 to 5 '
        'the values of the sensor parts were changed by hand in Wokwi, using the default '
        'thresholds of Table 3.3. All twelve tests passed.')
    rows = [['No.', 'Function', 'Test', 'Expected result', 'Result']]
    for n, (name, step, expected) in enumerate(TESTS, 1):
        rows.append([str(n), name, step, expected, 'Pass'])
    b.table('Functional test results', rows, [30, 72, 132, 141, 40], size=10.5,
            align=['center', 'left', 'left', 'left', 'center'], keep_together=False)
    b.p('Test 2 confirms the hysteresis: at 29 °C the fan stayed on, because it turns off '
        'only below 28 °C. Test 9 is shown in Figure 4.1: for the General User the '
        'threshold form cannot be changed and the dashboard explains why. In test 10, the LCD '
        'showed the offline mark, the devices kept following their rules with the last '
        'thresholds, and the system returned online by itself when the Wi-Fi came back.')
    b.figure(str(SHOTS / 'thresholds_general_user.png'),
             'Threshold settings seen by the General User')

    # ------------------------------------------------------------ 4.3
    b.h2('4.3', 'Response Time')
    b.p('The time between an action and its effect was measured in the simulator. The results '
        'are given in Table 4.3.')
    b.table('Measured response times in the simulator', [
        ['Action', 'Time'],
        ['One HTTPS request from the ESP32 to Firebase', '1 to 2 s'],
        ['One cloud cycle of the ESP32 (upload and read)', '4 to 6 s'],
        ['New reading from the ESP32 shown on the dashboard', 'Under 1 s after the upload'],
        ['Manual On from the dashboard until the device starts', 'About 7 s'],
        ['New thresholds from the dashboard until they apply', 'Up to about 15 s'],
        ['Loss of connection until the offline state', '10 s'],
    ], [305, 110], align=['left', 'center'])
    b.p('Most of the delay comes from the network gateway of Wokwi, through which every request '
        'of the simulated ESP32 passes. The design target was a cycle of 2 seconds; a real ESP32 '
        'on a local Wi-Fi network is expected to be faster. Because thresholds change rarely, '
        'they are read only every third cycle, which keeps the response to the Auto, On and Off '
        'buttons short.')

    # ------------------------------------------------------------ 4.4
    b.h2('4.4', 'Simulated Day')
    b.p('Figure 4.2 shows the readings of the simulated environment recorded in the database on '
        '8 November 2026, with the default thresholds. The recording covers almost two simulated '
        'days. The light level follows the virtual sun, up to about 30,000 lux at noon and '
        'nearly 0 lux at night, when the grow light turned on. The temperature rose from '
        '17 °C before sunrise to 32 °C in the afternoon, and the humidity moved in '
        'the opposite direction, between 60 and 84 %. The fan ran in the afternoon when the '
        'temperature was above 30 °C. After the first hour the soil moisture stayed '
        'between 35 and 46 %, which shows the pump keeping it near its two thresholds of 35 and '
        '45 %.')
    b.figure(str(FIGURES / 'fig_4_2_simulated_day.png'),
             'Readings of the simulated environment on 8 November 2026')
    b.p('One simulated day was designed to last 12 minutes, but in Figure 4.2 one day, from '
        'sunrise to the next sunrise, took about 25 real minutes, and the history points are '
        'about 2 minutes apart instead of 1 minute. The reason is that Wokwi ran the simulation '
        'at about half of real-time speed on the development computer, and the firmware measures '
        'time with the simulated clock of the ESP32. On a real ESP32 the timing would match the '
        'design.')

    # ------------------------------------------------------------ 4.5
    b.h2('4.5', 'Problems Found During Testing')
    b.items(['**Sign-in of the simulated ESP32.** The encrypted connection to the Firebase '
             'sign-in service was closed after about 5 seconds, because the simulator sets up '
             'encryption slowly. The simulated ESP32 therefore uses the database secret, as '
             'described in Section 3.8.',
             '**Watchdog restarts.** The same slow encryption made the watchdog timer of the ESP32 '
             'restart the board. The timeout of the watchdog was increased to 60 seconds.',
             '**Occasional failed requests.** Single requests sometimes failed with a timeout. '
             'The next cycle succeeded, and because the offline state starts only after 10 '
             'seconds without success, these failures did not affect the control of the '
             'devices.',
             '**Program memory.** The firmware uses about 97 % of the program memory of the '
             'default ESP32 memory layout, mostly for Wi-Fi and encryption. Further features '
             'would need a layout with a larger program area.'], marker='{n})')
