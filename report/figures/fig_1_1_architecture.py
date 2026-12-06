"""Figure 1.1: architecture of the system in three layers.

Run:  python fig_1_1_architecture.py   (writes fig_1_1_architecture.png next to this file)
"""

from pathlib import Path

from diagram import Canvas

BLUE, BLUE_FILL = '#3F72AF', '#EDF3FA'
ORANGE, ORANGE_FILL = '#B5651D', '#FCF2E6'
GREEN, GREEN_FILL = '#3D7A43', '#ECF5EC'
INK, SOFT = '#1A1A1A', '#333333'

c = Canvas(415, 288)


def band(y, h, label, color, fill, dash=None):
    c.box(1, y, 413, h, fill=fill, outline=color, width=1.0, radius=6, dash=dash)
    c.text(9, y + 10, label, 7.5, bold=True, color=color, anchor='lm')


def card(x, y, w, h, title, lines, size=7.5):
    c.box(x, y, w, h, outline='#555555')
    c.text(x + w / 2, y + 11, title, 8.5, bold=True, color=INK)
    c.lines(x + w / 2, y + 19, lines, size, leading=10, color=SOFT)


# --- application layer
band(1, 80, 'APPLICATION LAYER (real)', BLUE, BLUE_FILL)
card(14, 22, 150, 50, 'Users', ['General User: monitor, manual control',
                                 'Administrator: also sets thresholds'])
card(222, 20, 179, 54, 'Web dashboard (Firebase Hosting)',
     ['Live readings, alerts, 24-hour charts', 'Auto / On / Off control, thresholds'])
c.arrow([(164, 47), (222, 47)], both=True)
c.text(193, 41, 'web browser', 7, color=SOFT)

# --- cloud layer
band(107, 58, 'CLOUD LAYER (real): Firebase Realtime Database', ORANGE, ORANGE_FILL)
chips = [('live', 'readings, device states'), ('history', 'one point per minute'),
         ('settings', 'thresholds'), ('control', 'Auto / On / Off modes')]
for i, (name, note) in enumerate(chips):
    x = 14 + i * 99.5
    c.box(x, 127, 89, 30, outline='#555555')
    c.text(x + 44.5, 137, name, 8, bold=True, color=INK)
    c.text(x + 44.5, 148, note, 7, color=SOFT)

c.arrow([(311.5, 74), (311.5, 107)], both=True)
c.lines(318, 85, ['Firebase JavaScript SDK:', 'live updates, user commands'], 7, leading=9,
        color=SOFT, anchor='la')

# --- device layer
band(191, 96, 'DEVICE LAYER (simulated in Wokwi)', GREEN, GREEN_FILL, dash=(4, 2.5))
card(14, 211, 118, 68, 'Sensors', ['DHT22 temperature and', 'humidity sensor',
                                    'LDR light sensor', 'Soil moisture sensor'])
card(154, 211, 107, 68, 'ESP32', ['Real firmware (C++)', 'Automatic control', 'with thresholds',
                                   'Wi-Fi and cloud sync'])
card(283, 211, 118, 68, 'Devices', ['Ventilation fan (servo)', 'Irrigation pump (stepper)',
                                    'LED grow light (NeoPixel)', 'LCD 16x2 display'])
c.arrow([(132, 245), (154, 245)])
c.arrow([(261, 245), (283, 245)])

c.arrow([(207.5, 165), (207.5, 211)], both=True)
c.lines(214, 169, ['HTTPS (REST API), every few seconds:', 'readings up, settings and commands down'],
        7, leading=9, color=SOFT, anchor='la')

print(c.save(Path(__file__).with_suffix('.png')))
