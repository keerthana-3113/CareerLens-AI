"""
Experience extraction engine for CareerLens AI.

Design principles
-----------------
1. Extract date ranges ONLY from employment/work-experience sections.
2. Classify every entry as full-time, internship, or project.
3. Merge overlapping full-time intervals before summing — a person who held two
   jobs simultaneously is counted once, not twice.
4. Education, project, and certification years are never counted as professional
   experience even if they appear alongside valid employment dates.
5. When nothing can be determined, return 0 and an explicit "not detected" flag
   so the UI can show "Experience not detected" rather than inventing a number.
"""

import re
from datetime import date, datetime
from typing import Dict, List, Optional, Tuple

# ---------------------------------------------------------------------------
# Month name  to  number mapping
# ---------------------------------------------------------------------------
_MONTH_MAP: Dict[str, int] = {
    "jan": 1, "january": 1,
    "feb": 2, "february": 2,
    "mar": 3, "march": 3,
    "apr": 4, "april": 4,
    "may": 5,
    "jun": 6, "june": 6,
    "jul": 7, "july": 7,
    "aug": 8, "august": 8,
    "sep": 9, "sept": 9, "september": 9,
    "oct": 10, "october": 10,
    "nov": 11, "november": 11,
    "dec": 12, "december": 12,
}

# ---------------------------------------------------------------------------
# Section-classifier keyword sets
# ---------------------------------------------------------------------------
_EXPERIENCE_HEADERS = re.compile(
    r"""
    \b(
        experience | employment | work\s+history | professional\s+background |
        professional\s+experience | career\s+history | work\s+experience |
        positions?\s+held | professional\s+summary
    )\b
    """,
    re.IGNORECASE | re.VERBOSE,
)

_EDUCATION_HEADERS = re.compile(
    r"""
    \b(
        education | academic | qualification | schooling |
        university | college | institute | school
    )\b
    """,
    re.IGNORECASE | re.VERBOSE,
)

_PROJECT_HEADERS = re.compile(
    r"""
    \b(
        projects? | academic\s+projects? | personal\s+projects? |
        capstone | thesis | dissertation | coursework
    )\b
    """,
    re.IGNORECASE | re.VERBOSE,
)

_CERT_HEADERS = re.compile(
    r"""
    \b(
        certif\w* | licenses? | workshops? | courses? | training |
        awards? | achievements? | publications? | interests? | hobbies |
        languages? | activities | volunteer | extracurricular
    )\b
    """,
    re.IGNORECASE | re.VERBOSE,
)

# Signals in the entry line itself that mark internships / part-time
_INTERNSHIP_SIGNALS = re.compile(
    r"\b(intern|internship|trainee|apprentice|co-op|coop|summer\s+associate)\b",
    re.IGNORECASE,
)

_PARTTIME_SIGNALS = re.compile(
    r"\b(part[\s\-]?time|freelance|contract|consulting|consultant|volunteer|part\s+time)\b",
    re.IGNORECASE,
)

# ---------------------------------------------------------------------------
# Date-range parser
# ---------------------------------------------------------------------------
# Matches ranges such as:
#   "Jan 2022 - Present"
#   "June 2019 – December 2021"
#   "2018 - 2020"
#   "05/2017 - 08/2019"
#   "2020–Present"
#   "Sep 2019 to May 2020"
_MONTH_NAMES = "|".join(_MONTH_MAP.keys())

# A single date token: optional month + year, or mm/yyyy
_DATE_TOKEN = rf"""
    (?:
        (?P<{{m}}>{_MONTH_NAMES})[.,]?\s+(?P<{{y}}\d{{4}})   # "Jan 2022"
        |
        (?P<{{dm}}\d{{1,2}})/(?P<{{dy}}\d{{4}})              # "01/2022"
        |
        (?P<{{oy}}\d{{4}})                                    # "2022" (year only)
    )
"""

# Build with named groups per slot: a_ prefix for start, b_ for end
_RANGE_PATTERN = re.compile(
    rf"""
    (?:
        (?P<am>{_MONTH_NAMES})[.,]?\s+(?P<ay>\d{{4}})
        | (?P<adm>\d{{1,2}})/(?P<ady>\d{{4}})
        | (?P<aoy>\d{{4}})
    )
    \s*[-–—to/]+\s*
    (?:
        (?P<present>present|current|now|till\s+date|to\s+date|ongoing)
        | (?P<bm>{_MONTH_NAMES})[.,]?\s+(?P<by>\d{{4}})
        | (?P<bdm>\d{{1,2}})/(?P<bdy>\d{{4}})
        | (?P<boy>\d{{4}})
    )
    """,
    re.IGNORECASE | re.VERBOSE,
)


