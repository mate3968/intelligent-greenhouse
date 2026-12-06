"""Chapter 3 diagrams. Run:  python fig_ch3.py   (writes fig_3_*.png next to this file)"""

from pathlib import Path

from diagram import Canvas

HERE = Path(__file__).resolve().parent
INK, SOFT, LINE = '#1A1A1A', '#333333', '#555555'
BLUE, BLUE_FILL = '#3F72AF', '#EDF3FA'
GREEN, GREEN_FILL = '#3D7A43', '#ECF5EC'
ORANGE, ORANGE_FILL = '#B5651D', '#FCF2E6'
GRAY_FILL = '#F2F2F2'


def label_box(c, x, y, w, h, lines, title=None, fill='#ffffff', outline=LINE, size=7.5):
    c.box(x, y, w, h, fill=fill, outline=outline)
    top = y + h / 2 - (len(lines) + (1 if title else 0)) * size * 1.3 / 2 + size * 0.65
    if title:
        c.text(x + w / 2, top, title, size + 0.5, bold=True, color=INK)
        top += size * 1.3
    for i, text in enumerate(lines):
        c.text(x + w / 2, top + i * size * 1.3, text, size, color=SOFT)


# ------------------------------------------------------------- use case diagrams

def use_case_existing():
    c = Canvas(415, 210)
    c.box(110, 6, 290, 198, fill='#ffffff', outline=LINE, radius=2)
    c.text(255, 18, 'Existing greenhouse (manual)', 8, bold=True, color=INK)
    c.actor(50, 80, 'Farmer')
    cases = ['Check temperature and humidity', 'Check soil moisture', 'Water the plants',
             'Open or close the ventilation', 'Turn the lights on or off']
    for i, text in enumerate(cases):
        y = 44 + i * 34
        c.ellipse(255, y, 200, 24)
        c.text(255, y, text, 7.5, color=SOFT)
        c.line([(64, 98), (155, y)], SOFT, 0.7)
    return c.save(HERE / 'fig_3_1_usecase_existing.png')


def use_case_new():
    c = Canvas(415, 300)
    c.box(95, 6, 225, 288, fill='#ffffff', outline=LINE, radius=2)
    c.text(207.5, 18, 'Intelligent Greenhouse System', 8, bold=True, color=INK)
    user_cases = ['Sign in', 'View live readings', 'View 24-hour charts', 'See alerts',
                  'Control devices (Auto / On / Off)']
    admin_cases = ['Set threshold values', 'Manage user accounts']
    device_cases = ['Send readings and states', 'Control devices automatically']
    y = 40
    pos = {}
    for text in user_cases + admin_cases + device_cases:
        if text == admin_cases[0] or text == device_cases[0]:
            y += 6
        c.ellipse(207.5, y, 180, 21)
        c.text(207.5, y, text, 7.5, color=SOFT)
        pos[text] = y
        y += 26
    c.actor(40, 70, 'General User')
    c.actor(40, 190, 'Administrator')
    c.actor(370, 225, 'ESP32\n(device)')
    for text in user_cases:
        c.line([(54, 88), (117.5, pos[text])], SOFT, 0.7)
    for text in admin_cases:
        c.line([(54, 208), (117.5, pos[text])], SOFT, 0.7)
    for text in device_cases:
        c.line([(356, 243), (297.5, pos[text])], SOFT, 0.7)
    # Administrator inherits the General User's use cases (UML generalization).
    c.arrow([(40, 186), (40, 127)], SOFT, 0.7, head=6)
    c.text(46, 156, 'is a', 7, italic=True, color=SOFT, anchor='lm')
    return c.save(HERE / 'fig_3_3_usecase_new.png')


# ------------------------------------------------------------- block diagram

