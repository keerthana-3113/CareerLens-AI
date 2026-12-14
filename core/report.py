"""
PDF report generation for CareerLens AI.
Produces a professional downloadable report using ReportLab.
"""

import io
from datetime import datetime
from typing import Dict, List, Optional

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT


# ---------------------------------------------------------------------------
# Color palette
# ---------------------------------------------------------------------------
PRIMARY = colors.HexColor("#1a56db")
SECONDARY = colors.HexColor("#6875f5")
SUCCESS = colors.HexColor("#0e9f6e")
WARNING = colors.HexColor("#e3a008")
DANGER = colors.HexColor("#f05252")
LIGHT_BG = colors.HexColor("#f9fafb")
DARK_TEXT = colors.HexColor("#111827")
MUTED_TEXT = colors.HexColor("#6b7280")
BORDER = colors.HexColor("#e5e7eb")


def _styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "title",
            fontName="Helvetica-Bold",
            fontSize=22,
            textColor=colors.white,
            alignment=TA_CENTER,
            spaceAfter=4,
        ),
        "subtitle": ParagraphStyle(
            "subtitle",
            fontName="Helvetica",
            fontSize=11,
            textColor=colors.HexColor("#cbd5e1"),
            alignment=TA_CENTER,
            spaceAfter=0,
        ),
        "section_header": ParagraphStyle(
            "section_header",
            fontName="Helvetica-Bold",
            fontSize=13,
            textColor=PRIMARY,
            spaceBefore=14,
            spaceAfter=6,
        ),
        "body": ParagraphStyle(
            "body",
            fontName="Helvetica",
            fontSize=10,
            textColor=DARK_TEXT,
            spaceAfter=4,
            leading=14,
        ),
        "small": ParagraphStyle(
            "small",
            fontName="Helvetica",
            fontSize=9,
            textColor=MUTED_TEXT,
            spaceAfter=2,
        ),
        "bold_body": ParagraphStyle(
            "bold_body",
            fontName="Helvetica-Bold",
            fontSize=10,
            textColor=DARK_TEXT,
            spaceAfter=3,
        ),
        "chip_high": ParagraphStyle(
            "chip_high",
            fontName="Helvetica-Bold",
            fontSize=9,
            textColor=colors.white,
            backColor=DANGER,
            spaceAfter=2,
        ),
        "chip_medium": ParagraphStyle(
            "chip_medium",
            fontName="Helvetica-Bold",
            fontSize=9,
            textColor=DARK_TEXT,
            backColor=WARNING,
            spaceAfter=2,
        ),
    }


def _hr(width="100%", color=BORDER, thickness=0.5):
    return HRFlowable(width=width, thickness=thickness, color=color, spaceAfter=6, spaceBefore=4)


def _header_table(analysis: Dict, scores: Dict) -> Table:
    """Build the report header banner."""
    generated = datetime.now().strftime("%B %d, %Y %H:%M")
    total_score = scores.get("total", 0)

    # Score color
    if total_score >= 70:
        score_color = "#0e9f6e"
    elif total_score >= 45:
        score_color = "#e3a008"
    else:
        score_color = "#f05252"

    data = [
        [
            Paragraph(
                '<font color="white"><b>CareerLens AI</b></font>',
                ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=20, textColor=colors.white),
            ),
            Paragraph(
                f'<font color="white"><b>{total_score}</b>/100</font>',
                ParagraphStyle("score", fontName="Helvetica-Bold", fontSize=28, textColor=colors.white, alignment=TA_CENTER),
            ),
        ],
        [
            Paragraph(
                f'<font color="#94a3b8">Resume Analysis Report &nbsp;|&nbsp; Generated {generated}</font>',
                ParagraphStyle("sub", fontName="Helvetica", fontSize=9, textColor=colors.HexColor("#94a3b8")),
            ),
            Paragraph(
                '<font color="#94a3b8">Overall Score</font>',
                ParagraphStyle("slabel", fontName="Helvetica", fontSize=8, textColor=colors.HexColor("#94a3b8"), alignment=TA_CENTER),
            ),
        ],
    ]
    t = Table(data, colWidths=[13 * cm, 4.5 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), PRIMARY),
        ("ALIGN", (1, 0), (1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ("LEFTPADDING", (0, 0), (-1, -1), 14),
        ("RIGHTPADDING", (0, 0), (-1, -1), 14),
        ("ROUNDEDCORNERS", [4, 4, 4, 4]),
    ]))
    return t


