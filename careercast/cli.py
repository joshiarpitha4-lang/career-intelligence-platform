"""Command line interface.  Run:  python -m careercast <command> --help"""
import argparse
import json
import sys
from pathlib import Path

from . import __version__


def _load_profile(path):
    from .profile import UserProfile
    return UserProfile(**json.loads(Path(path).read_text(encoding="utf-8")))


def cmd_profile(a):
    from .profile import UserProfile
    skills = [s.strip() for s in a.skills.split(",") if s.strip()] if a.skills else []
    edu, years = a.education, a.years
    if a.resume:
        from .parser import parse_resume
        parsed = parse_resume(Path(a.resume).read_text(encoding="utf-8", errors="ignore"))
        skills = sorted(set(skills) | set(parsed["skills"]))
        if parsed["education"]:
            edu = parsed["education"][0]
        if parsed["years_experience"]:
            years = parsed["years_experience"]
    prof = UserProfile(name=a.name, skills=skills, education_level=edu, years_experience=years)
    Path(a.out).write_text(prof.model_dump_json(indent=2), encoding="utf-8")
    print(f"Saved profile to {a.out}")
    print(prof.model_dump_json(indent=2))


def cmd_predict(a):
    from .recommend import predict
    p = _load_profile(a.profile)
    print(json.dumps(predict(p.skills, p.education_level, p.years_experience), indent=2))


def cmd_recommend(a):
    from .recommend import recommend
    p = _load_profile(a.profile)
    print(json.dumps(recommend(p.skills, p.education_level, p.years_experience, a.k), indent=2))


def cmd_gap(a):
    from .gap import gap_report
    p = _load_profile(a.profile)
    print(json.dumps(gap_report(p.skills, a.career), indent=2))


def cmd_export(a):
    from .report import build_rows, to_csv_bytes, to_pdf_bytes
    p = _load_profile(a.profile)
    rows = build_rows(p.skills, p.education_level, p.years_experience)
    out = a.out or f"careercast_roadmap.{a.format}"
    data = to_csv_bytes(rows) if a.format == "csv" else to_pdf_bytes(p.name, rows)
    Path(out).write_bytes(data)
    print(f"Saved {out}")


def cmd_benchmark(a):
    from .batch import benchmark
    secs = benchmark(a.n)
    print(f"{a.n} profiles predicted in {secs:.2f} seconds (goal: under 240 seconds)")


def build_parser():
    ap = argparse.ArgumentParser(prog="careercast", description="CareerCast: career path prediction")
    ap.add_argument("--version", action="version", version=f"careercast {__version__}")
    sub = ap.add_subparsers(dest="command", required=True)

    p = sub.add_parser("profile", help="create a profile file (from skills or a .txt resume)")
    p.add_argument("--name", default="anonymous")
    p.add_argument("--skills", help='comma separated, e.g. "python,sql"')
    p.add_argument("--resume", help="path to a .txt resume")
    p.add_argument("--education", default="Bachelor's")
    p.add_argument("--years", type=float, default=0.0)
    p.add_argument("--out", default="user.json")
    p.set_defaults(func=cmd_profile)

    p = sub.add_parser("predict", help="predict the best career")
    p.add_argument("--profile", required=True)
    p.set_defaults(func=cmd_predict)

    p = sub.add_parser("recommend", help="Top-K careers with confidence and skill alignment")
    p.add_argument("--profile", required=True)
    p.add_argument("--k", type=int, default=5)
    p.set_defaults(func=cmd_recommend)

    p = sub.add_parser("gap-report", help="skills you have and miss for a career")
    p.add_argument("--profile", required=True)
    p.add_argument("--career", required=True)
    p.set_defaults(func=cmd_gap)

    p = sub.add_parser("export", help="save the roadmap as CSV or PDF")
    p.add_argument("--profile", required=True)
    p.add_argument("--format", choices=["csv", "pdf"], default="csv")
    p.add_argument("--out")
    p.set_defaults(func=cmd_export)

    p = sub.add_parser("benchmark", help="time a batch prediction")
    p.add_argument("--n", type=int, default=1000)
    p.set_defaults(func=cmd_benchmark)
    return ap


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        args.func(args)
    except Exception as e:  # show a clean message instead of a long traceback
        print(f"Error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
