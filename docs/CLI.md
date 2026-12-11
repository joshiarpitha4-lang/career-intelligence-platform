# CareerCast command line

Run any command with `python -m careercast <command>` (or just `careercast <command>` if the Python Scripts folder is on your PATH).

| Command | What it does | Example |
|---|---|---|
| `profile` | Makes a profile file from skills or a `.txt` resume | `python -m careercast profile --name Sam --skills "python,sql" --education "Master's" --years 3 --out user.json` |
| `predict` | Predicts the best career | `python -m careercast predict --profile user.json` |
| `recommend` | Top-K careers with confidence, skill alignment and missing skills | `python -m careercast recommend --profile user.json --k 5` |
| `gap-report` | Skills you have and miss for one career, with tips | `python -m careercast gap-report --profile user.json --career "Data Scientist"` |
| `export` | Saves the roadmap as CSV or PDF | `python -m careercast export --profile user.json --format pdf --out roadmap.pdf` |
| `benchmark` | Times a batch prediction | `python -m careercast benchmark --n 1000` |

Use `--resume resume.txt` with `profile` to read skills, education and years from a resume.
If something is wrong (for example an unknown skill), the command prints `Error: ...` and exits with code 1.

The model is loaded from `reports/best_model.joblib`. Set the environment variable `CAREERCAST_MODEL` to use another file.
If no model file exists, a quick Random Forest is trained automatically.
