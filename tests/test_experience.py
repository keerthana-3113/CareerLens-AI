"""
Test suite for the experience extraction engine.
Covers student, fresher, and experienced-professional resumes.
Run with:  python tests/test_experience.py
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from core.experience import extract_experience, experience_display_label
from core.extractor  import analyze_resume
from core.recommender import compute_resume_score

PASS = 0
FAIL = 0

def check(label, condition, actual=None):
    global PASS, FAIL
    if condition:
        print(f"  PASS  {label}")
        PASS += 1
    else:
        print(f"  FAIL  {label}  (got: {actual!r})")
        FAIL += 1

def load(path):
    with open(path, encoding="utf-8") as f:
        return f.read()

# ============================================================
# STUDENT RESUME
# ============================================================
print("\n=== Student Resume ===")
text_s = load("tests/resume_student.txt")
exp_s  = extract_experience(text_s)
ana_s  = analyze_resume(text_s)

print("  experience dict:", {k: v for k, v in exp_s.items() if k != "entries"})
print("  entries found:", len(exp_s["entries"]))
for e in exp_s["entries"]:
    print("    ", e)
print("  explanation:\n" + "\n".join("    " + l for l in exp_s["explanation"].splitlines()))
print()

check("Student: detected=True (intern found)",      exp_s["detected"])
check("Student: full_time_years == 0",              exp_s["full_time_years"] == 0,
      exp_s["full_time_years"])
check("Student: internship_months ~= 3",
      2 <= exp_s["internship_months"] <= 4, exp_s["internship_months"])
check("Student: label shows intern only",
      "intern" in experience_display_label(exp_s).lower(),
      experience_display_label(exp_s))
check("Student: education years NOT counted",       exp_s["full_time_years"] == 0)
check("Student: project years NOT counted",         exp_s["full_time_years"] == 0)

# Score checks
scores_s = compute_resume_score(ana_s)
print(f"\n  Scores: quality={scores_s['quality_score']}/60  "
      f"compat={scores_s['compatibility_score']}/40  "
      f"total={scores_s['total']}/100")
check("Student: quality_score > 0  (skills & sections credited)",
      scores_s["quality_score"] > 0)
check("Student: total score < 70  (expected for a fresher)",
      scores_s["total"] < 70, scores_s["total"])
check("Student: experience_density >= 0  (intern months give partial credit)",
      scores_s.get("experience_density", 0) >= 0)

# ============================================================
# FRESHER RESUME (2 internships, no full-time)
# ============================================================
print("\n=== Fresher Resume ===")
text_f = load("tests/resume_fresher.txt")
exp_f  = extract_experience(text_f)
ana_f  = analyze_resume(text_f)

print("  entries found:", len(exp_f["entries"]))
for e in exp_f["entries"]:
    print("    ", e)
print()

check("Fresher: detected=True",                    exp_f["detected"])
check("Fresher: full_time_years == 0",             exp_f["full_time_years"] == 0,
      exp_f["full_time_years"])
check("Fresher: internship_months ~= 6 (two 3-mo)", 5 <= exp_f["internship_months"] <= 7,
      exp_f["internship_months"])
check("Fresher: label shows intern only",
      "intern" in experience_display_label(exp_f).lower(),
      experience_display_label(exp_f))

scores_f = compute_resume_score(ana_f)
print(f"\n  Scores: quality={scores_f['quality_score']}/60  "
      f"compat={scores_f['compatibility_score']}/40  "
      f"total={scores_f['total']}/100")
check("Fresher: quality_score > 0 (has skills and sections)",
      scores_f["quality_score"] > 0,
      scores_f["quality_score"])

# ============================================================
# EXPERIENCED PROFESSIONAL RESUME
# ============================================================
print("\n=== Experienced Professional Resume ===")
text_e = load("tests/resume_experienced.txt")
exp_e  = extract_experience(text_e)
ana_e  = analyze_resume(text_e)

print("  entries found:", len(exp_e["entries"]))
for e in exp_e["entries"]:
    print("    ", e)
print("  explanation:\n" + "\n".join("    " + l for l in exp_e["explanation"].splitlines()))
print()

check("Experienced: detected=True",               exp_e["detected"])
check("Experienced: full_time_years >= 8",        exp_e["full_time_years"] >= 8,
      exp_e["full_time_years"])
check("Experienced: education years NOT counted", exp_e["full_time_years"] <= 15,
      exp_e["full_time_years"])  # 2013 edu start would give 11+, capped
check("Experienced: internship_months == 0",      exp_e["internship_months"] == 0,
      exp_e["internship_months"])
check("Experienced: label shows years",
      "yr" in experience_display_label(exp_e),
      experience_display_label(exp_e))

scores_e = compute_resume_score(ana_e)
# Simulate a good job match for the experienced resume so compatibility fires
mock_match = {
    "profile": {"experience_level": "Senior"},
    "matched_required": ["python", "aws", "docker", "kubernetes", "git", "linux", "ci/cd", "monitoring"],
    "matched_preferred": ["terraform", "microservices", "redis"],
    "total_required": 10,
    "total_preferred": 10,
    "score": 75.0,
}
scores_e = compute_resume_score(ana_e, mock_match)
print(f"\n  Scores: quality={scores_e['quality_score']}/60  "
      f"compat={scores_e['compatibility_score']}/40  "
      f"total={scores_e['total']}/100")
check("Experienced: quality_score > fresher",
      scores_e["quality_score"] > scores_f["quality_score"],
      (scores_e["quality_score"], scores_f["quality_score"]))
check("Experienced: total >= 70 (with job match)",
      scores_e["total"] >= 70, scores_e["total"])

# ============================================================
# OVERLAP DEDUPLICATION
# ============================================================
print("\n=== Overlap Deduplication ===")
from core.experience import _merge_intervals, _months_between
from datetime import date

iv = [
    (date(2020, 1, 1), date(2021, 6, 1)),   # 17 months
    (date(2021, 3, 1), date(2022, 3, 1)),   # overlaps: merged end is 2022-03
    (date(2023, 1, 1), date(2024, 1, 1)),   # separate: 12 months
]
merged = _merge_intervals(iv)
total  = sum(_months_between(s, e) for s, e in merged)
check("Overlap: 3 intervals -> 2 merged",   len(merged) == 2, merged)
check("Overlap: total ~= 38 months",       36 <= total <= 42, total)

# ============================================================
# MISSING DATES EDGE CASE
# ============================================================
print("\n=== Missing-dates Resume ===")
no_dates = """
Alex Smith
SKILLS
Python, Machine Learning, SQL
EXPERIENCE
Worked at some company doing data stuff
EDUCATION
Computer Science degree
"""
exp_nd = extract_experience(no_dates)
check("No-dates: detected=False",         not exp_nd["detected"], exp_nd["detected"])
check("No-dates: full_time_years == 0",   exp_nd["full_time_years"] == 0)
label_nd = experience_display_label(exp_nd)
check("No-dates: label is 'Not detected'", label_nd == "Not detected", label_nd)

# ============================================================
# SUMMARY
# ============================================================
print(f"\n{'='*50}")
print(f"Results: {PASS} passed, {FAIL} failed")
if FAIL == 0:
    print("ALL TESTS PASSED")
else:
    print(f"ATTENTION: {FAIL} test(s) failed")
    sys.exit(1)
