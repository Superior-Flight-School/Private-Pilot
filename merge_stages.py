"""
merge_stages.py
───────────────
Merges the Superior Flight School Private Pilot PDFs into three
stage-level PDFs, one per stage, with:

  • A cover / Table of Contents page at the front of each merged PDF
  • A clearly labelled separator page before each lesson
  • PDF bookmarks (outline) pointing to the start of each lesson

This structure lets an AI (or a human) reference specific lessons by
name, e.g.  "From Lesson 2 – Airplane Systems, quiz me on …"

Usage:
    python3 merge_stages.py

Output files are written to:
    /sessions/focused-eloquent-davinci/mnt/Private_Pilot/
        Stage 1 - Combined.pdf
        Stage 2 - Combined.pdf
        Stage 3 - Combined.pdf
"""

import io
import os
from pypdf import PdfWriter, PdfReader
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT

# ── Configuration ─────────────────────────────────────────────────────────────

BASE_DIR  = "/sessions/focused-eloquent-davinci/mnt/Private_Pilot"
OUT_DIR   = BASE_DIR          # write outputs alongside the source folders

NAVY   = colors.HexColor("#1B3A6B")
GOLD   = colors.HexColor("#C5A028")
WHITE  = colors.white
LGREY  = colors.HexColor("#F2F4F7")

STAGES = [
    {
        "stage_num": 1,
        "title":     "Stage 1 – Fundamentals of Flight",
        "subtitle":  "Lessons 1 through 7 | Ground Lessons 1, 2, 2x, 3, 4, 4x, 5",
        "lessons": [
            {
                "filename": "PP L1GL1 - Discovering Aviation.pdf",
                "lesson_num": "L1",
                "gl_num":     "GL1",
                "title":      "Discovering Aviation",
            },
            {
                "filename": "PP L2GL2 - Airplane Systems.pdf",
                "lesson_num": "L2",
                "gl_num":     "GL2",
                "title":      "Airplane Systems",
            },
            {
                "filename": "PP L3GL2x - Airplane Systems - Flight Instruments.pdf",
                "lesson_num": "L3",
                "gl_num":     "GL2x",
                "title":      "Airplane Systems – Flight Instruments",
            },
            {
                "filename": "PP L4GL3 - Aerodynamic Principles.pdf",
                "lesson_num": "L4",
                "gl_num":     "GL3",
                "title":      "Aerodynamic Principles",
            },
            {
                "filename": "PP L5 GL4 The Flight Environment.pdf",
                "lesson_num": "L5",
                "gl_num":     "GL4",
                "title":      "The Flight Environment",
            },
            {
                "filename": "PP L6GL4x - The Flight Environment - Airspace.pdf",
                "lesson_num": "L6",
                "gl_num":     "GL4x",
                "title":      "The Flight Environment – Airspace",
            },
            {
                "filename": "PP L7 GL5 Communications and Flight Information.pdf",
                "lesson_num": "L7",
                "gl_num":     "GL5",
                "title":      "Communications and Flight Information",
            },
        ],
    },
    {
        "stage_num": 2,
        "title":     "Stage 2 – Weather and Regulations",
        "subtitle":  "Lessons 9, 11, 16 | Ground Lessons 7, 8, 9",
        "lessons": [
            {
                "filename": "PP L9 GL7 Meteorology for Pilots.pdf",
                "lesson_num": "L9",
                "gl_num":     "GL7",
                "title":      "Meteorology for Pilots",
            },
            {
                "filename": "PP L11 GL8 FARs.pdf",
                "lesson_num": "L11",
                "gl_num":     "GL8",
                "title":      "Federal Aviation Regulations (FARs)",
            },
            {
                "filename": "PP L16 GL9 - Interpreting Weather Data.pdf",
                "lesson_num": "L16",
                "gl_num":     "GL9",
                "title":      "Interpreting Weather Data",
            },
        ],
    },
    {
        "stage_num": 3,
        "title":     "Stage 3 – Performance, Navigation & Cross-Country",
        "subtitle":  "Lessons 14, 14x, 15, 16, 17, 18 | Ground Lessons 11, 11x, 12, 13, 14, 14x",
        "lessons": [
            {
                "filename": "PP L14 GL11 - Airplane Performance.pdf",
                "lesson_num": "L14",
                "gl_num":     "GL11",
                "title":      "Airplane Performance",
            },
            {
                "filename": "PP L14 GL11x - Airplane Performance - Weight and Balance.pdf",
                "lesson_num": "L14x",
                "gl_num":     "GL11x",
                "title":      "Airplane Performance – Weight and Balance",
            },
            {
                "filename": "PP L15 GL12 Navigation.pdf",
                "lesson_num": "L15",
                "gl_num":     "GL12",
                "title":      "Navigation",
            },
            {
                "filename": "PP L16 GL13 Human Factors.pdf",
                "lesson_num": "L16",
                "gl_num":     "GL13",
                "title":      "Human Factors",
            },
            {
                "filename": "PP L17 GL14 Flying Cross-Country.pdf",
                "lesson_num": "L17",
                "gl_num":     "GL14",
                "title":      "Flying Cross-Country",
            },
            {
                "filename": "PP L18 GL14x The Flight.pdf",
                "lesson_num": "L18",
                "gl_num":     "GL14x",
                "title":      "The Flight",
            },
        ],
    },
]

