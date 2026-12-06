"""Helpers for building the final project report as a Word document.

The report follows the School of IT "Book" template (the 12 files in
"Book Template/Example for Final Document in Full Document format"):
A4, Times New Roman 12 pt, 1.5 line spacing, margins 1.5" left and 1" right
and bottom, text starting 1.5" from the top (2" on the first page of a
chapter), page number 1" from the top on the right.

Numbers in headings and captions are typed text, as in the template. The
table of contents and the lists of tables and figures are Word fields built
from paragraph styles, so their page numbers update in Word.
"""

import copy
import re

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX, WD_TAB_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Pt

NS = nsdecls('w', 'r')
FONT = 'Times New Roman'
PAGE_W, PAGE_H = 11906, 16838       # A4, in twips
TEXT_W = 595.3 - 108 - 72           # pt between the left and right margins
GAP = 34.5                          # pt: the blank 30 pt line the template leaves around headings


def tw(pt):
    """Points to twips (1/20 pt), as text for an XML attribute."""
    return str(int(round(pt * 20)))


# ---------------------------------------------------------------- styles

def _rpr(size=None, bold=None, italic=False, font=None):
    x = ''
    if font:
        x += f'<w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:eastAsia="{font}" w:cs="{font}"/>'
    if bold is not None:
        val = '' if bold else ' w:val="0"'
        x += f'<w:b{val}/><w:bCs{val}/>'
    if italic:
        x += '<w:i/><w:iCs/>'
    if size:
        x += f'<w:sz w:val="{int(size * 2)}"/><w:szCs w:val="{int(size * 2)}"/>'
    return x


def _ppr(before=0, after=0, line=1.0, jc='left', first=0, left=0, right=0, hanging=0,
         keep_next=False, keep_lines=False, tabs=(), outline=None):
    x = ''
    if keep_next:
        x += '<w:keepNext/>'
    if keep_lines:
        x += '<w:keepLines/>'
    x += '<w:widowControl/>'
    if tabs:
        x += '<w:tabs>' + ''.join(
            f'<w:tab w:val="{kind}" w:pos="{tw(pos)}"/>' for pos, kind in tabs) + '</w:tabs>'
    x += (f'<w:spacing w:before="{tw(before)}" w:after="{tw(after)}" '
          f'w:line="{int(line * 240)}" w:lineRule="auto"/>')
    indent = f'w:left="{tw(left)}" w:right="{tw(right)}" '
    indent += f'w:hanging="{tw(hanging)}"' if hanging else f'w:firstLine="{tw(first)}"'
    x += f'<w:ind {indent}/><w:jc w:val="{jc}"/>'
    if outline is not None:
        x += f'<w:outlineLvl w:val="{outline}"/>'
    return x


_PAGE_TAB = [(TEXT_W, 'right')]     # page-number column of the contents lists

