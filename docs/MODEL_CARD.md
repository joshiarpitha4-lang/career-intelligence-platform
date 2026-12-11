---
tags:
  - tabular-classification
  - career-prediction
  - scikit-learn
  - xgboost
metrics:
  - f1
  - accuracy
---

# Model card: CareerCast career classifier

## Model details
- Task: predict the best-fitting career from a person's skills, education and years of experience.
- Models compared: Logistic Regression (baseline), Random Forest, XGBoost. The one with the best macro F1 is saved and used.
- Input: 29 numbers. 25 skill flags (0 or 1), years of experience (scaled), 3 education flags.
- Output: a probability for each of 6 careers.
- Tuning: GridSearchCV with 5-fold cross-validation, scored by macro F1.
- Extra pieces: a rule-based resume parser (spaCy EntityRuler) and Sentence-BERT skill embeddings (all-MiniLM-L6-v2, fine-tuned on synonym pairs). The embeddings are evaluated on their own and are not yet inputs to the classifier.

## Results (on the synthetic test split)
| Model | Macro F1 | Top-5 recall |
|---|---|---|
| Logistic Regression | 0.885 | 1.000 |
| Random Forest | 0.890 | 1.000 |
| XGBoost | 0.890 | 1.000 |

- First baseline (Milestone 1): Top-1 accuracy 89.3%, Top-3 accuracy 99.3%.
- Resume parser on 200 synthetic resumes: precision 100%, recall 98.2%.
- Skill embeddings: share of synonym pairs with cosine similarity of 0.85 or more went from 11.5% to 88.5% after fine-tuning (tested on the same pairs it learned).

## Intended use
Learning project and demo. Career ideas and skill gap tips for students.

## Not intended for
Hiring, ranking or judging real people. Making life decisions without other advice.

## Limits
- Trained only on synthetic data (see the dataset card), so real-world scores will be lower.
- Only 6 careers. Top-5 recall is 100% mostly because only 6 careers exist.
- Certifications are stored but not used.
- No confidence intervals yet. "Confidence" is the model's probability.
- The resume parser only finds skills from its fixed list.

## How to use
```python
from careercast.recommend import recommend
recommend(["Python", "SQL", "Machine Learning"], "Master's", 3, k=5)
```

## Author and license
Add your name, course and license here before publishing.