# ── PDF page builders (reportlab → pypdf bytes) ────────────────────────────────

def _rl_to_bytes(story, pagesize=letter):
    """Render a ReportLab story to raw PDF bytes."""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=pagesize,
        leftMargin=0.75*inch, rightMargin=0.75*inch,
        topMargin=0.75*inch, bottomMargin=0.75*inch,
    )
    doc.build(story)
    buf.seek(0)
    return buf.read()


def make_cover_page(stage_info, lessons_with_pages):
    """
    Returns the PDF bytes for a cover / TOC page.

    `lessons_with_pages` is a list of (lesson_dict, start_page_number) tuples
    where start_page_number is 1-indexed within the merged doc (cover = page 1).
    """
    styles = getSampleStyleSheet()

    SCHOOL = ParagraphStyle("school",  fontSize=10, textColor=GOLD,
                            alignment=TA_CENTER, spaceAfter=4)
    PROG   = ParagraphStyle("prog",    fontSize=9,  textColor=WHITE,
                            alignment=TA_CENTER, spaceAfter=2)
    STITLE = ParagraphStyle("stitle",  fontSize=22, textColor=WHITE,
                            alignment=TA_CENTER, spaceBefore=12, spaceAfter=6,
                            fontName="Helvetica-Bold")
    SUB    = ParagraphStyle("sub",     fontSize=11, textColor=GOLD,
                            alignment=TA_CENTER, spaceAfter=20)
    HDRTXT = ParagraphStyle("hdrtxt",  fontSize=11, textColor=NAVY,
                            fontName="Helvetica-Bold", spaceAfter=6)
    INSTRN = ParagraphStyle("instrn",  fontSize=9,  textColor=colors.HexColor("#444444"),
                            leading=14, spaceAfter=6)
    LNUM   = ParagraphStyle("lnum",    fontSize=10, textColor=NAVY,
                            fontName="Helvetica-Bold")
    LTITLE = ParagraphStyle("ltitle",  fontSize=10, textColor=colors.black)
    LPAGE  = ParagraphStyle("lpage",   fontSize=10, textColor=colors.HexColor("#555555"),
                            alignment=TA_CENTER)

    story = []

    # ── dark header band ──────────────────────────────────────────────────────
    header_data = [[
        Paragraph("SUPERIOR FLIGHT SCHOOL", SCHOOL),
    ]]
    header_table = Table(header_data, colWidths=[7*inch])
    header_table.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, -1), NAVY),
        ("TOPPADDING",   (0, 0), (-1, -1), 18),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 4),
        ("LEFTPADDING",  (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12),
    ]))
    story.append(header_table)

    # ── program line ─────────────────────────────────────────────────────────
    prog_data = [[Paragraph("FAA Part 141 · Private Pilot License", PROG)]]
    prog_table = Table(prog_data, colWidths=[7*inch])
    prog_table.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, -1), colors.HexColor("#2C5099")),
        ("TOPPADDING",   (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 6),
    ]))
    story.append(prog_table)

    # ── stage title / subtitle ────────────────────────────────────────────────
    title_data = [
        [Paragraph(stage_info["title"], STITLE)],
        [Paragraph(stage_info["subtitle"], SUB)],
    ]
    title_table = Table(title_data, colWidths=[7*inch])
    title_table.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, -1), NAVY),
        ("TOPPADDING",   (0, 0), (-1, 0), 20),
        ("BOTTOMPADDING",(0, -1), (-1, -1), 24),
    ]))
    story.append(title_table)

    story.append(Spacer(1, 20))

    # ── AI Reference instructions box ─────────────────────────────────────────
    story.append(Paragraph("AI STUDY GUIDE — HOW TO REFERENCE THIS DOCUMENT", HDRTXT))
    story.append(HRFlowable(width="100%", thickness=1.5, color=NAVY))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "This PDF combines all lesson slide decks for <b>%s</b> into a single file "
        "for use with an AI study guide. Each lesson begins with a clearly marked "
        "<b>LESSON SEPARATOR PAGE</b> that shows the lesson number, ground lesson "
        "reference, and full title — making it easy for an AI to locate and respond "
        "to questions scoped to a specific lesson." % stage_info["title"],
        INSTRN
    ))
    story.append(Paragraph(
        "You can ask the AI things like:", INSTRN
    ))
    instructions = [
        '"Quiz me on <b>Lesson 2 – Airplane Systems</b>."',
        '"Summarise the key points from <b>Ground Lesson GL3 – Aerodynamic Principles</b>."',
        '"What are the airspace classes covered in <b>L6 / GL4x</b>?"',
        '"Give me 10 practice questions from <b>Stage 1</b>."',
    ]
    for inst in instructions:
        story.append(Paragraph("&nbsp;&nbsp;&nbsp;• " + inst, INSTRN))
    story.append(Paragraph(
        "The AI can identify each lesson by the separator page that precedes it "
        "and by the lesson title on the original slide deck cover slide.",
        INSTRN
    ))

    story.append(Spacer(1, 14))

    # ── Table of Contents ─────────────────────────────────────────────────────
    story.append(Paragraph("TABLE OF CONTENTS", HDRTXT))
    story.append(HRFlowable(width="100%", thickness=1.5, color=NAVY))
    story.append(Spacer(1, 6))

    toc_data = [
        [
            Paragraph("Lesson", LNUM),
            Paragraph("GL Ref", LNUM),
            Paragraph("Title", LNUM),
            Paragraph("Page", LNUM),
        ]
    ]
    for lesson, start_pg in lessons_with_pages:
        toc_data.append([
            Paragraph(lesson["lesson_num"], LNUM),
            Paragraph(lesson["gl_num"],     LTITLE),
            Paragraph(lesson["title"],      LTITLE),
            Paragraph(str(start_pg),        LPAGE),
        ])

    toc_table = Table(toc_data, colWidths=[0.7*inch, 0.7*inch, 4.5*inch, 0.7*inch],
                      repeatRows=1)
    toc_table.setStyle(TableStyle([
        # Header row
        ("BACKGROUND",    (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR",     (0, 0), (-1, 0), WHITE),
        ("FONTNAME",      (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE",      (0, 0), (-1, 0), 10),
        ("TOPPADDING",    (0, 0), (-1, 0), 6),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 6),
        # Data rows alternating
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LGREY]),
        ("TOPPADDING",    (0, 1), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 1), (-1, -1), 5),
        ("LEFTPADDING",   (0, 0), (-1, -1), 6),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 6),
        # Grid lines
        ("GRID",          (0, 0), (-1, -1), 0.5, colors.HexColor("#CCCCCC")),
        ("LINEBELOW",     (0, 0), (-1, 0),  1.5, NAVY),
    ]))
    story.append(toc_table)

    story.append(Spacer(1, 16))

    # ── footer note ───────────────────────────────────────────────────────────
    footer = ParagraphStyle("footer", fontSize=8, textColor=colors.grey,
                            alignment=TA_CENTER)
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.grey))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        "Superior Flight School · FAA Part 141 · Private Pilot License · "
        "Combined Study Document — Page numbers refer to pages within this merged PDF.",
        footer
    ))

    return _rl_to_bytes(story)