# Each entry: display name, style id, paragraph settings, run settings.
# Built-in Word styles use Word's internal lower-case names.
STYLE_DEFS = [
    ('Normal', 'Normal', {}, dict(size=12, font=FONT)),
    ('Report Body', 'ReportBody', dict(line=1.5, jc='both', first=36), {}),
    ('Report Body No Indent', 'ReportBodyNoIndent', dict(line=1.5, jc='both'), {}),
    ('Chapter Label', 'ChapterLabel', dict(before=36, jc='center', keep_next=True),
     dict(size=16, bold=True)),
    ('heading 1', 'Heading1', dict(before=GAP, jc='center', keep_next=True, outline=0),
     dict(size=16, bold=True)),
    ('heading 2', 'Heading2', dict(before=GAP, after=GAP, keep_next=True, outline=1),
     dict(size=14, bold=True)),
    ('heading 3', 'Heading3', dict(before=18, line=1.5, first=36, keep_next=True, outline=2),
     dict(bold=True)),
    ('heading 4', 'Heading4', dict(before=6, line=1.5, left=36, first=36, keep_next=True, outline=3),
     dict(bold=True)),
    ('Front Title', 'FrontTitle', dict(after=30, jc='center', keep_next=True, outline=0),
     dict(size=14, bold=True)),
    ('Contents Title', 'ContentsTitle', dict(after=30, jc='center', keep_next=True),
     dict(size=14, bold=True)),
    ('Back Title', 'BackTitle', dict(jc='center', outline=0), dict(size=16, bold=True)),
    ('Page Title', 'PageTitle', dict(before=36, after=GAP, jc='center', keep_next=True),
     dict(size=16, bold=True)),
    ('List Level 1', 'ListLevel1', dict(line=1.5, jc='both', left=90, hanging=18), {}),
    ('List Level 2', 'ListLevel2', dict(line=1.5, jc='both', left=108, hanging=18), {}),
    ('Figure', 'Figure', dict(before=24, after=12, jc='center', keep_next=True), {}),
    ('Figure Caption', 'FigureCaption', dict(after=30, jc='center', keep_lines=True), {}),
    ('Table Caption', 'TableCaption', dict(before=24, after=12, keep_next=True, keep_lines=True), {}),
    ('Table Text', 'TableText', dict(before=2, after=2), dict(size=11)),
    ('Reference Entry', 'ReferenceEntry', dict(after=12, line=1.5, left=28, hanging=28), {}),
    ('Code', 'Code', dict(left=24, hanging=24), dict(size=8, font='Courier New')),
    # Contents: level 1 = chapters and back matter, 2 = sections, 3 = sub-sections,
    # 8 = lists of tables and figures, 9 = front matter.
    ('toc 1', 'TOC1', dict(before=18, line=1.5, right=30, tabs=_PAGE_TAB), dict(bold=True)),
    ('toc 2', 'TOC2', dict(line=1.5, left=32.2, hanging=18, right=30, tabs=_PAGE_TAB), {}),
    ('toc 3', 'TOC3', dict(line=1.5, left=58, hanging=26, right=30, tabs=_PAGE_TAB), {}),
    ('toc 8', 'TOC8', dict(line=1.5, left=60, hanging=60, right=30, tabs=_PAGE_TAB), {}),
    ('toc 9', 'TOC9', dict(line=1.5, right=30, tabs=_PAGE_TAB), dict(bold=True)),
    ('header', 'Header', dict(jc='right'), {}),
    ('footer', 'Footer', dict(jc='center'), {}),
]
_BUILTIN = {'Normal', 'heading 1', 'heading 2', 'heading 3', 'heading 4',
            'toc 1', 'toc 2', 'toc 3', 'toc 8', 'toc 9', 'header', 'footer'}
_NEXT = {'ChapterLabel': 'Heading1', 'Heading1': 'ReportBody', 'Heading2': 'ReportBody',
         'Heading3': 'ReportBody', 'Heading4': 'ReportBody', 'FrontTitle': 'ReportBody',
         'Figure': 'FigureCaption', 'FigureCaption': 'ReportBody'}
_UI_NAME = {'heading 1': 'Heading 1', 'heading 2': 'Heading 2', 'heading 3': 'Heading 3',
            'heading 4': 'Heading 4'}

# Space before and after each style (pt), used to keep gaps between elements even.
SPACING = {_UI_NAME.get(name, name): (p.get('before', 0), p.get('after', 0))
           for name, _id, p, _r in STYLE_DEFS}


