"""Builds the final report document from the files in content/.

  python build_report.py base --force   create the whole document again (replaces the file)
  python build_report.py ch 1           (re)build one chapter in place, leaving the rest alone
  python build_report.py refs           (re)build the reference list from content/refs.py
  python build_report.py check          list the chapters edited in Word since they were built

Add --out FILE to any command to work on another file instead of the report.

After building, run finish.ps1: Word updates the contents lists and page
numbers, and a PDF preview is saved in preview/.
"""

import difflib
import importlib
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt

from reportlib import (Builder, add_text, block_text, empty_part, end_section, ensure_styles,
                       find_block, find_chapter, page_number_part, replace_block, section_xml,
                       set_last_section)

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'content'))
import front  # noqa: E402  (content/front.py)
import refs  # noqa: E402  (content/refs.py)
import appendix  # noqa: E402  (content/appendix.py)

REPORT = HERE.parent / 'documents' / 'Final_Report.docx'
STATE = HERE / '.state'
CHAPTERS = {1: 'INTRODUCTION', 2: 'LITERATURE REVIEW', 3: 'ANALYSIS AND DESIGN',
            4: 'EXPERIMENT AND RESULTS', 5: 'CONCLUSION AND DISCUSSION'}

PRELIM = dict(top=144, footer=57.6)      # front pages: text starts 2" from the top
BODY = dict(top=108, header=72)          # chapters: 1.5", with the page number 1" from the top


def chapter_content(number):
    """The build function of content/chN.py, or None if that chapter is not written yet."""
    if (HERE / 'content' / f'ch{number}.py').exists():
        return importlib.import_module(f'ch{number}').build
    return None


def build_chapter(doc, number):
    builder = Builder(doc, chapter=number)
    build = chapter_content(number)
    if build:
        build(builder)
    else:
        builder.chapter_title(CHAPTERS[number])
        builder.todo('This chapter will be written in a later step.')


def curriculum_vitae(b):
    b.par('Page Title', 'CURRICULUM VITAE')
    rows = [('NAME', f'Mr. {front.AUTHOR}', 24, 0),
            ('DATE OF BIRTH', '[[Your date of birth]]', 18, 18),
            ('ADDRESS', '[[Your address]]', 0, 0),
            ('EDUCATIONAL BACKGROUND', '', 18, 0),
            ('', '[[High school: programme, school name and year]]', 0, 0)]
    for label, value, before, after in rows:
        paragraph = b.par('Normal', before=before, after=after)
        paragraph.paragraph_format.line_spacing = 1.5
        paragraph.paragraph_format.left_indent = Pt(198)
        paragraph.paragraph_format.first_line_indent = Pt(-198)
        paragraph.paragraph_format.tab_stops.add_tab_stop(Pt(198))
        if label:
            paragraph.add_run(label).bold = True
        if value:
            paragraph.add_run('\t')
            add_text(paragraph, value)