def _parse_date(m_name: Optional[str], year_str: str, default_day: int = 1) -> date:
    year = int(year_str)
    month = _MONTH_MAP.get((m_name or "").lower().strip(), 1)
    # Clamp to valid range
    year = max(1980, min(year, date.today().year + 1))
    month = max(1, min(month, 12))
    return date(year, month, default_day)


def _today() -> date:
    return date.today()


def parse_date_ranges(text: str) -> List[Tuple[date, date]]:
    """
    Extract all (start, end) date pairs from a block of text.
    'Present' / 'current' maps to today's date.
    """
    ranges: List[Tuple[date, date]] = []
    for m in _RANGE_PATTERN.finditer(text):
        g = m.groupdict()

        # --- start date ---
        if g.get("am") and g.get("ay"):
            start = _parse_date(g["am"], g["ay"])
        elif g.get("adm") and g.get("ady"):
            start = _parse_date(None, g["ady"])
            start = start.replace(month=int(g["adm"]))
        elif g.get("aoy"):
            start = _parse_date(None, g["aoy"])
        else:
            continue

        # --- end date ---
        if g.get("present"):
            end = _today()
        elif g.get("bm") and g.get("by"):
            end = _parse_date(g["bm"], g["by"])
        elif g.get("bdm") and g.get("bdy"):
            end = _parse_date(None, g["bdy"])
            end = end.replace(month=int(g["bdm"]))
        elif g.get("boy"):
            end = _parse_date(None, g["boy"])
        else:
            continue

        if start <= end:
            ranges.append((start, end))

    return ranges


# ---------------------------------------------------------------------------
# Section splitter
# ---------------------------------------------------------------------------

# All section-level headers in one pattern for splitting
_ANY_SECTION_HEADER = re.compile(
    r"""
    ^[ \t]*
    (?:
        EXPERIENCE|EMPLOYMENT|WORK\s+HISTORY|PROFESSIONAL\s+BACKGROUND|
        PROFESSIONAL\s+EXPERIENCE|CAREER\s+HISTORY|WORK\s+EXPERIENCE|
        POSITIONS?\s+HELD|
        EDUCATION|ACADEMIC|QUALIFICATION|
        PROJECTS?|ACADEMIC\s+PROJECTS?|PERSONAL\s+PROJECTS?|
        SKILLS?|TECHNICAL\s+SKILLS?|CORE\s+COMPETENCIES?|COMPETENCIES?|
        CERTIF\w*|LICENSES?|TRAINING|
        SUMMARY|OBJECTIVE|PROFILE|ABOUT|
        PUBLICATIONS?|RESEARCH|
        AWARDS?|ACHIEVEMENTS?|HONORS?|
        LANGUAGES?|INTERESTS?|HOBBIES|ACTIVITIES|
        INTERNSHIPS?|VOLUNTEERING?
    )
    [ \t]*$
    """,
    re.IGNORECASE | re.VERBOSE | re.MULTILINE,
)


def _split_sections(text: str) -> Dict[str, str]:
    """
    Split resume text into labelled sections.
    Returns {section_key: section_body} where section_key is the first
    word of the header, upper-cased.
    """
    # Find all header positions
    headers: List[Tuple[int, str]] = []
    for m in _ANY_SECTION_HEADER.finditer(text):
        label = m.group(0).strip().upper().split()[0]
        headers.append((m.start(), label))

    if not headers:
        return {"FULL_TEXT": text}

    sections: Dict[str, str] = {}
    for i, (pos, label) in enumerate(headers):
        end = headers[i + 1][0] if i + 1 < len(headers) else len(text)
        sections[label] = text[pos:end]

    return sections


# ---------------------------------------------------------------------------

def _classify_entry(line: str) -> str:
    """
    Given a job-entry line, return 'internship', 'part_time', or 'full_time'.
    """
    if _INTERNSHIP_SIGNALS.search(line):
        return "internship"
    if _PARTTIME_SIGNALS.search(line):
        return "part_time"
    return "full_time"


# ---------------------------------------------------------------------------
# Overlap merger
# ---------------------------------------------------------------------------