def ensure_styles(doc):
    """Defines (or redefines) the report's styles in the document. Safe to run again."""
    styles = doc.styles.element
    defaults = parse_xml(
        f'<w:docDefaults {NS}><w:rPrDefault><w:rPr>'
        f'<w:rFonts w:ascii="{FONT}" w:hAnsi="{FONT}" w:eastAsia="{FONT}" w:cs="{FONT}"/>'
        '<w:sz w:val="24"/><w:szCs w:val="24"/>'
        '<w:lang w:val="en-US" w:eastAsia="en-US" w:bidi="th-TH"/>'
        '</w:rPr></w:rPrDefault><w:pPrDefault><w:pPr>'
        '<w:spacing w:after="0" w:line="240" w:lineRule="auto"/>'
        '</w:pPr></w:pPrDefault></w:docDefaults>')
    old = styles.find(qn('w:docDefaults'))
    if old is not None:
        styles.replace(old, defaults)
    else:
        styles.insert(0, defaults)

    for name, style_id, p, r in STYLE_DEFS:
        for existing in styles.findall(qn('w:style')):
            if existing.get(qn('w:styleId')) == style_id:
                styles.remove(existing)
        attrs = 'w:type="paragraph"'
        if style_id == 'Normal':
            attrs += ' w:default="1"'
        elif name not in _BUILTIN:
            attrs += ' w:customStyle="1"'
        xml = f'<w:style {NS} {attrs} w:styleId="{style_id}"><w:name w:val="{name}"/>'
        if style_id != 'Normal':
            xml += '<w:basedOn w:val="Normal"/>'
        if style_id in _NEXT:
            xml += f'<w:next w:val="{_NEXT[style_id]}"/>'
        xml += '<w:qFormat/>'
        if style_id == 'Normal':
            xml += f'<w:rPr>{_rpr(**r)}</w:rPr>'
        else:
            xml += f'<w:pPr>{_ppr(**p)}</w:pPr><w:rPr>{_rpr(**r)}</w:rPr>'
        styles.append(parse_xml(xml + '</w:style>'))

    for setting in doc.settings.element.iter(qn('w:compatSetting')):
        if setting.get(qn('w:name')) == 'compatibilityMode':
            setting.set(qn('w:val'), '15')      # current Word layout rules, no "Compatibility Mode"


# ---------------------------------------------------------------- fields, headers, sections

def field_xml(code, result=''):
    """Runs of a Word field, for use inside a <w:p>. `result=None` makes a field with no result."""
    x = ('<w:r><w:fldChar w:fldCharType="begin"/></w:r>'
         f'<w:r><w:instrText xml:space="preserve"> {code} </w:instrText></w:r>')
    if result is not None:
        x += ('<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
              f'<w:r><w:t xml:space="preserve">{result}</w:t></w:r>')
    return x + '<w:r><w:fldChar w:fldCharType="end"/></w:r>'


def add_field(paragraph, code, result=''):
    for run in parse_xml(f'<w:p {NS}>{field_xml(code, result)}</w:p>'):
        paragraph._p.append(run)


def add_bookmark(paragraph, name, number):
    """Bookmarks a whole paragraph, so a PAGEREF field can show its page."""
    p = paragraph._p
    start = parse_xml(f'<w:bookmarkStart {NS} w:id="{number}" w:name="{name}"/>')
    properties = p.find(qn('w:pPr'))
    if properties is not None:
        properties.addnext(start)
    else:
        p.insert(0, start)
    p.append(parse_xml(f'<w:bookmarkEnd {NS} w:id="{number}"/>'))


def _new_part(doc, kind, inner):
    part, rel_id = doc.part.add_header_part() if kind == 'header' else doc.part.add_footer_part()
    element = part.element
    for child in list(element):
        element.remove(child)
    style = 'Header' if kind == 'header' else 'Footer'
    element.append(parse_xml(f'<w:p {NS}><w:pPr><w:pStyle w:val="{style}"/></w:pPr>{inner}</w:p>'))
    return rel_id


def page_number_part(doc, kind, before='', after=''):
    """A header or footer that shows the page number. Returns its relationship id."""
    def text(t):
        return f'<w:r><w:t>{t}</w:t></w:r>' if t else ''
    return _new_part(doc, kind, text(before) + field_xml('PAGE', '1') + text(after))


