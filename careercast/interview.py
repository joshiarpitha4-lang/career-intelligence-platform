"""Sample interview questions (written for this project, not taken from real company interviews)."""

QUESTIONS = {
    "Data Scientist": [
        ("What is the difference between supervised and unsupervised learning?", "Define both, give one example each (classification vs clustering)."),
        ("How do you handle missing values in a dataset?", "Drop, fill with mean or median, or model it. Say how you choose and what can go wrong."),
        ("What is overfitting and how do you reduce it?", "The model memorizes training data. Mention more data, a simpler model, regularization, cross-validation."),
        ("Why is accuracy not always a good score?", "Imbalanced classes. Mention precision, recall and F1."),
        ("Explain a p-value in simple words.", "The chance of seeing this result if there is no real effect. It is not the chance the idea is true."),
        ("Walk me through a data project from start to end.", "Question, data, cleaning, features, model, check, result, what you would improve."),
    ],
    "Software Engineer": [
        ("What is the difference between a list and a set?", "Order, duplicates, lookup speed."),
        ("Explain Big O notation with an example.", "How time grows with input size. Compare a loop with a nested loop."),
        ("What happens when you type a URL in the browser?", "DNS, connection, request, response, rendering. Keep it in steps."),
        ("How do you use Git in a team?", "Branches, commits, pull requests, review, merge conflicts."),
        ("What makes code easy to maintain?", "Clear names, small functions, tests, comments only where needed."),
        ("Describe a bug you fixed.", "How you found it, the cause, the fix, how you stopped it coming back."),
    ],
    "Backend Developer": [
        ("What is a REST API?", "Resources, HTTP methods, status codes, stateless."),
        ("What is the difference between an inner join and a left join?", "Which rows each keeps. Use a small example."),
        ("How would you make an API faster?", "Indexes, caching, fewer queries, pagination."),
        ("What is authentication vs authorization?", "Who you are vs what you may do."),
        ("What is Docker and why use it?", "Same environment everywhere. Image vs container."),
        ("How would you design a URL shortener?", "Id generation, storage, redirect, scale and limits."),
    ],
    "ML Engineer": [
        ("How is an ML Engineer different from a Data Scientist?", "Focus on putting models into use: pipelines, serving, monitoring."),
        ("How do you deploy a model?", "Save the model, wrap it in an API, container, versioning, monitoring."),
        ("What is model drift and how do you spot it?", "Data or behavior changes over time. Track inputs and scores."),
        ("What is MLOps?", "Versioning, testing, CI/CD and monitoring for ML systems."),
        ("How do you speed up training or inference?", "Batching, smaller models, better hardware, caching."),
        ("What is the difference between PyTorch and TensorFlow?", "Both build neural networks. Compare style and tools, and be honest about your experience."),
    ],
    "Business Analyst": [
        ("How do you gather requirements?", "Interviews, workshops, documents. Confirm and write them down."),
        ("How do you handle a stakeholder who keeps changing requirements?", "Listen, show the impact on time and cost, agree on a change process."),
        ("What SQL would you use to find the top 5 customers by sales?", "GROUP BY, SUM, ORDER BY, LIMIT."),
        ("What chart would you use to show sales over time?", "A line chart. Explain why and what to avoid."),
        ("What is the difference between a KPI and a metric?", "A KPI is tied to a goal."),
        ("Tell me about a time your analysis changed a decision.", "Situation, what you found, what changed."),
    ],
    "Product Manager": [
        ("How do you decide what to build first?", "Impact, effort, user need, a simple scoring method."),
        ("How do you measure the success of a feature?", "Pick a goal metric before launch and compare after."),
        ("What is an A/B test?", "Two versions, random users, compare a metric, enough sample size."),
        ("How do you work with engineers and designers?", "Clear problem, shared goals, listen to limits."),
        ("Describe a product you love and how you would improve it.", "User, problem, one improvement, how to measure it."),
        ("What is a product roadmap?", "A plan of goals over time. It can change as you learn."),
    ],
}

GENERAL = [
    ("Tell me about yourself.", "Two minutes: who you are, what you built, what you want next."),
    ("Why do you want this role?", "Link your skills and interests to the role. Be specific."),
    ("Tell me about a time you worked in a team and faced a problem.", "Use Situation, Task, Action, Result."),
    ("What is your biggest weakness?", "A real one, and what you are doing to improve it."),
    ("Describe a time you learned something new quickly.", "What it was, how you learned it, what you made."),
    ("Do you have any questions for us?", "Ask about the team, how success is measured, how you will learn."),
]


def skill_question(skill):
    return (f"What is {skill}, and how would you use it in a small project?",
            "Explain it in one line, give one real example, and mention one limit or trade-off.")