def _merge_intervals(intervals: List[Tuple[date, date]]) -> List[Tuple[date, date]]:
    """Merge overlapping or adjacent date intervals, return sorted list."""
    if not intervals:
        return []
    sorted_iv = sorted(intervals, key=lambda x: x[0])
    merged = [sorted_iv[0]]
    for start, end in sorted_iv[1:]:
        prev_start, prev_end = merged[-1]
        if start <= prev_end:
            # Overlapping — extend
            merged[-1] = (prev_start, max(prev_end, end))
        else:
            merged.append((start, end))
    return merged


def _months_between(start: date, end: date) -> float:
    """
    Return the number of calendar months spanned by [start, end].
    We count both the start month and the end month (inclusive), which
    matches how employers and candidates typically describe short tenures
    (e.g. May–July is counted as 3 months, not 2).
    """
    raw = (end.year - start.year) * 12 + (end.month - start.month)
    return max(0, raw + 1)  # +1 for inclusive counting


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

class ExperienceEntry:
    """One job entry extracted from the resume."""
    __slots__ = ("raw_line", "entry_type", "start", "end", "duration_months")

    def __init__(
        self,
        raw_line: str,
        entry_type: str,
        start: date,
        end: date,
    ):
        self.raw_line = raw_line.strip()
        self.entry_type = entry_type   # 'full_time' | 'internship' | 'part_time'
        self.start = start
        self.end = end
        self.duration_months = max(0, _months_between(start, end))

    def __repr__(self) -> str:
        return (
            f"ExperienceEntry({self.entry_type!r}, "
            f"{self.start} to "
            f"{self.end}, "
            f"{self.duration_months:.0f} mo)"
        )