def make_separator_page(lesson, stage_num):
    """
    Returns the PDF bytes for the lesson separator page inserted before each lesson.
    """
    styles = getSampleStyleSheet()

    SCHOOL  = ParagraphStyle("school",  fontSize=10, textColor=GOLD,
                             alignment=TA_CENTER, spaceAfter=2)
    PROG    = ParagraphStyle("prog",    fontSize=9,  textColor=WHITE,
                             alignment=TA_CENTER, spaceAfter=2)
    LBL     = ParagraphStyle("lbl",     fontSize=13, textColor=GOLD,
                             alignment=TA_CENTER, fontName="Helvetica",
                             spaceBefore=40, spaceAfter=6)
    LTITLE  = ParagraphStyle("ltitle",  fontSize=28, textColor=WHITE,
                             alignment=TA_CENTER, fontName="Helvetica-Bold",
                             spaceAfter=8, leading=34)
    GLREF   = ParagraphStyle("glref",   fontSize=14, textColor=GOLD,
                             alignment=TA_CENTER, spaceAfter=30)
    INSTRN  = ParagraphStyle("instrn",  fontSize=10, textColor=colors.HexColor("#DDDDDD"),
                             alignment=TA_CENTER, leading=16, spaceAfter=6)
    KEYWORDS= ParagraphStyle("kw",      fontSize=9,  textColor=colors.HexColor("#AAAAAA"),
                             alignment=TA_CENTER, leading=14)

    story = []

    # ── full-width navy block ─────────────────────────────────────────────────
    block_data = [
        [Paragraph("SUPERIOR FLIGHT SCHOOL", SCHOOL)],
        [Paragraph("FAA Part 141 · Private Pilot License", PROG)],
        [Paragraph("Stage %d" % stage_num, PROG)],
        [Paragraph(
            "▸ &nbsp; LESSON &nbsp; %s &nbsp; / &nbsp; %s" % (lesson["lesson_num"], lesson["gl_num"]),
            LBL
        )],
        [Paragraph(lesson["title"], LTITLE)],
        [Paragraph("Ground Lesson Reference: %s" % lesson["gl_num"], GLREF)],
        [Paragraph(
            "The lesson content follows on the next pages.<br/>"
            "To ask an AI a question about this lesson, reference it as:<br/>"
            "<b>\"%s – %s\"</b> or <b>\"%s\"</b> or <b>\"%s\"</b>"
            % (lesson["lesson_num"], lesson["title"],
               lesson["gl_num"], lesson["title"]),
            INSTRN
        )],
        [Paragraph(
            "Keywords: %s · %s · %s · Stage %d · Private Pilot · Part 141 · Superior Flight School"
            % (lesson["lesson_num"], lesson["gl_num"], lesson["title"], stage_num),
            KEYWORDS
        )],
    ]

    block_table = Table(block_data, colWidths=[7.5*inch])
    block_table.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, -1), NAVY),
        ("TOPPADDING",   (0, 0), (0, 0),   18),
        ("TOPPADDING",   (0, 1), (-1, -1),  8),
        ("BOTTOMPADDING",(0, -1), (-1, -1), 40),
        ("LEFTPADDING",  (0, 0), (-1, -1),  20),
        ("RIGHTPADDING", (0, 0), (-1, -1),  20),
    ]))
    story.append(block_table)

    # ── bottom strip ─────────────────────────────────────────────────────────
    footer_data = [[
        Paragraph(
            "Continue to the next page for the full lesson slide deck.",
            ParagraphStyle("ft", fontSize=8, textColor=colors.HexColor("#888888"),
                           alignment=TA_CENTER)
        )
    ]]
    footer_table = Table(footer_data, colWidths=[7.5*inch])
    footer_table.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, -1), colors.HexColor("#0F2040")),
        ("TOPPADDING",   (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 10),
    ]))
    story.append(footer_table)

    return _rl_to_bytes(story)