def _score_table(scores: Dict) -> Table:
    """Render score breakdown as a grid of cells — 4 quality + 3 compatibility."""
    items = [
        ("Skill Breadth",    scores.get("skill_breadth", 0),       25),
        ("Skill Diversity",  scores.get("skill_diversity", 0),     15),
        ("Completeness",     scores.get("completeness", 0),        10),
        ("Exp. Density",     scores.get("experience_density", 0),  10),
        ("Req. Skills",      scores.get("req_skill_match", 0),     25),
        ("Pref. Skills",     scores.get("pref_skill_match", 0),    10),
        ("Exp. Level Fit",   scores.get("exp_level_fit", 0),        5),
    ]

    rows = []
    row = []
    for i, (label, val, max_val) in enumerate(items):
        pct = round(val / max_val * 100) if max_val > 0 else 0
        fill = SUCCESS if pct >= 70 else (WARNING if pct >= 40 else DANGER)
        cell = Table(
            [
                [Paragraph(f"<b>{label}</b>", ParagraphStyle("cl", fontName="Helvetica-Bold", fontSize=9, textColor=DARK_TEXT))],
                [Paragraph(f"{val:.1f} / {max_val}", ParagraphStyle("cv", fontName="Helvetica-Bold", fontSize=14, textColor=fill))],
                [Paragraph(f"{pct}%", ParagraphStyle("cp", fontName="Helvetica", fontSize=8, textColor=MUTED_TEXT))],
            ],
            colWidths=[3.3 * cm],
        )
        cell.setStyle(TableStyle([
            ("BOX", (0, 0), (-1, -1), 1, BORDER),
            ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ]))
        row.append(cell)
        if len(row) == 5:
            rows.append(row)
            row = []

    if row:
        while len(row) < 5:
            row.append("")
        rows.append(row)

    t = Table(rows, colWidths=[3.5 * cm] * 5)
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 2),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2),
    ]))
    return t


def _skills_table(skill_categories: Dict[str, List[str]]) -> Table:
    """Render skill categories as a two-column table."""
    rows = []
    items = list(skill_categories.items())
    for i in range(0, len(items), 2):
        left_cat, left_skills = items[i]
        if i + 1 < len(items):
            right_cat, right_skills = items[i + 1]
        else:
            right_cat, right_skills = "", []

        left_text = f"<b>{left_cat}</b><br/>" + ", ".join(left_skills)
        right_text = (f"<b>{right_cat}</b><br/>" + ", ".join(right_skills)) if right_cat else ""

        rows.append([
            Paragraph(left_text, ParagraphStyle("sk", fontName="Helvetica", fontSize=9, textColor=DARK_TEXT, leading=14)),
            Paragraph(right_text, ParagraphStyle("sk", fontName="Helvetica", fontSize=9, textColor=DARK_TEXT, leading=14)),
        ])

    if not rows:
        return Paragraph("No skills detected.", ParagraphStyle("ns", fontName="Helvetica", fontSize=10))

    t = Table(rows, colWidths=[8.75 * cm, 8.75 * cm])
    t.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    return t


def _top_matches_table(matches: List[Dict]) -> Table:
    """Render top job matches as a table."""
    header = ["#", "Role", "Category", "Score", "Required Skills", "Experience"]
    header_row = [Paragraph(f"<b>{h}</b>", ParagraphStyle("th", fontName="Helvetica-Bold", fontSize=9, textColor=colors.white)) for h in header]
    rows = [header_row]

    for i, match in enumerate(matches[:5], 1):
        p = match["profile"]
        score = match["score"]
        color = SUCCESS if score >= 60 else (WARNING if score >= 35 else DANGER)
        rows.append([
            Paragraph(str(i), ParagraphStyle("td", fontName="Helvetica", fontSize=9, textColor=DARK_TEXT)),
            Paragraph(f"<b>{p['title']}</b>", ParagraphStyle("td", fontName="Helvetica-Bold", fontSize=9, textColor=DARK_TEXT)),
            Paragraph(p["category"], ParagraphStyle("td", fontName="Helvetica", fontSize=9, textColor=MUTED_TEXT)),
            Paragraph(f"<b>{score}%</b>", ParagraphStyle("td", fontName="Helvetica-Bold", fontSize=10, textColor=color)),
            Paragraph(f"{len(match['matched_required'])}/{match['total_required']}", ParagraphStyle("td", fontName="Helvetica", fontSize=9, textColor=DARK_TEXT)),
            Paragraph(p.get("experience_level", "—"), ParagraphStyle("td", fontName="Helvetica", fontSize=9, textColor=DARK_TEXT)),
        ])

    col_widths = [1 * cm, 5 * cm, 3.5 * cm, 2 * cm, 3 * cm, 3 * cm]
    t = Table(rows, colWidths=col_widths)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), PRIMARY),
        ("BACKGROUND", (0, 1), (-1, -1), LIGHT_BG),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
        ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    return t


