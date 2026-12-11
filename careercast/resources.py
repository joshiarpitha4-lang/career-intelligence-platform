"""Learning links for every skill. Links were written from memory and could not be opened while building,
so if a page has moved, use the search links shown next to them."""
from urllib.parse import quote_plus

RESOURCES = {
    "Python": [("Python official tutorial", "https://docs.python.org/3/tutorial/"), ("Kaggle: Python", "https://www.kaggle.com/learn/python")],
    "SQL": [("Kaggle: Intro to SQL", "https://www.kaggle.com/learn/intro-to-sql"), ("SQLBolt", "https://sqlbolt.com/")],
    "Machine Learning": [("Kaggle: Intro to Machine Learning", "https://www.kaggle.com/learn/intro-to-machine-learning"), ("scikit-learn user guide", "https://scikit-learn.org/stable/user_guide.html")],
    "Deep Learning": [("Kaggle: Intro to Deep Learning", "https://www.kaggle.com/learn/intro-to-deep-learning")],
    "Statistics": [("Khan Academy: Statistics and probability", "https://www.khanacademy.org/math/statistics-probability")],
    "Data Visualization": [("Kaggle: Data Visualization", "https://www.kaggle.com/learn/data-visualization")],
    "Pandas": [("Kaggle: Pandas", "https://www.kaggle.com/learn/pandas")],
    "PyTorch": [("PyTorch tutorials", "https://pytorch.org/tutorials/")],
    "TensorFlow": [("TensorFlow tutorials", "https://www.tensorflow.org/tutorials")],
    "Java": [("Dev.java: Learn Java", "https://dev.java/learn/"), ("W3Schools: Java", "https://www.w3schools.com/java/")],
    "JavaScript": [("javascript.info", "https://javascript.info/"), ("MDN: JavaScript", "https://developer.mozilla.org/en-US/docs/Web/JavaScript")],
    "React": [("React: Learn", "https://react.dev/learn")],
    "Docker": [("Docker: Get started", "https://docs.docker.com/get-started/")],
    "Kubernetes": [("Kubernetes basics", "https://kubernetes.io/docs/tutorials/kubernetes-basics/")],
    "AWS": [("AWS training", "https://aws.amazon.com/training/")],
    "REST APIs": [("FastAPI tutorial", "https://fastapi.tiangolo.com/tutorial/"), ("RESTful API guide", "https://restfulapi.net/")],
    "Git": [("Pro Git book", "https://git-scm.com/book/en/v2")],
    "System Design": [("System Design Primer", "https://github.com/donnemartin/system-design-primer")],
    "MLOps": [("ml-ops.org", "https://ml-ops.org/"), ("MLflow docs", "https://mlflow.org/docs/latest/")],
    "Excel": [("Microsoft Excel help", "https://support.microsoft.com/en-us/excel")],
    "Roadmapping": [("ProductPlan: Learn", "https://www.productplan.com/learn/")],
    "Agile": [("The Scrum Guide", "https://scrumguides.org/")],
    "Stakeholder Management": [],
    "A/B Testing": [],
    "Communication": [],
}


def links_for(skill):
    """Curated links plus two search links that always work."""
    q = quote_plus(skill)
    return RESOURCES.get(skill, []) + [
        ("Search YouTube", f"https://www.youtube.com/results?search_query={quote_plus(skill + ' tutorial for beginners')}"),
        ("Search Coursera", f"https://www.coursera.org/search?query={q}"),
    ]


def links_markdown(skill):
    return "**Learn from:** " + " | ".join(f"[{title}]({url})" for title, url in links_for(skill))
