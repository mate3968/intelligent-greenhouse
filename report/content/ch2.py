"""Chapter 2: Literature Review."""

from pathlib import Path

from refs import cite

TITLE = 'LITERATURE REVIEW'
PHOTOS = Path(__file__).resolve().parent.parent / 'figures' / 'proposal'


def build(b):
    b.chapter_title(TITLE)

    # ------------------------------------------------------------ 2.1
    b.h2('2.1', 'Related Theory')

    b.h3('2.1.1', 'Internet of Things (IoT)')
    b.p('The Internet of Things (IoT) refers to a network of physical devices such as sensors, '
        'actuators and microcontrollers that communicate through the internet. These devices '
        'collect, transmit and process data in real time. IoT technology is applied in many '
        'areas, including smart homes, healthcare, industrial automation and agriculture. In '
        f'greenhouses, IoT allows continuous monitoring of the environment and supports '
        f'automatic control, which improves efficiency and reduces human effort {cite("li2021")}.')

    b.h3('2.1.2', 'Greenhouse Environmental Control')
    b.p('A greenhouse is a controlled environment for growing plants. The main factors that '
        'affect plant growth are temperature, humidity, light intensity and soil moisture. '
        'Keeping these factors within suitable ranges improves the yield and quality of the '
        'crop. Modern greenhouses use sensors and automatic devices to manage irrigation, '
        'ventilation and lighting, which reduces the use of water and energy.')
    b.p('Temperature and humidity are closely related. Warm air can hold more water vapor than '
        'cool air, so the same amount of water vapor gives a lower relative humidity when the '
        'air is warmer. Very humid air encourages fungal diseases, and ventilation is the usual '
        'way to remove it. The drying power of the air is described by the vapor pressure '
        'deficit (VPD), which is the difference between the amount of water vapor the air can '
        'hold and the amount it holds now. The saturation vapor pressure at an air temperature '
        f'is given by Equation 1, and the vapor pressure deficit by Equation 2 {cite("fao56")}.')
    b.equation([('e', 'i'), ('s', 'sub'), (' = 0.6108 exp', 'n'), ('(', 'n'), ('17.27', 'n'),
                ('T', 'i'), (' / (', 'n'), ('T', 'i'), (' + 237.3))', 'n')], 1)
    b.equation([('VPD', 'i'), (' = ', 'n'), ('e', 'i'), ('s', 'sub'), (' (1 − ', 'n'),
                ('RH', 'i'), (' / 100)', 'n')], 2)
    b.p('Here the saturation vapor pressure is in kilopascals (kPa), *T* is the air '
        'temperature in degrees Celsius and *RH* is the relative humidity in percent. A high VPD '
        'means hot and dry air, in which soil and plants lose water quickly. This project uses '
        'the two equations in its simulated environment, so that the simulated soil dries faster '
        'on a hot and dry afternoon than on a cool and humid night.', indent=False)

    b.h3('2.1.3', 'On-Off Control with Hysteresis')
    b.p('On-off control is the simplest form of automatic control. The controller compares a '
        'measured value with a set point and switches a device fully on or fully off. With a '
        'single set point, the device can switch on and off rapidly when the measured value '
        'stays close to the set point. This problem is avoided by adding hysteresis, which uses '
        f'two threshold values instead of one {cite("astrom2008")}. The device turns on when the '
        'value passes the first threshold and turns off only when the value returns past the '
        'second threshold. For example, a fan that turns on above 30 °C and turns off below '
        '28 °C does not switch repeatedly when the temperature moves around 30 °C. '
        'This project uses on-off control with hysteresis for the ventilation fan, the '
        'irrigation pump and the grow light.')

    b.h3('2.1.4', 'Embedded Systems')
    b.p('An embedded system is a computer system that performs a dedicated function inside a '
        'larger system. Microcontrollers such as the ESP32 are widely used in embedded systems '
        'because they are small, use little power and can connect directly to sensors and '
        'actuators. In an IoT application, the embedded system reads the sensors, makes the '
        'control decisions and communicates with the cloud.')

    b.h3('2.1.5', 'Cloud Computing and Data Visualization')
    b.p('Cloud computing provides computing resources such as storage, processing and networking '
        'over the internet when they are needed. In IoT systems, a cloud platform stores the '
        'sensor data and makes remote monitoring possible. Data visualization tools such as '
        'dashboards present the data as numbers, charts and status indicators, which helps the '
        'user understand the situation and make decisions.')

    b.h3('2.1.6', 'Simulation of Embedded Systems')
    b.p('A simulator runs the program of a microcontroller on a computer and connects it to '
        'virtual electronic parts such as sensors, displays and motors. Simulation allows a '
        'system to be developed and tested before the hardware is available, and it makes '
        'tests repeatable because the input values can be set exactly. Its limitation is that '
        'the behavior of real components, such as sensor noise, wiring problems and power '
        'supply limits, is not fully reproduced.')

    # ------------------------------------------------------------ 2.2
    b.h2('2.2', 'Related Research')
    b.p(f'Li et al. {cite("li2021")} reviewed greenhouse monitoring methods and technologies '
        'based on the Internet of Things. The review reports that monitoring several parameters '
        'together supports effective greenhouse control, and that wireless communication has '
        'been replacing wired data transmission in greenhouses.')
    b.p(f'Ardiansah et al. {cite("ardiansah2020")} reviewed greenhouse monitoring and automation '
        'systems that use Arduino boards, and discussed the advantages and challenges of '
        'precision farming based on IoT.')
    b.p(f'Angkasa et al. {cite("angkasa2024")} developed an IoT-based automation and control '
        'system for a greenhouse at Malikussaleh University. The system uses an ESP32 '
        'microcontroller to monitor temperature, soil moisture and the water level of a tank. It '
        'stores the data in Firebase and provides remote monitoring through a mobile '
        'application.')
    b.p('These studies show that a low-cost microcontroller combined with a cloud platform is a '
        'common and practical approach for greenhouse monitoring. This project follows the same '
        'approach with an ESP32 microcontroller and Firebase.')

    # ------------------------------------------------------------ 2.3
    b.h2('2.3', 'Related Work')
    b.p(f'The Automated Greenhouse project {cite("instructables_auto")}, shown in Figure 2.1, is '
        'a small greenhouse that regulates its temperature with a lamp, a servo motor that opens '
        'a window and a fan. It also aims to keep the soil moisture at a steady level.')
    b.figure(str(PHOTOS / 'greenhouse_example.png'),
             f'Example of an automated greenhouse {cite("instructables_auto")}', width=250)
    b.p(f'The Arduino Grove WiFi Enabled Greenhouse project {cite("instructables_grove")} uses '
        'an Arduino board with Grove sensor modules for temperature and humidity, light, '
        'ultraviolet light and soil moisture. It shows information on a 16x2 display and has a '
        'Wi-Fi connection.')
    b.p('Existing greenhouse automation systems mainly monitor the environment and control '
        'actuators such as fans, heaters and irrigation systems. Compared with the works above, '
        'this project focuses on the following points.')
    b.items(['The ventilation fan is controlled by both temperature and humidity, each with its '
             'own hysteresis.',
             'The readings are stored in a cloud database and shown on a web dashboard with '
             '24-hour charts.',
             'The user can control each device manually and change the threshold values from '
             'the dashboard.',
             'Automatic control continues when the internet connection is lost.',
             'The system is developed and demonstrated in a simulator, with a simulated '
             'day-and-night environment.'], marker='{n})')

    # ------------------------------------------------------------ 2.4
    b.h2('2.4', 'Related Technology')
    b.h3('2.4.1', 'Hardware')
    b.p('This section describes the hardware components that the system is designed for. In '
        'this project they are simulated in Wokwi, and the simulated part that represents each '
        'component is stated.')

    b.h4('2.4.1.1', 'ESP32 Microcontroller')
    b.p('The ESP32 is a low-cost microcontroller from Espressif Systems with built-in Wi-Fi and '
        'Bluetooth. It has a dual-core processor that runs at up to 240 MHz, 34 programmable '
        f'input and output pins and 12-bit analog-to-digital converters {cite("esp32")}. In this '
        'project the ESP32 reads the sensors, controls the devices and exchanges data with the '
        'cloud database over Wi-Fi. The two processor cores are used separately: one core runs '
        'the control loop and the other handles the cloud communication, so a slow network does '
        'not delay the control of the devices. An ESP32 development board is shown in Figure '
        '2.2.')
    b.figure(str(PHOTOS / 'esp32.jpeg'), 'ESP32 microcontroller', width=170)

    b.h4('2.4.1.2', 'DHT22 Temperature and Humidity Sensor')
    b.p('The DHT22, also called AM2302, is a digital sensor that measures air temperature and '
        'relative humidity and sends both values on a single data pin. It measures temperature '
        'from −40 to 80 °C with an accuracy of ±0.5 °C and relative humidity '
        f'from 0 to 100 % with an accuracy of ±2 %. A new reading is available every 2 '
        f'seconds {cite("dht22")}. The DHT22 is more accurate than the cheaper DHT11, so it was '
        'chosen for this project. Both sensors are shown in Figure 2.3.')
    b.figure(str(PHOTOS / 'dht.jpeg'), 'Temperature and humidity sensors (DHT11 and DHT22)',
             width=170)

    b.h4('2.4.1.3', 'Soil Moisture Sensor')
    b.p('A soil moisture sensor measures the water content of the soil and gives an analog '
        'voltage that the microcontroller reads and converts to a percentage. The system uses '
        'this value to decide when irrigation is needed. In the simulation a slide potentiometer '
        'represents the soil moisture sensor: moving the slider changes the '
        'analog voltage in the same way as wetter or drier soil. A soil moisture sensor is shown '
        'in Figure 2.4.')
    b.figure(str(PHOTOS / 'soil_moisture.jpeg'), 'Soil moisture sensor', width=160)

    b.h4('2.4.1.4', 'Light Sensor')
    b.p('A photoresistor, or light dependent resistor (LDR), is a component whose resistance '
        'decreases when more light falls on it. An LDR module gives an analog voltage that '
        'depends on the light level. The firmware converts this voltage to illuminance in lux '
        f'with the formula given for the simulated sensor {cite("wokwi_ldr")}, so the light '
        'thresholds can be set in lux.')

    b.h4('2.4.1.5', 'LED Grow Light')
    b.p('An LED grow light provides the light that plants need when natural sunlight is not '
        'enough, as shown in Figure 2.5. In the simulation, a ring of 16 addressable LEDs '
        '(NeoPixel) represents the grow light and lights up in purple when it is on.')
    b.figure(str(PHOTOS / 'grow_light.png'), 'LED grow light', width=120)

    b.h4('2.4.1.6', 'Irrigation Pump and Ventilation Fan')
    b.p('The irrigation pump supplies water to the plants, and the ventilation fan removes hot '
        'or humid air from the greenhouse. They are shown in Figures 2.6 and 2.7. In the '
        'simulation, a stepper motor with an A4988 driver represents the pump, and a servo motor '
        'that sweeps back and forth represents the fan, so that the state of each device can be '
        'seen clearly.')
    b.figure(str(PHOTOS / 'pump.png'), 'Irrigation pump', width=130)
    b.figure(str(PHOTOS / 'fan.jpeg'), 'Ventilation fan', width=130)

    b.h4('2.4.1.7', 'Liquid Crystal Display (LCD)')
    b.p('A 16x2 character LCD with an I2C interface shows the current readings and the '
        'connection status at the greenhouse. The I2C interface needs only two signal pins of '
        'the microcontroller.')

    b.h3('2.4.2', 'Software')

    b.h4('2.4.2.1', 'Wokwi Simulator')
    b.p('Wokwi is a simulator for embedded and IoT systems. It simulates microcontroller boards '
        'such as the ESP32 together with many electronic parts, including sensors, displays and '
        f'motors {cite("wokwi")}. Wokwi runs the firmware file that is compiled for the real '
        'ESP32, so the program does not need to be changed for the simulation. The circuit is '
        'described in a file named diagram.json. The simulated ESP32 connects to a virtual Wi-Fi '
        f'access point that gives it access to the internet {cite("wokwi_wifi")}, which allows '
        'the firmware to reach the real cloud database. In this project Wokwi is used as an '
        'extension of Visual Studio Code. The circuit of this project in Wokwi is shown in '
        'Figure 3.3.')

    b.h4('2.4.2.2', 'Visual Studio Code and PlatformIO')
    b.p(f'Visual Studio Code is a free source code editor from Microsoft {cite("vscode")}. '
        'PlatformIO is a development tool for embedded systems that works inside Visual Studio '
        f'Code. It manages the compiler, the board settings and the libraries of a project '
        f'{cite("platformio")}. In this project the firmware is written in C++ with the Arduino '
        'framework for the ESP32 and is built with PlatformIO. This replaces the Arduino IDE '
        'that was planned in the proposal, because PlatformIO works together with the Wokwi '
        'extension in the same editor.')

    b.h4('2.4.2.3', 'Firebase Realtime Database')
    b.p('Firebase is an application development platform from Google. The Firebase Realtime '
        'Database is a cloud-hosted NoSQL database that stores data as one JSON tree and '
        f'synchronizes it to every connected client in real time {cite("rtdb")}. When a value '
        'changes, every open dashboard receives the new value without asking for it again. This '
        'suits a monitoring system, in which small values change often.')
    b.p('The database can be used in two ways. A web page uses the Firebase JavaScript SDK, '
        'which keeps a connection open and receives changes immediately. A device such as the '
        'ESP32 can use the REST API, in which any location in the database is read or written '
        f'with an ordinary HTTPS request {cite("rtdb_rest")}. This project uses the REST API on '
        'the ESP32 because it needs only a small amount of code. Access to the data is '
        'controlled by security rules that are stored with the database.')

    b.h4('2.4.2.4', 'Firebase Hosting')
    b.p('Firebase Hosting is a hosting service for web applications. It serves the files of a '
        f'website over a secure HTTPS connection {cite("hosting")}. In this project it hosts the '
        'web dashboard, so the dashboard and the database are on the same platform and the user '
        'can open the dashboard from any device with a web browser.')

    b.h4('2.4.2.5', 'HTML, CSS and JavaScript')
    b.p('HTML, CSS and JavaScript are the standard languages of web pages. HTML describes the '
        'content, CSS describes the appearance and JavaScript adds the behavior '
        f'{cite("mdn_js")}. The dashboard of this project is written directly in these three '
        'languages without a web framework, which keeps every file short and easy to explain.')

    b.h4('2.4.2.6', 'Chart.js')
    b.p('Chart.js is an open-source JavaScript library that draws charts on a web page '
        f'{cite("chartjs")}. The dashboard uses it to draw the 24-hour charts of temperature, '
        'humidity, soil moisture and light.')

    b.h4('2.4.2.7', 'Git')
    b.p(f'Git is a distributed version control system {cite("git")}. It records every change of '
        'the source code, so earlier versions can be compared and restored. In this project Git '
        'keeps the history of the firmware and the dashboard.')
