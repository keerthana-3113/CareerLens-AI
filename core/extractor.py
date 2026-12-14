"""
NLP-based skill and entity extraction from resume text.
Uses spaCy for NER plus a curated skill taxonomy for keyword matching.
"""

import re
from typing import Dict, List, Set

# ---------------------------------------------------------------------------
# Skill taxonomy: canonical skill name -> list of aliases / variations
# ---------------------------------------------------------------------------
SKILL_TAXONOMY: Dict[str, List[str]] = {
    # Programming languages
    "python": ["python", "python3", "python 3"],
    "java": ["java", "java 8", "java 11", "java 17"],
    "javascript": ["javascript", "js", "es6", "es2015", "ecmascript"],
    "typescript": ["typescript", "ts"],
    "sql": ["sql", "mysql", "postgresql", "postgres", "sqlite", "t-sql", "pl/sql", "oracle sql"],
    "r": [" r ", "r programming", "r language", "rstudio"],
    "golang": ["golang", "go language", "go lang"],
    "rust": ["rust", "rust lang"],
    "c++": ["c++", "cpp", "c plus plus"],
    "c#": ["c#", "csharp", "c sharp", ".net"],
    "swift": ["swift", "swiftui"],
    "kotlin": ["kotlin"],
    "scala": ["scala"],
    "julia": ["julia"],
    "matlab": ["matlab"],
    "bash scripting": ["bash", "shell scripting", "shell script", "bash scripting", "zsh"],
    "php": ["php", "laravel", "symfony"],
    "ruby": ["ruby", "rails", "ruby on rails"],

    # ML / AI
    "machine learning": ["machine learning", "ml", "supervised learning", "unsupervised learning", "classification", "regression", "clustering"],
    "deep learning": ["deep learning", "dl", "neural network", "neural networks", "ann", "cnn", "rnn", "lstm", "transformer"],
    "nlp": ["nlp", "natural language processing", "text mining", "text classification", "named entity recognition", "ner", "sentiment analysis"],
    "computer vision": ["computer vision", "cv", "image recognition", "object detection", "image segmentation", "yolo", "opencv"],
    "reinforcement learning": ["reinforcement learning", "rl", "q-learning", "policy gradient"],
    "llm": ["llm", "large language model", "gpt", "chatgpt", "openai", "gemini", "claude", "llama"],
    "prompt engineering": ["prompt engineering", "prompt design", "few-shot", "chain of thought"],
    "langchain": ["langchain", "lang chain"],
    "hugging face": ["hugging face", "huggingface", "transformers library"],
    "rag": ["rag", "retrieval augmented generation", "retrieval-augmented"],
    "fine-tuning": ["fine-tuning", "finetuning", "lora", "qlora", "peft"],
    "embeddings": ["embeddings", "word embeddings", "vector embeddings", "word2vec", "glove", "fasttext"],
    "vector databases": ["vector database", "pinecone", "weaviate", "chroma", "faiss", "qdrant"],
    "feature engineering": ["feature engineering", "feature selection", "feature extraction"],
    "model optimization": ["model optimization", "quantization", "pruning", "distillation"],

    # ML Frameworks
    "scikit-learn": ["scikit-learn", "sklearn", "scikit learn"],
    "tensorflow": ["tensorflow", "tf", "keras"],
    "pytorch": ["pytorch", "torch"],

    # Data
    "pandas": ["pandas"],
    "numpy": ["numpy", "np"],
    "data analysis": ["data analysis", "data analytics", "exploratory data analysis", "eda", "statistical analysis"],
    "data visualization": ["data visualization", "matplotlib", "seaborn", "plotly", "bokeh", "altair"],
    "statistics": ["statistics", "statistical modeling", "probability", "hypothesis testing", "bayesian"],
    "a/b testing": ["a/b testing", "ab testing", "split testing", "experimentation"],
    "etl": ["etl", "elt", "data ingestion", "data pipeline", "data transformation"],
    "data pipelines": ["data pipeline", "data pipelines", "pipeline"],
    "data warehousing": ["data warehouse", "data warehousing", "dwh", "data lake", "lakehouse"],
    "spark": ["apache spark", "spark", "pyspark"],
    "hadoop": ["hadoop", "hdfs", "mapreduce", "hive", "pig"],
    "airflow": ["apache airflow", "airflow", "workflow orchestration"],
    "kafka": ["apache kafka", "kafka", "event streaming"],
    "dbt": ["dbt", "data build tool"],
    "snowflake": ["snowflake"],
    "bigquery": ["bigquery", "big query"],
    "redshift": ["redshift", "amazon redshift"],
    "tableau": ["tableau"],
    "power bi": ["power bi", "powerbi"],
    "looker": ["looker", "looker studio"],
    "excel": ["excel", "microsoft excel", "spreadsheet", "vlookup"],
    "reporting": ["reporting", "report generation", "dashboards", "dashboard"],

    # Web / APIs
    "rest api": ["rest api", "restful api", "restful", "rest", "api design", "api development", "web api"],
    "graphql": ["graphql"],
    "fastapi": ["fastapi", "fast api"],
    "flask": ["flask"],
    "django": ["django"],
    "nodejs": ["nodejs", "node.js", "node js", "express", "expressjs"],
    "react": ["react", "reactjs", "react.js", "react js"],
    "nextjs": ["nextjs", "next.js", "next js"],
    "vuejs": ["vuejs", "vue.js", "vue js", "vue"],
    "angular": ["angular", "angularjs"],
    "html": ["html", "html5"],
    "css": ["css", "css3", "sass", "scss", "less", "tailwind", "tailwind css", "bootstrap"],
    "webpack": ["webpack", "vite", "parcel"],
    "npm": ["npm", "yarn", "pnpm", "package management"],
    "redux": ["redux", "zustand", "state management"],
    "testing": ["testing", "unit testing", "integration testing", "jest", "pytest", "unittest", "mocha", "cypress", "selenium", "test automation"],

    # Mobile
    "react native": ["react native"],
    "flutter": ["flutter", "dart"],
    "ios": ["ios", "xcode", "objective-c"],
    "android": ["android", "android studio"],
    "mobile development": ["mobile development", "mobile app", "ios development", "android development", "cross-platform"],

    # Cloud & DevOps
    "aws": ["aws", "amazon web services", "ec2", "s3", "lambda", "rds", "sagemaker", "cloudformation", "eks"],
    "azure": ["azure", "microsoft azure", "azure devops", "azure ml"],
    "gcp": ["gcp", "google cloud", "google cloud platform", "bigquery", "vertex ai"],
    "cloud services": ["cloud", "cloud computing", "cloud services", "cloud native", "serverless"],
    "docker": ["docker", "containerization", "container"],
    "kubernetes": ["kubernetes", "k8s", "helm", "kubectl"],
    "terraform": ["terraform", "infrastructure as code", "iac"],
    "ansible": ["ansible"],
    "ci/cd": ["ci/cd", "cicd", "continuous integration", "continuous deployment", "continuous delivery", "github actions", "jenkins", "gitlab ci", "circleci"],
    "linux": ["linux", "unix", "ubuntu", "centos", "rhel", "debian"],
    "git": ["git", "github", "gitlab", "bitbucket", "version control"],
    "monitoring": ["monitoring", "observability", "prometheus", "grafana", "elk", "elasticsearch", "datadog", "new relic"],
    "mlops": ["mlops", "ml ops", "model deployment", "model monitoring", "ml pipeline"],
    "devops": ["devops", "dev ops", "site reliability"],
    "devsecops": ["devsecops", "dev sec ops", "security in cicd"],
    "microservices": ["microservices", "microservice", "service mesh", "istio"],
    "api integration": ["api integration", "third-party api", "webhook", "oauth"],
    "gitops": ["gitops", "argocd", "flux"],
    "networking": ["networking", "tcp/ip", "dns", "load balancing", "cdn", "vpc"],

    # Security
    "security": ["security", "information security", "infosec", "cybersecurity"],
    "network security": ["network security", "firewall", "intrusion detection", "ids/ips"],
    "cloud security": ["cloud security", "aws security", "azure security"],
    "penetration testing": ["penetration testing", "pentest", "ethical hacking", "red team"],
    "vulnerability assessment": ["vulnerability assessment", "vulnerability scanning", "cve"],
    "incident response": ["incident response", "ir", "security incident"],
    "siem": ["siem", "splunk", "arcsight", "qradar"],
    "threat analysis": ["threat analysis", "threat intelligence", "threat modeling"],
    "compliance": ["compliance", "gdpr", "hipaa", "soc 2", "iso 27001", "pci dss"],
    "risk management": ["risk management", "risk assessment"],
    "cryptography": ["cryptography", "encryption", "pki", "tls", "ssl"],
    "identity management": ["identity management", "iam", "oauth", "saml", "sso"],
    "firewalls": ["firewall", "firewalls", "palo alto", "checkpoint"],
    "security monitoring": ["security monitoring", "soc", "security operations"],

    # Architecture & Design
    "architecture": ["architecture", "system architecture", "technical architecture"],
    "system design": ["system design", "distributed systems", "scalability", "high availability"],
    "api design": ["api design", "openapi", "swagger", "api specification"],
    "solutions design": ["solutions design", "solution design"],
    "enterprise architecture": ["enterprise architecture", "togaf", "zachman"],
    "integration patterns": ["integration patterns", "messaging patterns", "event-driven"],
    "data architecture": ["data architecture", "data modeling", "entity relationship"],

    # Databases
    "databases": ["database", "databases", "dbms", "relational database"],
    "mongodb": ["mongodb", "mongo"],
    "redis": ["redis", "caching", "cache"],
    "postgresql": ["postgresql", "postgres"],
    "elasticsearch": ["elasticsearch", "opensearch", "solr"],

    # Design tools
    "figma": ["figma"],
    "adobe xd": ["adobe xd", "adobexd", "xd"],
    "sketch": ["sketch app"],

    # Soft / Process
    "agile": ["agile", "scrum", "kanban", "sprint", "jira", "confluence"],
    "communication": ["communication", "presentation", "public speaking", "technical writing"],
    "leadership": ["leadership", "team lead", "engineering manager", "people management"],
    "mentoring": ["mentoring", "coaching", "knowledge transfer"],
    "code review": ["code review", "peer review", "pull request"],
    "stakeholder management": ["stakeholder management", "stakeholder engagement"],
    "documentation": ["documentation", "technical documentation", "wiki"],
    "problem solving": ["problem solving", "analytical thinking", "critical thinking"],
    "research": ["research", "literature review", "academic research"],
    "scientific writing": ["scientific writing", "paper writing", "publication"],
    "experimentation": ["experimentation", "experimental design", "hypothesis testing"],
    "product strategy": ["product strategy", "product vision", "product roadmap"],
    "roadmap planning": ["roadmap", "roadmap planning", "product planning"],
    "user research": ["user research", "ux research", "usability study"],
    "market analysis": ["market analysis", "market research", "competitive analysis"],
    "prioritization": ["prioritization", "backlog grooming", "feature prioritization"],
    "wireframing": ["wireframing", "wireframe", "mockup"],
    "prototyping": ["prototyping", "prototype", "rapid prototyping"],
    "usability testing": ["usability testing", "user testing"],
    "design systems": ["design system", "component library", "storybook"],
    "information architecture": ["information architecture", "ia", "site map", "taxonomy"],
    "visual design": ["visual design", "ui design", "graphic design", "typography"],
    "responsive design": ["responsive design", "mobile-first", "cross-browser"],
    "accessibility": ["accessibility", "wcag", "a11y", "aria"],
    "requirements gathering": ["requirements gathering", "business requirements", "functional requirements"],
    "process modeling": ["process modeling", "bpmn", "uml", "flowchart"],
    "financial modeling": ["financial modeling", "financial analysis", "budgeting"],
    "cost optimization": ["cost optimization", "cost management", "cloud cost"],
    "disaster recovery": ["disaster recovery", "business continuity", "backup"],
    "mathematics": ["mathematics", "linear algebra", "calculus", "optimization"],
    "jupyter": ["jupyter", "jupyter notebook", "jupyter lab"],
    "latex": ["latex", "bibtex"],
    "presentation": ["presentation", "powerpoint", "google slides"],
    "okrs": ["okrs", "okr", "kpi", "metrics"],
    "hiring": ["hiring", "recruiting", "talent acquisition"],
    "go-to-market": ["go-to-market", "gtm", "product launch"],
    "pricing": ["pricing", "monetization", "revenue model"],
    "growth": ["growth", "growth hacking", "user acquisition"],
    "firebase": ["firebase", "firestore", "realtime database"],
    "performance optimization": ["performance optimization", "profiling", "benchmarking"],
    "offline sync": ["offline sync", "offline-first", "sync"],
    "push notifications": ["push notifications", "fcm", "apns"],
    "app store deployment": ["app store", "google play", "app deployment"],
    "observability": ["observability", "tracing", "logging", "metrics"],
    "service mesh": ["service mesh", "istio", "envoy", "linkerd"],
    "serverless": ["serverless", "lambda", "cloud functions", "faas"],
    "multi-cloud": ["multi-cloud", "hybrid cloud"],
    "rbac": ["rbac", "role-based access", "access control"],
    "oauth": ["oauth", "oauth2", "openid connect", "oidc"],
    "saml": ["saml", "saml2", "sso"],
    "zero trust": ["zero trust", "ztna"],
    "sast": ["sast", "static analysis", "code scanning"],
    "dast": ["dast", "dynamic analysis"],
    "malware analysis": ["malware analysis", "reverse engineering"],
    "forensics": ["forensics", "digital forensics"],
    "erp systems": ["erp", "sap", "oracle erp", "netsuite"],
    "power bi": ["power bi", "powerbi"],
    "google analytics": ["google analytics", "ga4"],
    "product analytics": ["product analytics", "mixpanel", "amplitude", "heap"],
    "customer interviews": ["customer interview", "user interview"],
    "motion design": ["motion design", "animation", "lottie"],
    "branding": ["branding", "brand identity", "brand guidelines"],
    "academic publishing": ["academic publishing", "peer-reviewed", "arxiv"],
    "technical roadmap": ["technical roadmap", "tech strategy"],
    "performance management": ["performance management", "1:1", "career development"],
}


