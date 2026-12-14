# 🎯 CareerLens AI — Smart Resume Analyzer & Career Advisor

An AI-powered resume analyzer that extracts skills, matches job profiles, identifies skill gaps, recommends career paths, and generates a downloadable PDF report — all running locally with free, open-source libraries.

---

## Features

| Feature | Description |
|---|---|
| **Resume Parsing** | Extracts text from PDF, DOCX, and TXT files using `pdfplumber` and `python-docx` |
| **NLP Skill Extraction** | Identifies 200+ skills using a curated taxonomy with alias matching |
| **TF-IDF Job Matching** | Ranks 20 career profiles by cosine similarity + skill overlap |
| **Career Path Recommendations** | Suggests 3-step career progression paths based on your top matches |
| **Skill Gap Analysis** | Shows exactly which skills you're missing for target roles + learning resources |
| **Resume Scoring** | 5-dimension scoring: skill breadth, diversity, experience, completeness, job match |
| **PDF Report** | Downloadable professional report built with `ReportLab` |
| **Interactive Charts** | Plotly visualizations: radar chart, bar charts, skill breakdowns |

---

## Setup

### 1. Create and activate a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Download the spaCy English model (optional — used for NER)

```bash
python -m spacy download en_core_web_sm
```

> The app works without this model — skill extraction uses the taxonomy-based matcher which doesn't require spaCy at runtime.

### 4. Run the application

```bash
streamlit run app.py
```

The app opens at `http://localhost:8501`.

---

## Usage

1. **Upload** your resume (PDF, DOCX, or TXT) using the sidebar uploader.
2. Click **Analyze Resume** in the sidebar.
3. Explore the five tabs:
   - **Overview** — skill inventory, score breakdown, radar chart
   - **Job Matches** — ranked job profiles with matched/missing skills
   - **Career Path** — recommended progressions and skill gap details
   - **PDF Report** — generate and download your full report
   - **Raw Text** — verify the extracted resume text

---

## Project Structure

```
CareerLens-AI/
├── app.py                  # Streamlit UI (tabs, sidebar, charts)
├── core/
│   ├── __init__.py
│   ├── parser.py           # PDF / DOCX / TXT text extraction
│   ├── extractor.py        # Skill taxonomy + NLP extraction
│   ├── matcher.py          # TF-IDF job matcher
│   ├── recommender.py      # Career paths, skill gap, scoring
│   └── report.py           # ReportLab PDF report generator
├── data/
│   └── job_profiles.json   # 20 curated job profiles
├── requirements.txt
└── README.md
```

---

## Tech Stack

| Component | Library |
|---|---|
| UI | Streamlit |
| PDF Parsing | pdfplumber |
| DOCX Parsing | python-docx |
| NLP / Skill Extraction | Custom taxonomy + regex |
| Job Matching | scikit-learn TF-IDF |
| Visualizations | Plotly |
| PDF Report | ReportLab |
| Data | pandas, numpy |

---

## Privacy

All processing happens locally on your machine. No resume data is transmitted to any server or API.

---

## License

MIT License