def block_diagram():
    c = Canvas(415, 250)
    c.box(150, 70, 115, 110, fill=GREEN_FILL, outline=GREEN, width=1.0)
    c.text(207.5, 84, 'ESP32 DevKitC V4', 8.5, bold=True, color=INK)
    c.lines(207.5, 100, ['Core 1: sensors, control,', 'devices, display',
                         'Core 0: Wi-Fi and', 'cloud sync', 'Flash: thresholds'], 7, leading=9.5,
            color=SOFT)
    inputs = [('DHT22', 'temperature, humidity', 'GPIO 32 (digital)'),
              ('LDR module', 'light level', 'GPIO 34 (analog)'),
              ('Slide potentiometer', 'soil moisture', 'GPIO 35 (analog)'),
              ('Slide switch', 'sensors / simulated', 'GPIO 13 (digital)')]
    outputs = [('Servo motor', 'ventilation fan', 'GPIO 18 (PWM)'),
               ('A4988 + stepper', 'irrigation pump', 'GPIO 2 (STEP)'),
               ('NeoPixel ring', 'LED grow light', 'GPIO 15 (data)'),
               ('LCD 16x2 (I2C)', 'readings, status', 'GPIO 21 SDA, 22 SCL')]
    for i, (name, what, pin) in enumerate(inputs):
        y = 14 + i * 58
        label_box(c, 4, y, 100, 44, [what, pin], title=name)
        c.arrow([(104, y + 22), (150, 95 + i * 22)], SOFT, 0.8, head=4)
    for i, (name, what, pin) in enumerate(outputs):
        y = 14 + i * 58
        label_box(c, 311, y, 100, 44, [what, pin], title=name)
        c.arrow([(265, 95 + i * 22), (311, y + 22)], SOFT, 0.8, head=4)
    c.box(160, 208, 95, 34, fill=ORANGE_FILL, outline=ORANGE)
    c.lines(207.5, 215, ['Firebase', 'Realtime Database'], 7.5, leading=10, color=INK)
    c.arrow([(207.5, 180), (207.5, 208)], SOFT, 0.8, head=4, both=True)
    c.text(213, 194, 'Wi-Fi, HTTPS', 6.5, color=SOFT, anchor='lm')
    return c.save(HERE / 'fig_3_2_block_diagram.png')


# ------------------------------------------------------------- database tree

def database_tree():
    c = Canvas(415, 236)
    c.box(150, 4, 115, 22, fill=ORANGE_FILL, outline=ORANGE)
    c.text(207.5, 15, 'Realtime Database (root)', 7.5, bold=True, color=INK)
    c.line([(207.5, 26), (207.5, 33), (75, 33), (75, 40)], SOFT, 0.7)
    c.line([(207.5, 33), (300, 33), (300, 40)], SOFT, 0.7)
    for x, w, name in [(40, 70, 'roles'), (255, 90, 'greenhouse')]:
        c.box(x, 40, w, 20, fill=GRAY_FILL)
        c.text(x + w / 2, 50, name, 7.5, bold=True, color=INK)
    c.line([(75, 60), (75, 76)], SOFT, 0.7)
    c.box(15, 76, 120, 42)
    c.text(21, 85, '<user id>', 7.5, bold=True, color=INK, anchor='lm')
    c.lines(21, 93, ['"admin" | "user" | "device"', 'set in the Firebase console only'],
            6.8, leading=9.6, color=SOFT, anchor='la')
    nodes = [
        ('live', 160, 76, 120, 82, ['temp, humid, soil, lux, dhtOk',
                                     'fan, pump, growLight', 'fanMode, pumpMode,',
                                     'growLightMode, fanForHeat,', 'fanForHumidity, simulated,',
                                     'simClock, updatedAt']),
        ('settings', 292, 76, 119, 72, ['fanOnTemp, fanOffTemp,', 'fanOnHumid, fanOffHumid,',
                                         'pumpOnSoil, pumpOffSoil,', 'lightOnLux, lightOffLux']),
        ('history / <push id>', 160, 172, 120, 58, ['temp, humid, soil, lux,', 'sim, ts',
                                                     '(one point per minute)']),
        ('control', 292, 172, 119, 46, ['fan, pump, growLight:', '"auto" | "on" | "off"']),
    ]
    c.line([(300, 60), (300, 66), (220, 66), (220, 76)], SOFT, 0.7)
    c.line([(300, 66), (351.5, 66), (351.5, 76)], SOFT, 0.7)
    c.line([(286, 66), (286, 165), (220, 165), (220, 172)], SOFT, 0.7)
    c.line([(286, 165), (351.5, 165), (351.5, 172)], SOFT, 0.7)
    for name, x, y, w, h, fields in nodes:
        c.box(x, y, w, h)
        c.text(x + 6, y + 9, name, 7.5, bold=True, color=INK, anchor='lm')
        c.lines(x + 6, y + 17, fields, 6.8, leading=9.6, color=SOFT, anchor='la')
    return c.save(HERE / 'fig_3_4_database.png')


# ------------------------------------------------------------- flowcharts

def terminator(c, cx, cy, text, w=110):
    c.box(cx - w / 2, cy - 10, w, 20, fill=GRAY_FILL, radius=10)
    c.text(cx, cy, text, 7.5, bold=True, color=INK)