def _gap_table(gap_analysis: Dict) -> Table:
    """Render skill gap table."""
    items = gap_analysis.get("gap_items", [])
    if not items:
        return Paragraph("No skill gaps identified — great job!", ParagraphStyle("ok", fontName="Helvetica", fontSize=10, textColor=SUCCESS))

    header = ["Skill", "Priority", "Resources"]
    header_row = [Paragraph(f"<b>{h}</b>", ParagraphStyle("th", fontName="Helvetica-Bold", fontSize=9, textColor=colors.white)) for h in header]
    rows = [header_row]

    for item in items[:12]:
        priority = item["priority"]
        p_color = DANGER if priority == "High" else WARNING
        resources_text = " | ".join(item["resources"][:2])
        rows.append([
            Paragraph(item["skill"], ParagraphStyle("td", fontName="Helvetica", fontSize=9, textColor=DARK_TEXT)),
            Paragraph(f"<b>{priority}</b>", ParagraphStyle("td", fontName="Helvetica-Bold", fontSize=9, textColor=p_color)),
            Paragraph(resources_text, ParagraphStyle("td", fontName="Helvetica", fontSize=8, textColor=MUTED_TEXT)),
        ])

    t = Table(rows, colWidths=[5 * cm, 2.5 * cm, 10 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), PRIMARY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
        ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    return t


def generate_report(
    analysis: Dict,
    matches: List[Dict],
    gap_analysis: Optional[Dict],
    scores: Dict,
    career_paths: List[Dict],
) -> bytes:
    """
    Generate a complete PDF report and return it as bytes.
    """
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm,
        leftMargin=1.5 * cm,
        rightMargin=1.5 * cm,
        title="CareerLens AI — Resume Analysis Report",
        author="CareerLens AI",
    )

    s = _styles()
    story = []

    # ---- Header ----
    story.append(_header_table(analysis, scores))
    story.append(Spacer(1, 0.4 * cm))

    # ---- Resume Overview ----
    story.append(Paragraph("Resume Overview", s["section_header"]))
    story.append(_hr())

    overview_data = [
        ["Skills Detected", str(analysis.get("skill_count", 0)),
         "Experience", analysis.get("experience_label", str(analysis.get("years_experience", 0)) + " yrs")],
        ["Sections Found", ", ".join(analysis.get("sections", [])) or "—",
         "Education", ", ".join(analysis.get("education", [])) or "—"],
        ["Word Count", str(analysis.get("word_count", 0)),
         "Skill Categories", str(len(analysis.get("skill_categories", {})))],
    ]
    ov_table = Table(overview_data, colWidths=[4 * cm, 5.5 * cm, 4 * cm, 4 * cm])
    ov_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
        ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(ov_table)
    story.append(Spacer(1, 0.3 * cm))

    # ---- Score Breakdown ----
    story.append(Paragraph("Score Breakdown", s["section_header"]))
    story.append(_hr())
    story.append(_score_table(scores))
    story.append(Spacer(1, 0.3 * cm))

    # ---- Extracted Skills ----
    story.append(Paragraph("Extracted Skills by Category", s["section_header"]))
    story.append(_hr())
    skill_categories = analysis.get("skill_categories", {})
    if skill_categories:
        story.append(_skills_table(skill_categories))
    else:
        story.append(Paragraph("No skills were detected in this resume.", s["body"]))
    story.append(Spacer(1, 0.3 * cm))

    # ---- Top Job Matches ----
    story.append(Paragraph("Top Job Matches", s["section_header"]))
    story.append(_hr())
    if matches:
        story.append(_top_matches_table(matches))
    else:
        story.append(Paragraph("No matches computed.", s["body"]))
    story.append(Spacer(1, 0.3 * cm))

    # ---- Skill Gap Analysis ----
    if gap_analysis:
        story.append(Paragraph(
            f"Skill Gap Analysis — {gap_analysis.get('job_title', 'Target Role')}",
            s["section_header"]
        ))
        story.append(_hr())
        readiness = gap_analysis.get("readiness_pct", 0)
        story.append(Paragraph(
            f"Role Readiness: <b>{readiness}%</b> &nbsp;|&nbsp; "
            f"Missing Required Skills: <b>{len(gap_analysis.get('missing_required', []))}</b> &nbsp;|&nbsp; "
            f"Missing Preferred Skills: <b>{len(gap_analysis.get('missing_preferred', []))}</b>",
            s["body"]
        ))
        story.append(Spacer(1, 0.2 * cm))
        story.append(_gap_table(gap_analysis))
        story.append(Spacer(1, 0.3 * cm))

    # ---- Career Path Recommendations ----
    if career_paths:
        story.append(Paragraph("Career Path Recommendations", s["section_header"]))
        story.append(_hr())
        for i, rec in enumerate(career_paths, 1):
            story.append(Paragraph(
                f"{i}. <b>{rec['starting_role']}</b> (Match Score: {rec['match_score']}%)",
                s["bold_body"]
            ))
            story.append(Paragraph(rec["rationale"], s["small"]))
            path_titles = " → ".join(p["title"] for p in rec["path"])
            story.append(Paragraph(f"Path: {path_titles}", s["small"]))
            story.append(Spacer(1, 0.15 * cm))

    # ---- Footer ----
    story.append(Spacer(1, 0.4 * cm))
    story.append(_hr(color=BORDER, thickness=1))
    story.append(Paragraph(
        "Generated by CareerLens AI — AI-Powered Smart Resume Analyzer | For personal career guidance only.",
        ParagraphStyle("footer", fontName="Helvetica", fontSize=8, textColor=MUTED_TEXT, alignment=TA_CENTER)
    ))

    doc.build(story)
    return buf.getvalue()
