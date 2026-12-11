---
pretty_name: CareerCast synthetic career profiles
task_categories:
  - tabular-classification
language:
  - en
size_categories:
  - 1K<n<10K
tags:
  - synthetic
  - careers
  - skills
---

# Dataset card: CareerCast synthetic career profiles

## What it is
A made-up (synthetic) table of people. Each row has a list of skills, an education level, years of experience and one career label. It is created by code (`careercast/data.py`, function `make_dataset`), not collected from real people.

## How the rows are made
1. Pick one of 6 careers at random: Data Scientist, Software Engineer, Backend Developer, ML Engineer, Business Analyst, Product Manager.
2. Take 3 or more of that career's core skills.
3. Add 0 to 4 random skills from the full list of 25 skills (this makes careers overlap).
4. In 30% of rows, remove up to 2 skills (this makes the task harder).
5. Pick a random education level (Bachelor's, Master's, PhD) and random years of experience from 0 to 12.

Model training uses 3,000 to 4,000 rows, split 80% for training and 20% for testing.

## Columns
- `skills`: list of standard skill names
- `education`: Bachelor's, Master's or PhD
- `years_experience`: number from 0 to 12
- `career`: the label to predict

## Limits and warnings
- It is not real data. Scores on it look better than they would on real people.
- Only 6 careers and 25 skills.
- Careers are about equally common, which real life is not.
- Do not use it to judge real people.
- The plan mentions O*NET, LinkedIn and SemEval data. They are not used yet.

## Skill list
Python, SQL, Machine Learning, Deep Learning, Statistics, Data Visualization, Pandas, PyTorch, TensorFlow, Java, JavaScript, React, Docker, Kubernetes, AWS, REST APIs, Git, System Design, MLOps, Excel, Roadmapping, Agile, Stakeholder Management, A/B Testing, Communication.
