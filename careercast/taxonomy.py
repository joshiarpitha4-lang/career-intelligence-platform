"""Canonical skill/role/education taxonomy (starter; later derive from O*NET)."""

# canonical skill -> synonyms (all lowercase)
SKILLS = {
    "Python": ["python", "py", "python3"],
    "SQL": ["sql", "mysql", "postgresql", "postgres"],
    "Machine Learning": ["machine learning", "ml"],
    "Deep Learning": ["deep learning", "neural networks"],
    "Statistics": ["statistics", "statistical analysis"],
    "Data Visualization": ["data visualization", "data viz", "tableau", "power bi"],
    "Pandas": ["pandas"],
    "PyTorch": ["pytorch", "torch"],
    "TensorFlow": ["tensorflow"],
    "Java": ["java"],
    "JavaScript": ["javascript", "js", "node.js", "nodejs"],
    "React": ["react", "react.js"],
    "Docker": ["docker"],
    "Kubernetes": ["kubernetes", "k8s"],
    "AWS": ["aws", "amazon web services"],
    "REST APIs": ["rest api", "rest apis", "restful"],
    "Git": ["git", "github"],
    "System Design": ["system design"],
    "MLOps": ["mlops"],
    "Excel": ["excel", "spreadsheets"],
    "Roadmapping": ["roadmapping", "product roadmap"],
    "Agile": ["agile", "scrum"],
    "Stakeholder Management": ["stakeholder management"],
    "A/B Testing": ["a/b testing", "ab testing"],
    "Communication": ["communication", "presentation skills"],
}

ROLES = {
    "Data Scientist": ["data scientist", "data science intern"],
    "Data Analyst": ["data analyst"],
    "Software Engineer": ["software engineer", "swe", "software developer"],
    "Backend Developer": ["backend developer", "backend engineer", "back-end developer"],
    "ML Engineer": ["ml engineer", "machine learning engineer"],
    "Business Analyst": ["business analyst", "ba"],
    "Product Manager": ["product manager", "pm", "product owner"],
}

EDUCATION = {
    "Bachelor's": ["b.s.", "bs", "b.sc", "b.tech", "bachelor of science", "bachelor of technology", "bachelor's"],
    "Master's": ["m.s.", "ms", "m.sc", "m.tech", "master of science", "master of technology", "mba", "master's"],
    "PhD": ["phd", "ph.d.", "doctorate"],
}

# target careers + core skills (used for synthetic data now, skill-gap later)
CAREER_PROFILES = {
    "Data Scientist": ["Python", "SQL", "Machine Learning", "Statistics", "Pandas", "Data Visualization", "Deep Learning"],
    "Software Engineer": ["Java", "Python", "Git", "System Design", "Docker", "REST APIs", "JavaScript"],
    "Backend Developer": ["Java", "SQL", "REST APIs", "Docker", "AWS", "Git", "System Design"],
    "ML Engineer": ["Python", "PyTorch", "TensorFlow", "MLOps", "Docker", "Kubernetes", "Deep Learning", "AWS"],
    "Business Analyst": ["SQL", "Excel", "Data Visualization", "Communication", "Stakeholder Management", "Agile"],
    "Product Manager": ["Roadmapping", "Agile", "Stakeholder Management", "A/B Testing", "Communication", "Excel"],
}
SKILL_LIST = list(SKILLS)
