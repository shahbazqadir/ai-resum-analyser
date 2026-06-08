import re
import os

SKILL_KEYWORDS = [
    "python", "javascript", "java", "c++", "c#", "php", "ruby", "swift", "kotlin",
    "react", "angular", "vue", "node.js", "django", "flask", "fastapi", "spring",
    "sql", "mysql", "postgresql", "mongodb", "redis", "elasticsearch",
    "html", "css", "bootstrap", "tailwind", "sass",
    "aws", "azure", "gcp", "docker", "kubernetes", "jenkins", "git", "github",
    "machine learning", "deep learning", "tensorflow", "pytorch", "scikit-learn",
    "data analysis", "pandas", "numpy", "matplotlib", "power bi", "tableau",
    "excel", "word", "powerpoint", "microsoft office",
    "project management", "agile", "scrum", "jira", "trello",
    "seo", "digital marketing", "social media", "content writing",
    "accounting", "finance", "quickbooks", "sap", "erp",
    "communication", "leadership", "teamwork", "problem solving",
    "urdu", "english", "arabic", "networking", "linux", "windows", "macos",
    "photoshop", "illustrator", "figma", "ui/ux", "graphic design",
    "android", "ios", "flutter", "react native", "mobile development",
    "cybersecurity", "ethical hacking", "penetration testing", "devops", "ci/cd",
    "rest api", "graphql", "microservices", "blockchain", "cloud computing",
    "hadoop", "spark", "big data", "nlp", "computer vision", "opencv"
]

EDUCATION_KEYWORDS = [
    "bachelor", "master", "phd", "doctorate", "matric", "intermediate", "bsc", "msc",
    "be", "btech", "mtech", "mba", "bba", "bcs", "mcs", "bs", "ms", "arts",
    "engineering", "computer science", "information technology", "software engineering",
    "business administration", "commerce", "medical", "mbbs", "fsc", "fa", "diploma",
    "degree", "university", "college", "institute", "school", "education"
]

def extract_text_from_pdf(filepath):
    try:
        import pdfplumber
        text = ""
        with pdfplumber.open(filepath) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        return text
    except ImportError:
        pass
    
    try:
        import PyPDF2
        text = ""
        with open(filepath, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                text += page.extract_text() + "\n"
        return text
    except Exception:
        pass
    
    return ""

def extract_text_from_docx(filepath):
    try:
        import docx
        doc = docx.Document(filepath)
        return "\n".join([para.text for para in doc.paragraphs])
    except Exception:
        return ""

def extract_text(filepath):
    ext = filepath.rsplit(".", 1)[-1].lower()
    
    if ext == "pdf":
        return extract_text_from_pdf(filepath)
    elif ext in ["docx", "doc"]:
        return extract_text_from_docx(filepath)
    elif ext == "txt":
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    return ""

def extract_email(text):
    pattern = r'\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b'
    emails = re.findall(pattern, text)
    return emails[0] if emails else ""

def extract_phone(text):
    patterns = [
        r'(?:\+92|0092|0)[-\s]?(?:3\d{2})[-\s]?\d{7}',
        r'(?:\+92|0092|0)[-\s]?\d{10}',
        r'\b\d{4}[-\s]?\d{7}\b',
        r'\b\d{11}\b',
        r'\+\d{1,3}[-\s]?\d{3}[-\s]?\d{3}[-\s]?\d{4}'
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group().strip()
    return ""

def extract_name(text):
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    
    name_pattern = r'^[A-Z][a-z]+(?: [A-Z][a-z]+){1,3}$'
    skip_words = {'resume', 'curriculum', 'vitae', 'cv', 'profile', 'objective', 
                  'summary', 'experience', 'education', 'skills', 'contact'}
    
    for line in lines[:15]:
        words = line.split()
        if 2 <= len(words) <= 4:
            if all(w[0].isupper() for w in words if w.isalpha()):
                if line.lower() not in skip_words:
                    if not any(skip in line.lower() for skip in skip_words):
                        return line
    
    return lines[0] if lines else "Unknown"

def extract_skills(text):
    text_lower = text.lower()
    found_skills = []
    
    for skill in SKILL_KEYWORDS:
        if skill.lower() in text_lower:
            found_skills.append(skill)
    
    return list(set(found_skills))

def extract_experience_years(text):
    text_lower = text.lower()
    
    patterns = [
        r'(\d+)\+?\s*years?\s+(?:of\s+)?(?:work\s+)?experience',
        r'experience[:\s]+(\d+)\+?\s*years?',
        r'(\d+)\+?\s*years?\s+(?:in|of)',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text_lower)
        if match:
            return int(match.group(1))
    
    year_pattern = r'\b(20\d{2})\b'
    years_found = re.findall(year_pattern, text)
    
    if len(years_found) >= 2:
        years = sorted([int(y) for y in years_found])
        span = years[-1] - years[0]
        if 0 < span <= 40:
            return min(span, 20)
    
    return 0

def extract_education(text):
    text_lower = text.lower()
    education_parts = []
    
    degree_patterns = [
        r'(bachelor[s]?\s+(?:of\s+)?(?:science|arts|engineering|commerce|computer science|business))',
        r'(master[s]?\s+(?:of\s+)?(?:science|arts|engineering|business|computer science))',
        r'(b\.?s\.?\s+(?:computer science|software engineering|it|cs))',
        r'(m\.?s\.?\s+(?:computer science|software engineering|it|cs))',
        r'(m\.?b\.?a\.?)',
        r'(b\.?b\.?a\.?)',
        r'(b\.?e\.?\s+\w+)',
        r'(phd|ph\.d\.)',
        r'(matric|secondary school)',
        r'(intermediate|hssc|fsc|fa)',
        r'(diploma\s+in\s+\w+)',
    ]
    
    for pattern in degree_patterns:
        matches = re.findall(pattern, text_lower)
        if matches:
            education_parts.extend(matches[:1])
    
    return ", ".join(education_parts) if education_parts else "Not specified"

def parse_resume(filepath):
    text = extract_text(filepath)
    
    if not text or len(text) < 50:
        filename = os.path.basename(filepath)
        name = filename.replace(".pdf", "").replace(".docx", "").replace(".txt", "").replace("_", " ").replace("-", " ")
        return {
            "name": name.title(),
            "email": "",
            "phone": "",
            "skills": [],
            "experience_years": 0,
            "education": "Could not extract",
            "raw_text": "",
            "error": "Could not extract text from file"
        }
    
    return {
        "name": extract_name(text),
        "email": extract_email(text),
        "phone": extract_phone(text),
        "skills": extract_skills(text),
        "experience_years": extract_experience_years(text),
        "education": extract_education(text),
        "raw_text": text[:500]
    }
