"""Entity-level precision/recall of the parser on synthetic resumes (target precision >= 90%)."""
import random
from .data import make_resume_text
from .parser import parse_resume
from .taxonomy import CAREER_PROFILES, ROLES, EDUCATION


def main(n=200, seed=1):
    rng = random.Random(seed)
    tp = fp = fn = 0
    for _ in range(n):
        role = rng.choice(list(ROLES))
        career = rng.choice(list(CAREER_PROFILES))
        gold = set(rng.sample(CAREER_PROFILES[career], rng.randint(3, 5)))
        edu = rng.choice(list(EDUCATION))
        text = make_resume_text(sorted(gold), role, edu, rng.randint(1, 10), rng)
        got = set(parse_resume(text)["skills"])
        tp += len(got & gold); fp += len(got - gold); fn += len(gold - got)
    print(f"Skill precision {tp/(tp+fp):.1%} | recall {tp/(tp+fn):.1%} on {n} resumes")


if __name__ == "__main__":
    main()
