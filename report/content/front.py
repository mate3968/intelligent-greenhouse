"""Front pages of the report: cover, title page, approval page, acknowledgements,
abstract and the contents lists. Layout follows the template files 1.Cov, 2.Intro,
3.Abs and 4.Cont (empty lines of a given font size set the vertical spacing there,
and the same sizes are used here).
"""

from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import parse_xml
from docx.shared import Pt

from reportlib import (GAP, NS, TEXT_W, TOC_FIGURES, TOC_MAIN, TOC_TABLES, add_bookmark,
                       add_field, add_text)

TITLE_LINES = ['INTELLIGENT GREENHOUSE MONITORING AND', 'AUTOMATION SYSTEM']
TITLE = 'Intelligent Greenhouse Monitoring and Automation System'
AUTHOR = 'Yossawat Bukbun'
YEAR = '2026'
ADVISOR = 'Asst.Prof.Gp.Capt. Thongchai Yooyatiwong, Ph.D.'
COMMITTEE = ['Asst.Prof. Chayapol Kamyod, Ph.D.', 'Acting Sub LT. Pakpoom Prommool, Ph.D.']
COPYRIGHT = '©COPYRIGHT BY MAE FAH LUANG UNIVERSITY'
KEYWORDS = ['Greenhouse', 'Internet of Things', 'ESP32', 'Firebase', 'Smart Agriculture',
            'Automation', 'Simulation']

CENTER, RIGHT, LEFT = WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.LEFT


def line(b, text='', size=12, bold=True, align=CENTER, spacing=1.5, **kw):
    paragraph = b.par('Normal', **kw)
    paragraph.alignment = align
    paragraph.paragraph_format.line_spacing = spacing
    if text:
        add_text(paragraph, text, bold=bold, size=size)
    return paragraph


def blank(b, size):
    """An empty line as tall as text of this size."""
    paragraph = b.par('Normal')
    half_points = int(size * 2)
    paragraph._p.get_or_add_pPr().append(parse_xml(
        f'<w:rPr {NS}><w:sz w:val="{half_points}"/><w:szCs w:val="{half_points}"/></w:rPr>'))
    return paragraph


def title(b, **kw):
    paragraph = line(b, **kw)
    for i, text in enumerate(TITLE_LINES):
        run = paragraph.add_run(text)
        run.bold = True
        run.font.size = Pt(14)
        if i < len(TITLE_LINES) - 1:
            run.add_break()
    return paragraph


def cover(b, logo):
    line(b, size=16).add_run().add_picture(str(logo), width=Pt(75.15))
    title(b)
    blank(b, 85)
    line(b, AUTHOR.upper())
    blank(b, 85)
    for text in ('BACHELOR OF ENGINEERING', 'IN', 'COMPUTER ENGINEERING'):
        line(b, text)
    blank(b, 57)
    for text in ('SCHOOL OF INFORMATION TECHNOLOGY', 'MAE FAH LUANG UNIVERSITY', YEAR):
        line(b, text)
    line(b, COPYRIGHT, size=10)


def title_page(b):
    title(b)
    blank(b, 90)
    line(b, AUTHOR.upper())
    blank(b, 90)
    for text in ('A COMPUTER ENGINEERING PROJECT SUBMITTED TO',
                 'MAE FAH LUANG UNIVERSITY IN PARTIAL FULFILLMENT OF',
                 'THE REQUIREMENTS FOR THE DEGREE OF',
                 'BACHELOR OF ENGINEERING', 'IN', 'COMPUTER ENGINEERING'):
        line(b, text)
    blank(b, 95)
    for text in ('SCHOOL OF INFORMATION TECHNOLOGY', 'MAE FAH LUANG UNIVERSITY', YEAR):
        line(b, text)
    line(b, COPYRIGHT, size=10)


def approval_page(b):
    title(b).paragraph_format.page_break_before = True
    blank(b, 25)
    line(b, AUTHOR.upper(), bold=False)
    blank(b, 25)
    for text in ('THIS COMPUTER ENGINEERING PROJECT HAS BEEN APPROVED',
                 'TO BE A PARTIAL FULFILLMENT OF THE REQUIREMENTS',
                 'FOR THE DEGREE OF BACHELOR OF ENGINEERING', 'IN', 'COMPUTER ENGINEERING', YEAR):
        line(b, text, bold=False)
    line(b)
    line(b, 'EXAMINING COMMITTEE', bold=False, align=LEFT)
    for name, role in [(ADVISOR, 'ADVISOR')] + [(name, 'COMMITTEE') for name in COMMITTEE]:
        signature = line(b, '\t' + '.' * 84 + role, bold=False, align=LEFT, before=24)
        signature.paragraph_format.tab_stops.add_tab_stop(Pt(40.5))
        printed = line(b, f'\t\t({name})', bold=False, align=LEFT)
        printed.paragraph_format.tab_stops.add_tab_stop(Pt(40.5))
        printed.paragraph_format.tab_stops.add_tab_stop(Pt(58.5))
    line(b, COPYRIGHT, size=10, bold=False, before=79)