def process(c, cx, cy, lines, w=170, h=None):
    h = h or 10 + len(lines) * 9.5
    c.box(cx - w / 2, cy - h / 2, w, h)
    c.lines(cx, cy - len(lines) * 9.5 / 2 + 1.5, lines, 7.2, leading=9.5, color=SOFT)
    return h


def decision(c, cx, cy, lines, w=150, h=40):
    c.diamond(cx, cy, w, h, fill=BLUE_FILL, outline=BLUE)
    c.lines(cx, cy - len(lines) * 9 / 2 + 1, lines, 7, leading=9, color=INK)


def control_flowchart():
    c = Canvas(415, 470)
    cx = 170
    terminator(c, cx, 14, 'Start (every 1 second)', 130)
    c.arrow([(cx, 24), (cx, 36)], SOFT, 0.8, head=4)
    decision(c, cx, 56, ['Switch set to', 'simulated?'])
    process(c, 340, 56, ['Calculate readings with the', 'day-and-night model'], w=140)
    c.arrow([(cx + 75, 56), (270, 56)], SOFT, 0.8, head=4)
    c.text(258, 50, 'Yes', 7, color=SOFT)
    c.arrow([(cx, 76), (cx, 92)], SOFT, 0.8, head=4)
    c.text(cx + 6, 84, 'No', 7, color=SOFT, anchor='lm')
    process(c, cx, 104, ['Read DHT22, LDR and soil sensor;', 'convert to %, lux'], h=24)
    c.line([(340, 70), (340, 125), (cx, 125)], SOFT, 0.8)
    c.arrow([(cx, 116), (cx, 134)], SOFT, 0.8, head=4)
    process(c, cx, 152, ['Hysteresis rules with the thresholds:',
                         'fan on above ON temperature or humidity, off below OFF',
                         'pump on below ON soil, off above OFF',
                         'light on below ON lux, off above OFF'], w=250, h=46)
    c.arrow([(cx, 175), (cx, 191)], SOFT, 0.8, head=4)
    decision(c, cx, 211, ['Synced with the cloud', 'in the last 10 s?'], w=170)
    process(c, 345, 211, ['Offline: use Auto', 'for every device'], w=110)
    c.arrow([(cx + 85, 211), (290, 211)], SOFT, 0.8, head=4)
    c.text(274, 205, 'No', 7, color=SOFT)
    c.arrow([(cx, 231), (cx, 247)], SOFT, 0.8, head=4)
    c.text(cx + 6, 239, 'Yes', 7, color=SOFT, anchor='lm')
    process(c, cx, 257, ['Use the modes from the dashboard'], h=20)
    c.line([(345, 224), (345, 276), (cx, 276)], SOFT, 0.8)
    c.arrow([(cx, 267), (cx, 284)], SOFT, 0.8, head=4)
    decision(c, cx, 304, ['Pump in manual On', 'for 5 minutes?'], w=160)
    process(c, 345, 304, ['Return the pump', 'to Auto'], w=110)
    c.arrow([(cx + 80, 304), (290, 304)], SOFT, 0.8, head=4)
    c.text(274, 298, 'Yes', 7, color=SOFT)
    c.arrow([(cx, 324), (cx, 340)], SOFT, 0.8, head=4)
    c.text(cx + 6, 332, 'No', 7, color=SOFT, anchor='lm')
    process(c, cx, 356, ['Each device: On, Off, or the result of', 'its rule when in Auto'], w=210,
            h=24)
    c.line([(345, 317), (345, 375), (cx, 375)], SOFT, 0.8)
    c.arrow([(cx, 368), (cx, 384)], SOFT, 0.8, head=4)
    process(c, cx, 400, ['Drive fan, pump and grow light; update', 'LCD and terminal; share data with core 0'],
            w=230, h=26)
    c.arrow([(cx, 413), (cx, 430)], SOFT, 0.8, head=4)
    terminator(c, cx, 440, 'Wait for the next second', 140)
    c.line([(cx - 70, 440), (20, 440), (20, 14), (cx - 65, 14)], SOFT, 0.8)
    c.arrow([(30, 14), (cx - 65, 14)], SOFT, 0.8, head=4)
    return c.save(HERE / 'fig_3_5_control_flowchart.png')


