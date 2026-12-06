"""Figure 4.2: readings of the simulated environment on 8 Nov 2026, from the history
saved in the database (report/history_snapshot.json). Run: python fig_4_simday.py"""

import datetime
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.dates as mdates
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
points = json.loads((HERE.parent / 'history_snapshot.json').read_text())
day = [p for p in points if p.get('sim') and
       datetime.datetime.fromtimestamp(p['ts'] / 1000).date() == datetime.date(2026, 11, 8)]
t = [datetime.datetime.fromtimestamp(p['ts'] / 1000) for p in day]

plt.rcParams.update({'font.family': 'Arial', 'font.size': 8})
fig, axes = plt.subplots(3, 1, figsize=(5.76, 5.4), sharex=True)
ax = axes[0]
ax.plot(t, [p['temp'] for p in day], color='#E4572E', marker='o', ms=2.5, label='Temperature')
ax.axhline(30, color='#E4572E', lw=0.7, ls='--')
ax.text(t[7], 30.4, 'fan on above 30 °C', color='#E4572E', fontsize=7)
ax.set_ylabel('Temperature (°C)')
twin = ax.twinx()
twin.plot(t, [p['humid'] for p in day], color='#2E86DE', marker='o', ms=2.5, label='Humidity')
twin.set_ylabel('Humidity (%)')
twin.set_ylim(50, 95)
ax.legend(handles=ax.get_lines()[:1] + twin.get_lines(), loc='lower right', fontsize=7)

ax = axes[1]
ax.plot(t, [p['soil'] for p in day], color='#8D6E3F', marker='o', ms=2.5)
for y, label in [(35, 'pump on below 35 %'), (45, 'pump off above 45 %')]:
    ax.axhline(y, color='#8D6E3F', lw=0.7, ls='--')
    ax.text(t[9], y + 0.6, label, color='#8D6E3F', fontsize=7)
ax.set_ylabel('Soil moisture (%)')
ax.set_ylim(30, 56)

ax = axes[2]
ax.plot(t, [max(p['lux'], 0.5) for p in day], color='#C9960C', marker='o', ms=2.5)
ax.set_yscale('log')
ax.axhline(50, color='#C9960C', lw=0.7, ls='--')
ax.text(t[13], 70, 'grow light on below 50 lux', color='#C9960C', fontsize=7)
ax.set_ylabel('Light (lux)')
ax.set_xlabel('Real time on 8 November 2026')
ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))
for a in axes:
    a.grid(alpha=0.3)
fig.tight_layout()
out = HERE / 'fig_4_2_simulated_day.png'
fig.savefig(out, dpi=300)
print(out, len(day), 'points')