def acknowledgements(b):
    add_bookmark(b.par('Front Title', 'ACKNOWLEDGEMENTS'), '_FrontAcknowledgements', 9001)
    b.p('This project would not have been successful without the kind support of my advisor, '
        f'{ADVISOR}, and the committee members, {COMMITTEE[0]} and {COMMITTEE[1]} '
        'I would like to thank them for their advice, comments and help throughout the project.',
        after=18)
    b.p('I am also grateful to my parents and friends for their continuous encouragement. '
        'This accomplishment would not have been possible without them.', after=18)
    b.p('Finally, I acknowledge the use of Claude, an AI assistant developed by Anthropic, as a '
        'supporting tool for program development and for preparing this document.')
    for _ in range(3):
        line(b, spacing=1.0)
    line(b, AUTHOR, bold=False, align=RIGHT, spacing=1.0)


VALUE_X = 126       # pt: where the values start, just right of the widest label


def _entry(b, label, value, size=None, **kw):
    """One row of the block above the abstract: bold label, then the value."""
    paragraph = b.par('Normal', **kw)
    paragraph.paragraph_format.left_indent = Pt(VALUE_X)
    paragraph.paragraph_format.first_line_indent = Pt(-VALUE_X)
    stops = paragraph.paragraph_format.tab_stops
    stops.add_tab_stop(Pt(VALUE_X))
    stops.add_tab_stop(Pt(TEXT_W), WD_TAB_ALIGNMENT.RIGHT)
    if label:
        paragraph.add_run(label).bold = True
    run = paragraph.add_run('\t' + value)
    if size:
        run.font.size = Pt(size)
    return paragraph


def abstract(b):
    _entry(b, 'Title', TITLE)
    _entry(b, 'Author', f'Mr. {AUTHOR}', before=18, after=18)
    degree = _entry(b, 'Degree', 'Bachelor of Engineering', after=12)
    degree.runs[-1].add_break()
    degree.add_run('(Computer Engineering)')
    # 11.5 pt, so the advisor's name and the role fit on one line.
    committee = [(ADVISOR, 'Advisor')] + [(name, 'Committee') for name in COMMITTEE]
    for i, (name, role) in enumerate(committee):
        row = _entry(b, 'Supervisory Committee' if i == 0 else '', f'{name}\t{role}',
                     size=11.5, after=6)
        row.paragraph_format.line_spacing = 1.5

    add_bookmark(b.par('Front Title', 'ABSTRACT', before=GAP, after=GAP), '_FrontAbstract', 9002)
    b.p('This senior project presents the design and development of an Intelligent Greenhouse '
        'Monitoring and Automation System using Internet of Things (IoT) technology. The system '
        'monitors four environmental parameters of a greenhouse: temperature, humidity, soil '
        'moisture and light intensity. An ESP32 microcontroller reads the sensors and '
        'automatically controls a ventilation fan, an irrigation pump and an LED grow light '
        'according to threshold values. It exchanges data with a Firebase Realtime Database over '
        'the internet. A web dashboard shows the live readings and 24-hour charts, and allows the '
        'user to switch each device between automatic and manual operation and to change the '
        'threshold values remotely.', after=18)
    b.p('Because the hardware could not be obtained within the project period, the ESP32 board, '
        'the sensors and the actuators are simulated with the Wokwi simulator, while the '
        'firmware, the cloud database and the web dashboard are real and work over the internet. '
        'A simulated day-and-night environment was added so that a full day of automatic control '
        'can be demonstrated in a short time. All twelve functional tests passed, including '
        'automatic control with hysteresis, manual control from the dashboard, user roles and '
        'continued automatic control without an internet connection. In the simulator, a manual '
        'command took about 7 seconds to reach a device.').paragraph_format.keep_with_next = True
    keywords = b.par('Normal', before=30)
    keywords.paragraph_format.left_indent = Pt(58.5)
    keywords.paragraph_format.first_line_indent = Pt(-58.5)
    keywords.paragraph_format.line_spacing = 1.5
    keywords.add_run('Keywords:').bold = True
    keywords.add_run('  ' + '/'.join(KEYWORDS))


def _page_header(b, label):
    """The bold "Table ... Page" line above a contents list."""
    paragraph = b.par('Normal', after=18)
    paragraph.paragraph_format.tab_stops.add_tab_stop(Pt(TEXT_W), WD_TAB_ALIGNMENT.RIGHT)
    paragraph.add_run(f'{label}\tPage').bold = True


def contents(b):
    b.par('Contents Title', 'TABLE OF CONTENTS')
    _page_header(b, '')
    # Front pages are listed by hand, because their numbers are printed in brackets.
    for label, bookmark in [('ACKNOWLEDGEMENTS', '_FrontAcknowledgements'),
                            ('ABSTRACT', '_FrontAbstract'),
                            ('LIST OF TABLES', '_FrontTables'),
                            ('LIST OF FIGURES', '_FrontFigures')]:
        entry = b.par('toc 9', f'{label}\t(')
        add_field(entry, f'PAGEREF {bookmark} \\h', '0')
        entry.add_run(')')
    b.par('toc 9', 'CHAPTER', before=18)
    add_field(b.par('Normal'), TOC_MAIN, 'Update this field to build the contents.')

    tables = b.par('Front Title', 'LIST OF TABLES')
    tables.paragraph_format.page_break_before = True
    add_bookmark(tables, '_FrontTables', 9003)
    _page_header(b, 'Table')
    add_field(b.par('Normal'), TOC_TABLES, 'Update this field to build the list.')

    figures = b.par('Front Title', 'LIST OF FIGURES')
    figures.paragraph_format.page_break_before = True
    add_bookmark(figures, '_FrontFigures', 9004)
    _page_header(b, 'Figure')
    add_field(b.par('Normal'), TOC_FIGURES, 'Update this field to build the list.')