def build_base():
    doc = Document()
    ensure_styles(doc)
    body = doc.element.body
    for element in list(body)[:-1]:
        body.remove(element)
    doc.core_properties.title = front.TITLE
    doc.core_properties.author = front.AUTHOR

    # Cover, then title page and approval page: counted as (1) and (2), numbers not printed.
    front.cover(Builder(doc), HERE / 'assets' / 'mfu_logo.png')
    end_section(doc, section_xml(144, bottom=108))
    b = Builder(doc)
    front.title_page(b)
    front.approval_page(b)
    end_section(doc, section_xml(144, bottom=108, footer=57.6, number_start=1))

    # Front pages numbered (3), (4), ... at the bottom.
    bracketed = page_number_part(doc, 'footer', '(', ')')
    front.acknowledgements(Builder(doc))
    end_section(doc, section_xml(**PRELIM, refs=[('footer', 'default', bracketed)]))
    front.abstract(Builder(doc))
    end_section(doc, section_xml(**PRELIM))
    front.contents(Builder(doc))
    end_section(doc, section_xml(**PRELIM))

    # Chapters: page number top right, none on the first page of a chapter.
    numbering = [('header', 'default', page_number_part(doc, 'header')),
                 ('header', 'first', empty_part(doc, 'header')),
                 ('footer', 'default', empty_part(doc, 'footer')),
                 ('footer', 'first', empty_part(doc, 'footer'))]
    for number in CHAPTERS:
        build_chapter(doc, number)
        first = number == 1
        end_section(doc, section_xml(**BODY, refs=numbering if first else (), first_page_differs=True,
                                     number_start=1 if first else None))

    # Back matter: a divider page with the title in the middle, then the content.
    divider = section_xml(**BODY, first_page_differs=True, valign='center')
    Builder(doc).par('Back Title', 'REFERENCES')
    end_section(doc, divider)
    refs.build(Builder(doc))
    end_section(doc, section_xml(**BODY))

    Builder(doc).par('Back Title', 'APPENDICES')
    end_section(doc, divider)
    appendix.build(Builder(doc))
    end_section(doc, section_xml(**BODY))

    Builder(doc).par('Back Title', 'CURRICULUM VITAE')
    end_section(doc, divider)
    curriculum_vitae(Builder(doc))
    set_last_section(doc, section_xml(**BODY))
    return doc


def snapshot(doc, number):
    STATE.mkdir(exist_ok=True)
    start, end = find_chapter(doc, number)
    (STATE / f'ch{number}.txt').write_text(block_text(doc, start, end), encoding='utf-8')


def edited_in_word(doc, number):
    """Lines of difference between a chapter in the document and how it was last built."""
    saved = STATE / f'ch{number}.txt'
    if not saved.exists():
        return []
    start, end = find_chapter(doc, number)
    return [line for line in difflib.unified_diff(
        saved.read_text(encoding='utf-8').splitlines(), block_text(doc, start, end).splitlines(),
        'as built', 'in the document now', lineterm='', n=0)]


def main(args):
    global REPORT
    force = '--force' in args
    args = [a for a in args if a != '--force']
    if '--out' in args:                 # build somewhere else, to try things out
        at = args.index('--out')
        REPORT = Path(args[at + 1]).resolve()
        del args[at:at + 2]
    command = args[0] if args else ''

    if command == 'base':
        if REPORT.exists() and not force:
            sys.exit(f'{REPORT.name} exists. Rebuilding everything discards changes made in Word. '
                     'Add --force to do it.')
        doc = build_base()
        doc.save(str(REPORT))
        for number in CHAPTERS:
            snapshot(doc, number)
        print(f'built {REPORT.name}')

    elif command == 'ch':
        number = int(args[1])
        doc = Document(str(REPORT))
        diff = edited_in_word(doc, number)
        if diff and not force:
            print('\n'.join(diff))
            sys.exit(f'\nChapter {number} was edited in Word after it was built (see above). '
                     f'Copy those edits into content/ch{number}.py first, or add --force to '
                     'overwrite them.')
        ensure_styles(doc)
        start, end = find_chapter(doc, number)
        replace_block(doc, start, end, lambda d: build_chapter(d, number))
        doc.save(str(REPORT))
        snapshot(doc, number)
        print(f'rebuilt chapter {number}')

    elif command == 'refs':
        doc = Document(str(REPORT))
        ensure_styles(doc)
        start, end = find_block(doc, 'PageTitle', 'REFERENCES')
        replace_block(doc, start, end, lambda d: refs.build(Builder(d)))
        doc.save(str(REPORT))
        print('rebuilt the reference list')

    elif command == 'check':
        doc = Document(str(REPORT))
        for number in CHAPTERS:
            diff = edited_in_word(doc, number)
            print(f'chapter {number}:', 'edited in Word' if diff else 'as built')
            for line in diff:
                print('   ', line)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])