# Word fields that build the contents lists. Built-in heading styles are picked by
# outline level (\o), because their names change with Word's display language.
TOC_MAIN = r'TOC \h \z \o "2-3" \t "Back Title,1" \f C'
TOC_TABLES = r'TOC \h \z \t "Table Caption,8"'
TOC_FIGURES = r'TOC \h \z \t "Figure Caption,8"'


def empty_part(doc, kind):
    return _new_part(doc, kind, '')


def section_xml(top, bottom=72, left=108, right=72, header=72, footer=35.3, refs=(),
                first_page_differs=False, number_start=None, number_format=None, valign=None):
    """Section properties. `refs` lists (kind, 'default' | 'first', relationship id)."""
    x = f'<w:sectPr {NS}>'
    for kind, which, rel_id in refs:
        x += f'<w:{kind}Reference w:type="{which}" r:id="{rel_id}"/>'
    x += '<w:type w:val="nextPage"/>'
    x += f'<w:pgSz w:w="{PAGE_W}" w:h="{PAGE_H}"/>'
    x += (f'<w:pgMar w:top="{tw(top)}" w:right="{tw(right)}" w:bottom="{tw(bottom)}" '
          f'w:left="{tw(left)}" w:header="{tw(header)}" w:footer="{tw(footer)}" w:gutter="0"/>')
    if number_start is not None or number_format:
        x += '<w:pgNumType'
        if number_format:
            x += f' w:fmt="{number_format}"'
        if number_start is not None:
            x += f' w:start="{number_start}"'
        x += '/>'
    x += '<w:cols w:space="720"/>'
    if valign:
        x += f'<w:vAlign w:val="{valign}"/>'
    if first_page_differs:
        x += '<w:titlePg/>'
    return x + '<w:docGrid w:linePitch="360"/></w:sectPr>'


def end_section(doc, xml):
    """Ends the current section after the last paragraph in the document."""
    body = doc.element.body
    last = body[-2]
    if last.tag != qn('w:p'):                   # a section break needs a paragraph to sit in
        last = doc.add_paragraph()._p
    last.get_or_add_pPr().append(parse_xml(xml))


def set_last_section(doc, xml):
    body = doc.element.body
    body.replace(body[-1], parse_xml(xml))


# ---------------------------------------------------------------- text

_MARKUP = re.compile(r'(\*\*.+?\*\*|\[\[.+?\]\]|\*.+?\*)')


def add_text(paragraph, text, bold=None, italic=None, size=None):
    """Adds text with light markup: **bold**, *italic*, [[still to do]] (yellow)."""
    for part in _MARKUP.split(text):
        if not part:
            continue
        run_bold, run_italic, pending = bold, italic, False
        if part.startswith('**'):
            part, run_bold = part[2:-2], True
        elif part.startswith('[['):
            part, pending = '[' + part[2:-2] + ']', True
        elif part.startswith('*'):
            part, run_italic = part[1:-1], True
        run = paragraph.add_run(part)
        if run_bold is not None:
            run.bold = run_bold
        if run_italic is not None:
            run.italic = run_italic
        if size:
            run.font.size = Pt(size)
        if pending:
            run.font.highlight_color = WD_COLOR_INDEX.YELLOW


