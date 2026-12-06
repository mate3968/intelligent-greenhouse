"""Appendices: A. selected source code, B. how to run the system.

The code is copied from the project files at build time, so the appendix always
matches the current code. secrets.h is never included.
"""

import re
from pathlib import Path

from docx.shared import Pt

CODE = Path(__file__).resolve().parents[2]  # the repository root


def _function(path, signature):
    """The text of one top-level C++ function: from its signature to the closing brace."""
    text = (CODE / path).read_text(encoding='utf-8')
    start = text.index(signature)
    end = text.index('\n}\n', start) + 2
    return text[start:end]


def _lines(path, first, last):
    """Lines from the first line containing `first` to the first line after it containing `last`."""
    lines = (CODE / path).read_text(encoding='utf-8').splitlines()
    a = next(i for i, line in enumerate(lines) if first in line)
    b = next(i for i in range(a, len(lines)) if last in lines[i])
    return '\n'.join(lines[a:b + 1])


def code_block(b, text):
    """Source code, one paragraph per line, in a monospaced font."""
    b.gap(6)
    for line in text.replace('\t', '    ').splitlines():
        paragraph = b.par('Code', after=0)
        paragraph.add_run(line if line else ' ')
    b.gap(12)


def appendix_title(b, letter, title):
    p = b.par('Page Title', f'APPENDIX {letter}', after=6)
    p.paragraph_format.page_break_before = letter != 'A'
    b.par('Page Title', title, before=0)


def sub(b, number, title):
    """A sub-heading that is not listed in the table of contents."""
    p = b.par('Report Body No Indent', f'**{number}  {title}**', before=18)
    p.paragraph_format.keep_with_next = True


def build(b):
    appendix_title(b, 'A', 'SELECTED SOURCE CODE')
    b.p('This appendix contains the most important parts of the source code. The complete '
        'project consists of the ESP32 firmware (main.cpp, cloud.cpp, environment.cpp and '
        'shared.cpp), the circuit (diagram.json), the database rules (database.rules.json) and '
        'the web dashboard (index.html, style.css, auth.js and app.js). Private values such as '
        'passwords are kept in the file secrets.h, which is not part of the source code and is '
        'not shown here.')

    sub(b, 'A.1', 'Automatic control with hysteresis (main.cpp)')
    b.p('Decides from the readings and the thresholds whether each device should run in Auto '
        'mode. Each device turns on past its ON threshold and off only past its OFF threshold.')
    code_block(b, _function('src/main.cpp', 'void updateAutoStates('))

    sub(b, 'A.2', 'Choosing the mode of each device (main.cpp)')
    b.p('Uses the modes from the dashboard while online and Auto for every device while offline, '
        'and ends a manual On of the pump after 5 minutes.')
    code_block(b, _function('src/main.cpp', 'bool applyMode('))
    code_block(b, _lines('src/main.cpp', '// Picks the modes to use', '  return modes;') + '\n}')

    sub(b, 'A.3', 'Conversion of the light sensor reading to lux (main.cpp)')
    code_block(b, _function('src/main.cpp', 'float luxFromAdc('))

    sub(b, 'A.4', 'Request to the Firebase Realtime Database (cloud.cpp)')
    b.p('Every read and write of the ESP32 goes through this function, which sends an HTTPS '
        'request to the REST API of the database.')
    code_block(b, _function('src/cloud.cpp', 'int firebaseRequest('))

    sub(b, 'A.5', 'Database security rules (database.rules.json)')
    b.p('Only accounts with a role can read the data. Only the Administrator can change the '
        'thresholds, and only the device account can write readings and history.')
    code_block(b, (CODE / 'database.rules.json').read_text(encoding='utf-8').strip())

    sub(b, 'A.6', 'Saving the thresholds on the dashboard (app.js)')
    code_block(b, _lines('dashboard/app.js', 'form.addEventListener("submit"', '});'))

    appendix_title(b, 'B', 'HOW TO RUN THE SYSTEM')
    b.p('The following steps run the system on a computer with Visual Studio Code.')
    b.items(['Install Visual Studio Code with the PlatformIO and Wokwi extensions, and activate '
             'the Wokwi license.',
             'Open the folder greenhouse-system. Copy include/secrets.example.h to '
             'include/secrets.h and fill in the Firebase values.',
             'Build the firmware with PlatformIO (the Build button in the status bar).',
             'Open diagram.json and start the simulation. The LCD shows the readings, and the '
             'mark at the end of the first line shows * when the system is online.',
             'Move the slide switch to the right to use the simulated environment, or to the '
             'left to change the sensor values by hand.',
             'Open https://smart-greenhouse-8aaf8.web.app in a web browser and sign in with an '
             'account created by the Administrator.',
             'To publish a new version of the dashboard or the rules, run firebase deploy in the '
             'folder greenhouse-system.'], marker='{n})')