def _build_alias_map() -> Dict[str, str]:
    """Build a reverse map: lowercase alias -> canonical skill name."""
    alias_map = {}
    for canonical, aliases in SKILL_TAXONOMY.items():
        for alias in aliases:
            alias_map[alias.lower().strip()] = canonical
    return alias_map


_ALIAS_MAP = _build_alias_map()


def extract_skills(text: str) -> List[str]:
    """
    Extract skills from resume text using the skill taxonomy.
    Returns a deduplicated sorted list of canonical skill names.
    """
    text_lower = text.lower()
    found: Set[str] = set()

    for alias, canonical in _ALIAS_MAP.items():
        # Use word boundary matching to avoid partial matches
        # Escape special regex chars in alias
        escaped = re.escape(alias)
        # Allow alias to be surrounded by word boundaries or punctuation
        pattern = r'(?<![a-z0-9])' + escaped + r'(?![a-z0-9])'
        if re.search(pattern, text_lower):
            found.add(canonical)

    return sorted(found)


def extract_contact_info(text: str) -> Dict[str, str]:
    """Extract email and phone from resume text."""
    info = {}

    # Email
    email_match = re.search(
        r'\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b', text
    )
    if email_match:
        info["email"] = email_match.group(0)

    # Phone (various formats)
    phone_match = re.search(
        r'(\+?\d[\d\s\-().]{7,}\d)', text
    )
    if phone_match:
        raw = phone_match.group(0).strip()
        if 7 <= len(re.sub(r'\D', '', raw)) <= 15:
            info["phone"] = raw

    return info


