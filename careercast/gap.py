"""Skill gap analysis: what you have, what is missing, and how to learn it."""
from .taxonomy import CAREER_PROFILES

SUGGESTIONS = {
    "Python": "Finish a beginner Python course and build 2 small scripts.",
    "SQL": "Practice joins and group-by on a free dataset (for example with SQLite).",
    "Machine Learning": "Take an intro ML course and build a simple classifier with scikit-learn.",
    "Deep Learning": "Learn neural network basics, then train a small model with PyTorch.",
    "Statistics": "Study mean, variance, probability and hypothesis testing with examples.",
    "Data Visualization": "Make 3 dashboards or charts with Power BI, Tableau or matplotlib.",
    "Pandas": "Clean and analyze a CSV file using pandas.",
    "PyTorch": "Follow the official PyTorch beginner tutorial.",
    "TensorFlow": "Follow the TensorFlow beginner tutorial and train an image model.",
    "Java": "Build a small console app in Java to learn classes and collections.",
    "JavaScript": "Learn JavaScript basics and build a small interactive web page.",
    "React": "Build a to-do app with React.",
    "Docker": "Put one of your projects in a Docker container.",
    "Kubernetes": "Run a small app on minikube to learn pods and deployments.",
    "AWS": "Get the AWS Cloud Practitioner basics and deploy a simple app.",
    "REST APIs": "Build a small REST API (for example with FastAPI) with 3 endpoints.",
    "Git": "Learn commit, branch and pull request on GitHub.",
    "System Design": "Read about how to design a simple URL shortener, step by step.",
    "MLOps": "Learn model versioning with MLflow and simple CI checks.",
    "Excel": "Practice formulas, pivot tables and charts in Excel.",
    "Roadmapping": "Write a 3-month roadmap for a sample product.",
    "Agile": "Learn Scrum roles and run a mini sprint on a small project.",
    "Stakeholder Management": "Practice writing short status updates and meeting notes.",
    "A/B Testing": "Learn how to design a test and read the results with a simple example.",
    "Communication": "Practice a 5-minute presentation and ask for feedback.",
}


def gap_report(skills, career):
    if career not in CAREER_PROFILES:
        raise ValueError(f"Unknown career '{career}'. Choose from {list(CAREER_PROFILES)}")
    core = CAREER_PROFILES[career]
    have = [s for s in core if s in skills]
    missing = [s for s in core if s not in skills]
    return {
        "career": career,
        "skill_alignment": round(len(have) / len(core) * 100),
        "have": have,
        "missing": missing,
        "suggestions": {s: SUGGESTIONS.get(s, f"Learn {s} with a course and one small project.") for s in missing},
    }


if __name__ == "__main__":
    import json
    print(json.dumps(gap_report(["Python", "SQL", "PyTorch"], "ML Engineer"), indent=2))