class Builder:
    """Appends report elements to the end of a document.

    Word adds a paragraph's space-before to the previous paragraph's
    space-after. The builder trims the space-before so the gap between two
    elements is the larger of the two instead, which matches the template.
    """

    def __init__(self, doc, chapter=None):
        self.doc = doc
        self.chapter = chapter
        self.figures = 0
        self.tables = 0
        self._prev_after = 0.0
        self._min_gap = 0.0

    # -- paragraphs

    def par(self, style, text='', before=None, after=None, **fmt):
        """A paragraph in the given style. `before`/`after` override the style's spacing (pt)."""
        paragraph = self.doc.add_paragraph(style=style)
        style_before, style_after = SPACING.get(style, (0, 0))
        wanted = max(self._prev_after, self._min_gap,
                     style_before if before is None else before)
        actual = wanted - self._prev_after
        if abs(actual - style_before) > 0.01:
            paragraph.paragraph_format.space_before = Pt(actual)
        if after is not None:
            paragraph.paragraph_format.space_after = Pt(after)
        self._prev_after = style_after if after is None else after
        self._min_gap = 0.0
        if text:
            add_text(paragraph, text, **fmt)
        return paragraph

    def gap(self, points):
        """Asks for at least this much space before the next element."""
        self._min_gap = max(self._min_gap, points)

    def chapter_title(self, title):
        self.par('Chapter Label', f'CHAPTER {self.chapter}')
        heading = self.par('Heading 1', title)
        # Contents entry, so the table of contents shows "1  INTRODUCTION". The field
        # prints nothing. It must not be hidden text: Word then leaves it out.
        add_field(heading, f'TC "{self.chapter}  {title}" \\f C \\l "1"', result=None)
        self.gap(GAP)
        return heading

    def h2(self, number, title):
        return self.par('Heading 2', f'{number}  {title}')

    def h3(self, number, title):
        return self.par('Heading 3', f'{number}  {title}')

    def h4(self, number, title):
        return self.par('Heading 4', f'{number}  {title}')

    def p(self, text, indent=True, **kw):
        return self.par('Report Body' if indent else 'Report Body No Indent', text, **kw)

    def items(self, entries, level=1, marker='-'):
        """A list. `marker` is '-' for bullets, or a pattern such as '{n})' for numbers."""
        result = []
        for n, entry in enumerate(entries, 1):
            paragraph = self.par(f'List Level {level}')
            paragraph.add_run(marker.format(n=n) + '\t')
            add_text(paragraph, entry)
            result.append(paragraph)
        return result

    def todo(self, text):
        return self.par('Report Body', f'[[{text}]]')

    def equation(self, parts, number):
        """A centred equation with its number at the right margin.

        parts: (text, kind) pairs; kind is 'i' italic, 'n' upright, 'sub' subscript.
        """
        paragraph = self.par('Report Body No Indent', before=6, after=6)
        paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
        stops = paragraph.paragraph_format.tab_stops
        stops.add_tab_stop(Pt(TEXT_W / 2), WD_TAB_ALIGNMENT.CENTER)
        stops.add_tab_stop(Pt(TEXT_W), WD_TAB_ALIGNMENT.RIGHT)
        paragraph.add_run('\t')
        for text, kind in parts:
            run = paragraph.add_run(text)
            run.italic = kind in ('i', 'sub')
            run.font.subscript = kind == 'sub'
        paragraph.add_run(f'\t({number})')
        return paragraph

    # -- figures and tables

    def figure(self, path, caption, width=TEXT_W):
        self.figures += 1
        self.par('Figure').add_run().add_picture(path, width=Pt(width))
        label = f'Figure {self.chapter}.{self.figures}'
        paragraph = self.par('Figure Caption', f'**{label}**  {caption}')
        return label, paragraph

    def table(self, caption, rows, widths, header_rows=1, align=None, spans=(), shade=None,
              padding=5.4, size=None, keep_together=True):
        """A bordered table with its caption above.

        rows:   lists of cell text (markup allowed); cells hidden by a span may be ''
        widths: column widths in pt
        align:  'left' | 'center' per column, for the rows below the header
        spans:  (first row, first column, last row, last column) cells to merge
        shade:  {(row, column): 'RRGGBB'} cell background colours
        keep_together: keep the whole table on one page (turn off for long tables)
        """
        self.tables += 1
        label = f'Table {self.chapter}.{self.tables}'
        self.par('Table Caption', f'**{label}**  {caption}')
        table = self.doc.add_table(rows=len(rows), cols=len(widths))
        table.style = 'Table Grid'
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        properties = table._tbl.tblPr
        properties.append(parse_xml(
            f'<w:tblCellMar {NS}><w:left w:w="{tw(padding)}" w:type="dxa"/>'
            f'<w:right w:w="{tw(padding)}" w:type="dxa"/></w:tblCellMar>'))
        for column, width in zip(table._tbl.tblGrid.findall(qn('w:gridCol')), widths):
            column.set(qn('w:w'), tw(width))
        for r, row in enumerate(rows):
            row_properties = table.rows[r]._tr.get_or_add_trPr()
            row_properties.append(parse_xml(f'<w:cantSplit {NS}/>'))
            if r < header_rows:
                row_properties.append(parse_xml(f'<w:tblHeader {NS}/>'))
            for c, text in enumerate(row):
                cell = table.cell(r, c)
                cell.width = Pt(widths[c])
                cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                paragraph = cell.paragraphs[0]
                paragraph.style = 'Table Text'
                if keep_together and r < len(rows) - 1:
                    paragraph.paragraph_format.keep_with_next = True
                header = r < header_rows
                if header or (align and align[c] == 'center'):
                    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                if text:
                    add_text(paragraph, text, bold=True if header else None, size=size)
                if shade and (r, c) in shade:
                    cell._tc.get_or_add_tcPr().append(parse_xml(
                        f'<w:shd {NS} w:val="clear" w:color="auto" w:fill="{shade[(r, c)]}"/>'))
        for r1, c1, r2, c2 in spans:
            table.cell(r1, c1).merge(table.cell(r2, c2))
        self._prev_after = 0.0
        self.gap(24)
        return label, table