def extract_sections(text: str) -> Dict[str, str]:
    """
    Heuristically identify resume sections (Education, Experience, Skills, etc.)
    Returns a dict of section_name -> section_text.
    """
    section_patterns = [
        r'\b(EDUCATION|ACADEMIC|QUALIFICATION)\b',
        r'\b(EXPERIENCE|EMPLOYMENT|WORK HISTORY|PROFESSIONAL BACKGROUND|PROFESSIONAL EXPERIENCE)\b',
        r'\b(SKILLS|TECHNICAL SKILLS|CORE COMPETENCIES|COMPETENCIES)\b',
        r'\b(PROJECTS?|PROJECT EXPERIENCE)\b',
        r'\b(CERTIFICATIONS?|CERTIFICATES?)\b',
        r'\b(SUMMARY|OBJECTIVE|PROFILE|ABOUT)\b',
        r'\b(PUBLICATIONS?|RESEARCH)\b',
        r'\b(AWARDS?|ACHIEVEMENTS?|HONORS?)\b',
        r'\b(LANGUAGES?)\b',
        r'\b(INTERESTS?|HOBBIES|ACTIVITIES)\b',
        r'\b(INTERNSHIPS?)\b',
    ]
    combined = '|'.join(f'({p})' for p in section_patterns)
    headers = [(m.start(), m.group(0).strip()) for m in re.finditer(combined, text, re.IGNORECASE)]

    if not headers:
        return {"FULL_TEXT": text}

    sections: Dict[str, str] = {}
    for i, (pos, header) in enumerate(headers):
        end = headers[i + 1][0] if i + 1 < len(headers) else len(text)
        section_text = text[pos:end].strip()
        key = header.upper().split()[0]
        sections[key] = section_text

    return sections


