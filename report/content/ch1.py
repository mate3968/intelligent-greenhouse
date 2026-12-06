"""Chapter 1: Introduction."""

from pathlib import Path

TITLE = 'INTRODUCTION'
FIGURES = Path(__file__).resolve().parent.parent / 'figures'

GRAY = '808080'
MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
# Task and the months it covers, as in the approved proposal.
PLAN = [
    ('Proposal preparation and defense', ['Jan']),
    ('Literature review and requirement gathering', ['Jan', 'Feb']),
    ('System analysis', ['Feb', 'Mar']),
    ('System design', ['Mar', 'Apr']),
    ('Senior project 1 document preparation', ['Apr', 'May']),
    ('Senior project 1 exam', ['May']),
    ('System development', ['Aug', 'Sep', 'Oct']),
    ('System testing', ['Oct', 'Nov']),
    ('Senior project 2 document preparation', ['Nov', 'Dec']),
    ('Senior project 2 exam', ['Dec']),
]


def build(b):
    b.chapter_title(TITLE)

    b.h2('1.1', 'Background and Rationale')
    b.p('Agriculture plays an important role in food production and economic development. '
        'However, traditional plant cultivation still relies on manual monitoring and control of '
        'environmental conditions such as temperature, humidity, light and soil moisture. These '
        'manual methods are time-consuming and prone to human error, and they cannot respond '
        'quickly when conditions change, especially when continuous monitoring is required.')
    b.p('With the advancement of Internet of Things (IoT) technology, environmental data can be '
        'collected automatically by sensors, processed by a microcontroller and sent to a cloud '
        'platform for real-time monitoring and control. An IoT-based greenhouse lets the grower '
        'check the conditions remotely and lets the system operate devices such as fans, pumps '
        'and lights automatically, which improves efficiency and reduces labor.')
    b.p('This project develops an Intelligent Greenhouse Monitoring and Automation System that '
        'consists of an ESP32 microcontroller, a cloud database and a web dashboard. The system '
        'measures temperature, humidity, soil moisture and light intensity. It controls a '
        'ventilation fan, an irrigation pump and an LED grow light automatically according to '
        'threshold values, and it allows the user to monitor and control the greenhouse from a '
        'web browser.')
    b.p('The system was first planned as a physical prototype. However, the required hardware '
        'could not be obtained within the project period, so the ESP32 board, the sensors and the '
        'actuators are simulated with the Wokwi simulator, which runs the same compiled firmware '
        'as a real ESP32 board. The firmware, the cloud database and the web dashboard are real '
        'and communicate over the internet, so only the physical components are simulated. This '
        'approach made it possible to develop and test the complete system without hardware cost, '
        'and the same firmware can be loaded onto a real ESP32 board in the future.')

    b.h2('1.2', 'Objectives')
    for n, text in enumerate([
            'To design and develop an IoT-based greenhouse monitoring system using environmental '
            'sensors.',
            'To monitor temperature, humidity, light intensity and soil moisture in real time.',
            'To automatically control greenhouse devices, namely a ventilation fan, an irrigation '
            'pump and an LED grow light, based on predefined threshold values.',
            'To transmit sensor data to a cloud platform for remote monitoring.',
            'To display environmental data and system status on a web dashboard that can be '
            'opened on a computer or a mobile phone.'], 1):
        b.p(f'1.2.{n}  {text}')

    b.h2('1.3', 'Scope of Work')
    b.h3('1.3.1', 'System Purpose')
    b.p('The purpose of this project is to design and develop an Intelligent Greenhouse '
        'Monitoring and Automation System that monitors the environmental conditions of a '
        'greenhouse and automatically controls its devices: a ventilation fan, an irrigation pump '
        'and an LED grow light. The system helps the user keep suitable conditions for plant '
        'growth with little manual work.')

    b.h3('1.3.2', 'System Users')
    b.p('The system has two types of users, who sign in to the dashboard with their own '
        'accounts.')
    b.items(['General User'], marker='1)')
    b.items(['Monitor temperature, humidity, light intensity and soil moisture in real time',
             'View the system status and the data of the last 24 hours on the dashboard',
             'See alerts on the dashboard when a value is outside its safe range, a sensor fails '
             'or the system is offline',
             'Control the ventilation fan, the irrigation pump and the grow light manually when '
             'required'], level=2)
    b.items(['Administrator'], marker='2)')
    b.items(['Do everything that a General User can do',
             'Set the threshold values for temperature, humidity, soil moisture and light',
             'Create the accounts of General Users',
             'Maintain and update the system and the cloud platform'], level=2)

    b.h3('1.3.3', 'System Functions')
    b.p('The system includes the following functions.')
    b.items(['Measurement of temperature, humidity, soil moisture and light intensity every second',
             'Automatic control of the ventilation fan based on temperature and humidity thresholds',
             'Automatic control of the irrigation pump based on a soil moisture threshold',
             'Automatic control of the LED grow light based on a light threshold',
             'Display of the readings and the device status on an LCD',
             'Transmission of the readings to a cloud database every few seconds, and storage of '
             'one history point every minute',
             'Real-time display of the readings, the device status and 24-hour charts on a web '
             'dashboard',
             'Manual control of each device (Auto, On or Off) from the dashboard',
             'Adjustment of the threshold values from the dashboard',
             'Automatic control that continues when the internet connection is lost',
             'A simulated day-and-night environment for demonstrating a full day of automatic '
             'control in a short time'], marker='{n})')

    b.h3('1.3.4', 'Area of Work')
    b.items(['The ESP32 board, the sensors and the devices are simulated with the Wokwi simulator '
             'on a personal computer. No physical hardware is used.',
             'The cloud database and the web dashboard are real services and can be used from '
             'any device with an internet connection.',
             'The system is designed for one small greenhouse with one set of sensors and '
             'devices.'], marker='{n})')
    b.p('The architecture of the system is shown in Figure 1.1. The device layer is simulated, '
        'while the cloud layer and the application layer are real services.')
    b.figure(str(FIGURES / 'fig_1_1_architecture.png'), 'Architecture diagram')

    b.h2('1.4', 'Methodology')
    b.p('The project was carried out in two stages.')
    b.h3('1.4.1', 'Pre-Project (Senior Project 1)')
    b.items(['Proposal preparation', 'Literature review and requirement gathering',
             'System analysis', 'System design', 'Progress 1', 'Progress 2',
             'Final documentation evaluation', 'Final presentation evaluation'], marker='{n})')
    b.h3('1.4.2', 'Final Project (Senior Project 2)')
    b.items(['System development: the ESP32 firmware, the simulated circuit in Wokwi, the cloud '
             'database and the web dashboard',
             'System testing', 'Documentation', 'Project presentation'], marker='{n})')
    b.p('An AI coding assistant (Claude, developed by Anthropic) was used to support code '
        'development and documentation. The author made the design decisions and reviewed and '
        'tested the results.')

    b.h2('1.5', 'Plan')
    b.p('The working plan of the project is shown in Table 1.1.')
    rows = [['Plan/Month', 'Senior project 1', '', '', '', '', 'Senior project 2', '', '', '', ''],
            [''] + MONTHS]
    shade = {}
    for r, (task, months) in enumerate(PLAN, 2):
        rows.append([task] + [''] * len(MONTHS))
        for month in months:
            shade[(r, 1 + MONTHS.index(month))] = GRAY
    b.table('Working plan', rows, [115] + [30] * len(MONTHS), header_rows=2, padding=3,
            spans=[(0, 0, 1, 0), (0, 1, 0, 5), (0, 6, 0, 10)], shade=shade)

    b.h2('1.6', 'Expected Result')
    for n, text in enumerate([
            'A functional IoT-based greenhouse monitoring and automation prototype, with the '
            'hardware simulated and the cloud database and the dashboard running as real services.',
            'Real-time monitoring of environmental conditions through a web dashboard.',
            'Automatic control of the ventilation fan, the irrigation pump and the grow light '
            'based on environmental data.',
            'Improved efficiency in greenhouse management with reduced manual effort.',
            'A system that can serve as a foundation for future smart agriculture development, '
            'including installation on real hardware.'], 1):
        b.p(f'1.6.{n}  {text}')

    b.h2('1.7', 'Place and Equipment')
    b.h3('1.7.1', 'Place')
    b.items(['Student residence, for development and testing',
             'Mae Fah Luang University, for progress reports and presentations'], marker='{n})')
    b.h3('1.7.2', 'Hardware')
    b.items(['A personal computer, for development and for running the simulator'], marker='1)')
    b.items(['Components simulated in Wokwi:'], marker='2)')
    b.items(['ESP32 DevKitC V4 development board',
             'DHT22 temperature and humidity sensor',
             'Photoresistor (LDR) light sensor module',
             'Soil moisture sensor, represented by a slide potentiometer',
             'Servo motor, representing the ventilation fan',
             'Stepper motor with an A4988 driver, representing the irrigation pump',
             '16-LED NeoPixel ring, representing the LED grow light',
             '16x2 LCD with an I2C interface',
             'Slide switch, for choosing between the sensors and the simulated environment'],
            level=2)
    b.h3('1.7.3', 'Software')
    b.items(['Visual Studio Code with PlatformIO, for writing and building the ESP32 firmware in '
             'C++ (Arduino framework)',
             'Wokwi simulator, used as an extension of Visual Studio Code',
             'Firebase Realtime Database and Firebase Hosting',
             'HTML, CSS and JavaScript with the Firebase JavaScript SDK and Chart.js, for the web '
             'dashboard',
             'Git, for version control'], marker='{n})')
    b.h3('1.7.4', 'Budget')
    b.p('No equipment was purchased. All software tools and cloud services were used on their '
        'free plans, so the project had no equipment cost.')
