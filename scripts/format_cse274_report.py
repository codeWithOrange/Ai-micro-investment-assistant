from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


SOURCE = Path(r"C:\Users\varun\Downloads\cse274_screenshots\AI_MicroInvestment_Assistant_CSE274_Applied_ML_Project_Report_Expanded.docx")
PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT = PROJECT_ROOT / "AI_MicroInvestment_Assistant_CSE274_Applied_ML_Project_Report_Formatted.docx"


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_font(run, size: int = 12, bold: bool = False, color: str | None = None) -> None:
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    run.font.size = Pt(size)
    run.bold = bold
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def add_page_number(paragraph) -> None:
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)


def insert_page_break_before(paragraph) -> None:
    previous = paragraph._p.getprevious()
    if previous is not None and previous.xpath(".//w:br[@w:type='page']"):
        return
    new_p = OxmlElement("w:p")
    r = OxmlElement("w:r")
    br = OxmlElement("w:br")
    br.set(qn("w:type"), "page")
    r.append(br)
    new_p.append(r)
    paragraph._p.addprevious(new_p)


def style_document(doc: Document) -> None:
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1.15)
    section.right_margin = Inches(1.0)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    h1 = doc.styles["Heading 1"]
    h1.font.name = "Times New Roman"
    h1.font.size = Pt(14)
    h1.font.bold = True
    h1.font.color.rgb = RGBColor.from_string("1F4E79")
    h1.paragraph_format.space_before = Pt(12)
    h1.paragraph_format.space_after = Pt(8)
    h1.paragraph_format.line_spacing = 1

    h2 = doc.styles["Heading 2"]
    h2.font.name = "Times New Roman"
    h2.font.size = Pt(12)
    h2.font.bold = True
    h2.font.color.rgb = RGBColor.from_string("244062")
    h2.paragraph_format.space_before = Pt(8)
    h2.paragraph_format.space_after = Pt(4)

    for section in doc.sections:
        header = section.header.paragraphs[0]
        header.text = "AI Micro-Investment Assistant | CSE274 Applied Machine Learning"
        header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        for run in header.runs:
            set_font(run, 9, False, "64748B")

        footer = section.footer.paragraphs[0]
        footer.text = ""
        add_page_number(footer)
        for run in footer.runs:
            set_font(run, 10)


def style_title_page(doc: Document) -> None:
    # First non-empty paragraph is the title block in the source report.
    for paragraph in doc.paragraphs:
        if paragraph.text.strip():
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            lines = [line.strip() for line in paragraph.text.splitlines() if line.strip()]
            paragraph.text = ""
            for idx, line in enumerate(lines):
                run = paragraph.add_run(line)
                if idx == 0:
                    set_font(run, 20, True, "1F4E79")
                elif "AI Micro-Investment" in line:
                    set_font(run, 16, True, "0F766E")
                elif line.startswith("Course:"):
                    set_font(run, 13, True, "111827")
                else:
                    set_font(run, 12, False, "111827")
                if idx != len(lines) - 1:
                    run.add_break()
            paragraph.paragraph_format.line_spacing = 1.35
            paragraph.paragraph_format.space_after = Pt(18)
            break


def style_paragraphs(doc: Document) -> None:
    first_heading_seen = False
    for paragraph in doc.paragraphs:
        text = paragraph.text.strip()
        if not text:
            continue

        if paragraph.style.name == "Heading 1":
            if first_heading_seen:
                insert_page_break_before(paragraph)
            first_heading_seen = True
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
            for run in paragraph.runs:
                set_font(run, 14, True, "1F4E79")
            paragraph.paragraph_format.keep_with_next = True
            continue

        if paragraph.style.name == "Heading 2":
            for run in paragraph.runs:
                set_font(run, 12, True, "244062")
            paragraph.paragraph_format.keep_with_next = True
            continue

        is_caption = text.startswith("Table ") or text.startswith("Figure ")
        if is_caption:
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.line_spacing = 1
            paragraph.paragraph_format.space_before = Pt(8)
            paragraph.paragraph_format.space_after = Pt(4)
            for run in paragraph.runs:
                set_font(run, 10, True, "334155")
            continue

        if paragraph.style.name.startswith("List"):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
            paragraph.paragraph_format.left_indent = Inches(0.25)
            paragraph.paragraph_format.line_spacing = 1.35
        else:
            paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            paragraph.paragraph_format.first_line_indent = Inches(0.25)
            paragraph.paragraph_format.line_spacing = 1.5

        for run in paragraph.runs:
            set_font(run, 12)


def style_tables(doc: Document) -> None:
    for table in doc.tables:
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = True
        for row_idx, row in enumerate(table.rows):
            for cell in row.cells:
                cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                for paragraph in cell.paragraphs:
                    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    paragraph.paragraph_format.line_spacing = 1.15
                    paragraph.paragraph_format.space_after = Pt(2)
                    for run in paragraph.runs:
                        set_font(run, 10.5, row_idx == 0)
                if row_idx == 0:
                    set_cell_shading(cell, "D9EAF7")


def add_small_toc_note(doc: Document) -> None:
    # Add a clean contents page after the title page without trying to fake page numbers.
    first_heading = next((p for p in doc.paragraphs if p.style.name == "Heading 1"), None)
    if first_heading is None:
        return

    toc_p = OxmlElement("w:p")
    r = OxmlElement("w:r")
    br = OxmlElement("w:br")
    br.set(qn("w:type"), "page")
    r.append(br)
    toc_p.append(r)

    title_p = OxmlElement("w:p")
    title_r = OxmlElement("w:r")
    title_t = OxmlElement("w:t")
    title_t.text = "Table of Contents"
    title_r.append(title_t)
    title_p.append(title_r)

    items = [
        "2. Abstract",
        "3. Introduction",
        "4. Problem Statement",
        "5. Dataset Description",
        "6. Data Preprocessing",
        "7. Feature Engineering & Dimensionality",
        "8. Methodology",
        "9. Implementation Details",
        "10. Model Evaluation",
        "11. Results & Visualization",
        "12. Hyperparameter Tuning",
        "13. Interpretation & Insights",
        "14. Conclusion",
        "15. Appendix",
        "16. References",
    ]
    first_heading._p.addprevious(toc_p)
    first_heading._p.addprevious(title_p)
    for item in reversed(items):
        p = OxmlElement("w:p")
        r = OxmlElement("w:r")
        t = OxmlElement("w:t")
        t.text = item
        r.append(t)
        p.append(r)
        first_heading._p.addprevious(p)


def format_report() -> None:
    doc = Document(SOURCE)
    style_document(doc)
    style_title_page(doc)
    add_small_toc_note(doc)
    style_paragraphs(doc)
    style_tables(doc)
    doc.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    format_report()