def extract_experience(text: str) -> Dict:
    """
    Main entry point.  Returns a dict with:

    {
      "full_time_years":   float,       # de-overlapped professional years
      "internship_months": float,       # total internship months
      "part_time_months":  float,       # total part-time months
      "detected":          bool,        # False if no employment entries found
      "entries":           [ExperienceEntry, ...],
      "source_sections":   [str, ...],  # which sections entries came from
      "explanation":       str,         # human-readable audit trail
    }
    """
    sections = _split_sections(text)

    # Categorise sections
    experience_sections: Dict[str, str] = {}
    intern_sections: Dict[str, str] = {}
    # Everything else is excluded from experience counting
    ignored_labels = set()

    for label, body in sections.items():
        if label in ("EDUCATION", "ACADEMIC", "QUALIFICATION"):
            ignored_labels.add(label)
        elif label in ("PROJECT", "PROJECTS", "CAPSTONE", "THESIS"):
            ignored_labels.add(label)
        elif label in ("CERTIF", "CERTIFICATIONS", "CERTIFICATES", "TRAINING",
                       "AWARDS", "AWARD", "PUBLICATION", "PUBLICATIONS",
                       "INTERESTS", "INTEREST", "HOBBIES", "LANGUAGES",
                       "LANGUAGE", "ACTIVITIES", "VOLUNTEER", "RESEARCH",
                       "SKILLS", "SKILL", "SUMMARY", "OBJECTIVE", "PROFILE",
                       "ABOUT", "ACHIEVEMENTS", "HONORS"):
            ignored_labels.add(label)
        elif label == "INTERNSHIP" or label == "INTERNSHIPS":
            intern_sections[label] = body
        else:
            # EXPERIENCE, EMPLOYMENT, WORK, PROFESSIONAL, CAREER, POSITIONS, FULL_TEXT
            experience_sections[label] = body

    # If the resume has no section headers at all, we work on the full text
    # but apply conservative filtering
    if "FULL_TEXT" in experience_sections:
        experience_sections = {"FULL_TEXT": sections["FULL_TEXT"]}
        intern_sections = {}

    # --- Extract entries from employment sections ---
    full_time_entries: List[ExperienceEntry] = []
    intern_entries: List[ExperienceEntry] = []
    part_time_entries: List[ExperienceEntry] = []

    source_sections: List[str] = []

    def _process_section(body: str, default_type: str) -> List[ExperienceEntry]:
        """Walk the section line by line, find date ranges, classify each."""
        found: List[ExperienceEntry] = []
        lines = body.splitlines()
        for line in lines:
            ranges = parse_date_ranges(line)
            if not ranges:
                continue
            etype = _classify_entry(line)
            if default_type == "internship":
                etype = "internship"
            for start, end in ranges:
                # Sanity: reject suspiciously long single entries (> 20 years)
                if _months_between(start, end) > 240:
                    continue
                # Reject start years before 1990 (likely a false positive)
                if start.year < 1990:
                    continue
                found.append(ExperienceEntry(line, etype, start, end))
        return found

    for label, body in experience_sections.items():
        entries = _process_section(body, "full_time")
        if entries:
            source_sections.append(label)
            for e in entries:
                if e.entry_type == "internship":
                    intern_entries.append(e)
                elif e.entry_type == "part_time":
                    part_time_entries.append(e)
                else:
                    full_time_entries.append(e)

    for label, body in intern_sections.items():
        entries = _process_section(body, "internship")
        if entries:
            source_sections.append(label)
            intern_entries.extend(entries)

    all_entries = full_time_entries + intern_entries + part_time_entries
    detected = len(all_entries) > 0

    # --- De-overlap full-time intervals and sum ---
    ft_intervals = [(e.start, e.end) for e in full_time_entries]
    merged_ft = _merge_intervals(ft_intervals)
    full_time_months = sum(_months_between(s, e) for s, e in merged_ft)
    full_time_years = full_time_months / 12

    intern_months = sum(e.duration_months for e in intern_entries)
    part_time_months = sum(e.duration_months for e in part_time_entries)

    # --- Build explanation string ---
    lines = []
    if not detected:
        lines.append("No employment entries with dates were found in the resume.")
    else:
        if full_time_entries:
            lines.append(f"Full-time / professional entries ({len(full_time_entries)} found):")
            for e in full_time_entries:
                lines.append(
                    f"  • {e.start.strftime('%b %Y')} – "
                    f"{'Present' if e.end >= _today().replace(day=1) else e.end.strftime('%b %Y')}"
                    f"  ({e.duration_months:.0f} mo)  |  {e.raw_line[:80]}"
                )
            if len(full_time_entries) > len(merged_ft):
                lines.append(
                    f"  After merging overlaps: {len(merged_ft)} interval(s), "
                    f"{full_time_months:.0f} months total"
                )
            else:
                lines.append(f"  Total: {full_time_months:.0f} months ({full_time_years:.1f} years)")

        if intern_entries:
            lines.append(f"Internship entries ({len(intern_entries)} found):")
            for e in intern_entries:
                lines.append(
                    f"  • {e.start.strftime('%b %Y')} – "
                    f"{'Present' if e.end >= _today().replace(day=1) else e.end.strftime('%b %Y')}"
                    f"  ({e.duration_months:.0f} mo)  |  {e.raw_line[:80]}"
                )
            lines.append(f"  Total internship: {intern_months:.0f} months")

        if part_time_entries:
            lines.append(f"Part-time / contract entries ({len(part_time_entries)} found):")
            for e in part_time_entries:
                lines.append(
                    f"  • {e.start.strftime('%b %Y')} – "
                    f"{'Present' if e.end >= _today().replace(day=1) else e.end.strftime('%b %Y')}"
                    f"  ({e.duration_months:.0f} mo)  |  {e.raw_line[:80]}"
                )

        if ignored_labels:
            lines.append(f"Excluded sections (not counted): {', '.join(sorted(ignored_labels))}")

    return {
        "full_time_years": round(full_time_years, 1),
        "full_time_months": round(full_time_months, 1),
        "internship_months": round(intern_months, 1),
        "part_time_months": round(part_time_months, 1),
        "detected": detected,
        "entries": all_entries,
        "source_sections": source_sections,
        "explanation": "\n".join(lines),
    }


def experience_display_label(exp: Dict) -> str:
    """
    Returns the UI label for the Years Experience metric card.
    - "Not detected"             if no employment entries found
    - "< 1 yr (intern only)"     if only internships / no full-time
    - "X yr Y mo"                for fractional years
    """
    if not exp["detected"]:
        return "Not detected"
    ft_months = exp["full_time_months"]
    intern_months = exp["internship_months"]

    if ft_months == 0 and intern_months > 0:
        return f"< 1 yr (intern only)"
    if ft_months == 0:
        return "Not detected"

    years = int(ft_months // 12)
    months = int(ft_months % 12)
    if years == 0:
        return f"{months} mo"
    if months == 0:
        return f"{years} yr"
    return f"{years} yr {months} mo"