# ---------------------------------------------------------------- replacing part of a document

def _style_id(paragraph_element):
    properties = paragraph_element.find(qn('w:pPr'))
    style = properties.find(qn('w:pStyle')) if properties is not None else None
    return style.get(qn('w:val')) if style is not None else None


def _text(element):
    return ''.join(t.text or '' for t in element.iter(qn('w:t')))


def _section_break(element):
    properties = element.find(qn('w:pPr')) if element.tag == qn('w:p') else None
    return properties.find(qn('w:sectPr')) if properties is not None else None


def find_block(doc, style_id, text):
    """Returns (first, last) body indexes: from the paragraph with this style and text
    to the section break that follows it."""
    body = doc.element.body
    for start, element in enumerate(body):
        if (element.tag == qn('w:p') and _style_id(element) == style_id
                and _text(element).strip() == text):
            for end in range(start, len(body)):
                if _section_break(body[end]) is not None:
                    return start, end
            raise ValueError(f'"{text}" has no section break after it')
    raise ValueError(f'"{text}" not found')


def find_chapter(doc, number):
    return find_block(doc, 'ChapterLabel', f'CHAPTER {number}')


def block_text(doc, start, end):
    """Text of the body elements start..end, one paragraph per line."""
    lines = []
    for element in doc.element.body[start:end + 1]:
        for paragraph in element.iter(qn('w:p')):
            lines.append(_text(paragraph))
    return '\n'.join(lines)


def replace_block(doc, start, end, build):
    """Replaces body elements start..end with what `build(doc)` appends.

    The section break that ended the old block is kept and moved onto the
    last new paragraph, so page setup, headers and numbering stay as they were.
    """
    body = doc.element.body
    old = list(body[start:end + 1])
    section = copy.deepcopy(_section_break(old[-1]))
    following = body[end + 1]
    for element in old:
        body.remove(element)
    first_new = len(body) - 1                   # new elements land just before the final sectPr
    build(doc)
    new = list(body[first_new:len(body) - 1])
    if not new:
        raise ValueError('the replacement is empty')
    if new[-1].tag != qn('w:p'):
        new.append(doc.add_paragraph()._p)
    for element in new:
        following.addprevious(element)
    new[-1].get_or_add_pPr().append(section)