# ── Main merge logic ──────────────────────────────────────────────────────────

def merge_stage(stage_info):
    stage_num  = stage_info["stage_num"]
    stage_dir  = os.path.join(BASE_DIR, "Stage %d" % stage_num)
    out_path   = os.path.join(OUT_DIR,  "Stage %d - Combined.pdf" % stage_num)
    lessons    = stage_info["lessons"]

    print("\n" + "="*60)
    print("  Building: Stage %d – %s" % (stage_num, stage_info["title"]))
    print("="*60)

    # ── Pass 1: figure out page numbers for the TOC ───────────────────────────
    # cover page = 1 page
    # each lesson = 1 separator page + N content pages
    page_cursor = 2          # cover occupies page 1; lessons start at page 2

    lessons_with_pages = []
    skipped = []

    for lesson in lessons:
        pdf_path = os.path.join(stage_dir, lesson["filename"])
        if not os.path.exists(pdf_path):
            print("  [SKIP] Not found: %s" % lesson["filename"])
            skipped.append(lesson)
            continue
        try:
            reader = PdfReader(pdf_path)
            n_pages = len(reader.pages)
        except Exception as e:
            print("  [SKIP] Cannot read %s: %s" % (lesson["filename"], e))
            skipped.append(lesson)
            continue

        lessons_with_pages.append((lesson, page_cursor))
        print("  ✓  %s starts at page %d (%d slides)"
              % (lesson["lesson_num"], page_cursor, n_pages))
        page_cursor += 1 + n_pages   # separator + content

    if not lessons_with_pages:
        print("  No readable PDFs — skipping stage.")
        return

    # ── Pass 2: build the merged PDF ──────────────────────────────────────────
    writer = PdfWriter()

    # 1. Cover / TOC page
    cover_bytes  = make_cover_page(stage_info, lessons_with_pages)
    cover_reader = PdfReader(io.BytesIO(cover_bytes))
    for page in cover_reader.pages:
        writer.add_page(page)

    # 2. For each lesson: separator page + content pages
    for lesson, start_pg in lessons_with_pages:
        pdf_path = os.path.join(stage_dir, lesson["filename"])

        # Separator page
        sep_bytes  = make_separator_page(lesson, stage_num)
        sep_reader = PdfReader(io.BytesIO(sep_bytes))
        for page in sep_reader.pages:
            writer.add_page(page)

        # Lesson content
        content_reader = PdfReader(pdf_path)
        for page in content_reader.pages:
            writer.add_page(page)

    # 3. PDF outline / bookmarks
    # Determine page indices (0-based) for each lesson
    for lesson, start_pg in lessons_with_pages:
        bookmark_title = "%s / %s – %s" % (
            lesson["lesson_num"], lesson["gl_num"], lesson["title"])
        page_index = start_pg - 1    # convert 1-based to 0-based
        writer.add_outline_item(bookmark_title, page_index)
        print("  🔖  Bookmark: '%s'  → page %d" % (bookmark_title, start_pg))

    # 4. Document metadata
    writer.add_metadata({
        "/Title":   stage_info["title"],
        "/Author":  "Superior Flight School",
        "/Subject": "FAA Part 141 Private Pilot License – Combined Study PDF",
        "/Keywords":"private pilot, PPL, part 141, superior flight school, "
                    + ", ".join(
                        "%s %s %s" % (l["lesson_num"], l["gl_num"], l["title"])
                        for l, _ in lessons_with_pages
                    ),
        "/Creator": "merge_stages.py",
    })

    with open(out_path, "wb") as f:
        writer.write(f)

    size_mb = os.path.getsize(out_path) / 1_048_576
    print("\n  ✅  Written: %s  (%.1f MB, %d pages)" % (out_path, size_mb, page_cursor - 1))

    if skipped:
        print("\n  ⚠️  Skipped (iCloud / unavailable):")
        for s in skipped:
            print("       - %s / %s – %s" % (s["lesson_num"], s["gl_num"], s["title"]))

    return out_path


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("Private Pilot PDF Merger")
    print("Superior Flight School · FAA Part 141")
    print()

    outputs = []
    for stage in STAGES:
        result = merge_stage(stage)
        if result:
            outputs.append(result)

    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    for p in outputs:
        size_mb = os.path.getsize(p) / 1_048_576
        print("  %s  (%.1f MB)" % (os.path.basename(p), size_mb))
    print("\nDone.")