def extract_education(text: str) -> List[str]:
    """Extract degree mentions from resume text."""
    degrees = []
    degree_patterns = [
        r'\b(Ph\.?D\.?|Doctor(?:ate)?)\b',
        r'\b(M\.?S\.?|M\.?Sc\.?|Masters?|M\.?Tech\.?|MBA|M\.?Eng\.?)\b',
        r'\b(B\.?S\.?|B\.?Sc\.?|Bachelor\'?s?|B\.?Tech\.?|B\.?E\.?|BCA|BBA)\b',
        r'\b(Associate\'?s?|A\.?S\.?|A\.?A\.?)\b',
        r'\b(Diploma|Certificate)\b',
    ]
    for pattern in degree_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        degrees.extend(matches)
    return list(set(degrees))


def analyze_resume(text: str) -> Dict:
    """
    Full resume analysis pipeline.
    Returns a structured dict with all extracted information.
    """
    from core.experience import extract_experience, experience_display_label

    skills = extract_skills(text)
    contact = extract_contact_info(text)
    sections = extract_sections(text)
    education = extract_education(text)
    word_count = len(text.split())
    skill_categories = categorize_skills(skills)

    # New: section-aware experience extraction
    exp = extract_experience(text)

    return {
        "skills": skills,
        "skill_count": len(skills),
        "skill_categories": skill_categories,
        "contact": contact,
        "sections": list(sections.keys()),
        # Legacy int field kept for backward compat — now means full-time years rounded
        "years_experience": int(exp["full_time_years"]),
        # Rich experience data
        "experience": exp,
        "experience_label": experience_display_label(exp),
        "education": education,
        "word_count": word_count,
        "text": text,
    }


