"""Build the illustrated learning-progress report; render before delivery."""
from pathlib import Path
import re
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE
from build_reports import setup, add_table

HERE = Path(__file__).resolve().parent
SOURCE = HERE / 'learning-progress-2026-12-01.md'
OUTPUT = HERE / '课程设计学习进度报告_2026-12-01_图文版.docx'


def add_progress_table(doc, lines):
    add_table(doc, lines)
    table = doc.tables[-1]
    count = len(table.columns)
    widths = [3.0, 8.0, 5.2] if count == 3 else [16.2 / count] * count
    for col, width in zip(table.columns, widths):
        col.width = Cm(width)
    for row in table.rows:
        for cell, width in zip(row.cells, widths):
            cell.width = Cm(width)


def add_link(doc, label, url):
    p = doc.add_paragraph()
    link = OxmlElement('w:hyperlink')
    link.set(qn('r:id'), p.part.relate_to(url, RELATIONSHIP_TYPE.HYPERLINK, is_external=True))
    run = OxmlElement('w:r')
    props = OxmlElement('w:rPr')
    color = OxmlElement('w:color')
    color.set(qn('w:val'), '24557B')
    props.append(color)
    run.append(props)
    text = OxmlElement('w:t')
    text.text = label
    run.append(text)
    link.append(run)
    p._p.append(link)


def build():
    doc = setup()
    normal = doc.styles['Normal']
    normal.font.size = Pt(11)
    normal.paragraph_format.line_spacing = 1.18
    normal.paragraph_format.space_after = Pt(6)
    doc.styles['Title'].font.size = Pt(20)
    doc.styles['Caption'].font.color.rgb = RGBColor(70, 70, 70)
    doc.core_properties.title = '计算机组成原理课程设计学习进度报告'
    doc.core_properties.subject = '环境准备 半加器与sCPU学习记录'
    lines = SOURCE.read_text(encoding='utf-8').splitlines()
    index = 0
    page_before = False
    while index < len(lines):
        line = lines[index].strip()
        index += 1
        if not line:
            continue
        if line == '<!-- pagebreak -->':
            page_before = True
            continue
        if line.startswith('|'):
            rows = [line]
            while index < len(lines) and lines[index].strip().startswith('|'):
                rows.append(lines[index].strip())
                index += 1
            add_progress_table(doc, rows)
            continue
        image = re.fullmatch(r'!\[(.*?)\]\((.*?)\)', line)
        link = re.fullmatch(r'\[(.*?)\]\((https://.*?)\)', line)
        if image:
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.keep_with_next = True
            width = 12.2 if 'half-adder' in image[2] else 14
            shape = p.add_run().add_picture(str(HERE / image[2]), width=Cm(width))
            shape._inline.docPr.set('descr', image[1])
            continue
        if link:
            add_link(doc, link[1], link[2])
            continue
        style = 'Normal'
        if line.startswith('### '):
            line, style = line[4:], 'Heading 2'
        elif line.startswith('## '):
            line, style = line[3:], 'Heading 1'
        elif line.startswith('# '):
            line, style = line[2:], 'Title'
        elif re.match(r'^图 \d ', line):
            style = 'Caption'
        p = doc.add_paragraph(line, style)
        if style == 'Caption':
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if page_before:
            p.paragraph_format.page_break_before = True
            page_before = False
    doc.save(OUTPUT)
    print(OUTPUT)


if __name__ == '__main__':
    build()