def cloud_flowchart():
    c = Canvas(415, 386)
    cx = 170
    terminator(c, cx, 14, 'Start (cloud task, core 0)', 140)
    c.arrow([(cx, 24), (cx, 36)], SOFT, 0.8, head=4)
    decision(c, cx, 56, ['Wi-Fi', 'connected?'], w=120)
    process(c, 340, 56, ['Status: connecting;', 'retry in 0.5 s'], w=120)
    c.arrow([(cx + 60, 56), (280, 56)], SOFT, 0.8, head=4)
    c.text(266, 50, 'No', 7, color=SOFT)
    c.line([(340, 42), (340, 30), (cx, 30)], SOFT, 0.8)
    c.arrow([(cx, 76), (cx, 92)], SOFT, 0.8, head=4)
    c.text(cx + 6, 84, 'Yes', 7, color=SOFT, anchor='lm')
    process(c, cx, 108, ['PUT readings and device states', 'to greenhouse/live'], h=26)
    c.arrow([(cx, 121), (cx, 135)], SOFT, 0.8, head=4)
    process(c, cx, 149, ['If the pump timed out: PATCH', 'control/pump = "auto"'], h=26)
    c.arrow([(cx, 162), (cx, 176)], SOFT, 0.8, head=4)
    process(c, cx, 190, ['GET greenhouse/control', '(Auto / On / Off of each device)'], h=26)
    c.arrow([(cx, 203), (cx, 217)], SOFT, 0.8, head=4)
    process(c, cx, 231, ['Every 3rd cycle: GET greenhouse/settings;',
                         'if valid and changed, use and save in flash'], w=220, h=26)
    c.arrow([(cx, 244), (cx, 260)], SOFT, 0.8, head=4)
    decision(c, cx, 280, ['60 s since the last', 'history point?'], w=150)
    process(c, 345, 280, ['POST a point to', 'greenhouse/history'], w=110)
    c.arrow([(cx + 75, 280), (290, 280)], SOFT, 0.8, head=4)
    c.text(274, 274, 'Yes', 7, color=SOFT)
    c.arrow([(cx, 300), (cx, 318)], SOFT, 0.8, head=4)
    c.text(cx - 6, 306, 'No', 7, color=SOFT, anchor='rm')
    c.line([(345, 293), (345, 312), (cx, 312)], SOFT, 0.8)
    process(c, cx, 332, ['Status: online if every request', 'succeeded, otherwise error'], h=26)
    c.arrow([(cx, 345), (cx, 361)], SOFT, 0.8, head=4)
    terminator(c, cx, 371, 'Wait until 2 s have passed', 150)
    c.line([(cx - 75, 371), (20, 371), (20, 30), (cx, 30)], SOFT, 0.8)
    c.arrow([(cx - 30, 30), (cx - 1, 30)], SOFT, 0.8, head=4)
    return c.save(HERE / 'fig_3_6_cloud_flowchart.png')


# ------------------------------------------------------------- sequence diagram

def manual_sequence():
    c = Canvas(415, 250)
    lanes = [('User', 40), ('Dashboard', 140), ('Firebase', 250), ('ESP32', 365)]
    for name, x in lanes:
        c.box(x - 38, 4, 76, 20, fill=GRAY_FILL)
        c.text(x, 14, name, 7.5, bold=True, color=INK)
        c.line([(x, 24), (x, 244)], '#888888', 0.7, dash=(3, 3))
    msgs = [
        (40, 140, 40, 'Press "On" for the pump'),
        (140, 250, 66, 'set control/pump = "on"'),
        (250, 140, 92, 'notify open dashboards'),
        (365, 250, 128, 'GET control (next cycle)'),
        (250, 365, 150, '{ pump: "on", ... }'),
        (365, 365, 174, 'pump on; 5-minute limit starts'),
        (365, 250, 202, 'PUT live { pump: true, ... }'),
        (250, 140, 226, 'dashboard shows "Running"'),
    ]
    for x1, x2, y, text in msgs:
        if x1 == x2:
            c.box(x1 - 4, y - 6, 8, 14, fill=GREEN_FILL, outline=GREEN)
            c.text(x1 - 8, y, text, 7, color=SOFT, anchor='rm')
            continue
        c.arrow([(x1, y), (x2, y)], SOFT, 0.8, head=4.5)
        c.text((x1 + x2) / 2, y - 6, text, 7, color=SOFT)
    return c.save(HERE / 'fig_3_7_manual_sequence.png')


if __name__ == '__main__':
    for make in (use_case_existing, block_diagram, use_case_new, database_tree,
                 control_flowchart, cloud_flowchart, manual_sequence):
        print(make())