def categorize_skills(skills: List[str]) -> Dict[str, List[str]]:
    """Group extracted skills into broad categories."""
    categories = {
        "Programming Languages": ["python", "java", "javascript", "typescript", "sql", "r", "golang", "rust", "c++", "c#", "swift", "kotlin", "scala", "julia", "matlab", "bash scripting", "php", "ruby"],
        "AI & Machine Learning": ["machine learning", "deep learning", "nlp", "computer vision", "reinforcement learning", "llm", "prompt engineering", "langchain", "hugging face", "rag", "fine-tuning", "embeddings", "vector databases", "feature engineering", "model optimization", "scikit-learn", "tensorflow", "pytorch", "mlops"],
        "Data & Analytics": ["pandas", "numpy", "data analysis", "data visualization", "statistics", "a/b testing", "etl", "data pipelines", "data warehousing", "spark", "hadoop", "airflow", "kafka", "dbt", "snowflake", "bigquery", "redshift", "tableau", "power bi", "looker", "excel", "reporting", "jupyter"],
        "Web & APIs": ["rest api", "graphql", "fastapi", "flask", "django", "nodejs", "react", "nextjs", "vuejs", "angular", "html", "css", "webpack", "npm", "redux", "testing"],
        "Cloud & DevOps": ["aws", "azure", "gcp", "cloud services", "docker", "kubernetes", "terraform", "ansible", "ci/cd", "linux", "git", "monitoring", "devops", "devsecops", "microservices", "api integration", "gitops", "networking", "serverless"],
        "Security": ["security", "network security", "cloud security", "penetration testing", "vulnerability assessment", "incident response", "siem", "threat analysis", "compliance", "risk management", "cryptography", "identity management", "firewalls", "security monitoring", "sast", "dast", "zero trust"],
        "Mobile": ["react native", "flutter", "ios", "android", "mobile development", "firebase", "app store deployment"],
        "Architecture & Design": ["architecture", "system design", "api design", "solutions design", "enterprise architecture", "integration patterns", "data architecture", "databases", "mongodb", "redis", "postgresql", "elasticsearch"],
        "Design & Product": ["figma", "adobe xd", "sketch", "wireframing", "prototyping", "usability testing", "design systems", "information architecture", "visual design", "responsive design", "accessibility", "user research"],
        "Leadership & Process": ["agile", "communication", "leadership", "mentoring", "code review", "stakeholder management", "documentation", "problem solving", "research", "product strategy", "roadmap planning", "market analysis", "prioritization"],
    }

    result: Dict[str, List[str]] = {}
    skills_set = set(skills)
    for cat, cat_skills in categories.items():
        matched = [s for s in cat_skills if s in skills_set]
        if matched:
            result[cat] = matched

    return result
