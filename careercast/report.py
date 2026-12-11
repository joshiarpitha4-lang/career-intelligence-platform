"""Export recommendations + skill gaps as CSV or PDF."""
import io

import pandas as pd

from .gap import gap_report
from .recommend import recommend


def build_rows(skills, education, years, k=5):
    rows = []
    for i, r in enumerate(recommend(skills, education, years, k), 1):
        gap = gap_report(skills, r["career"])
        first = next(iter(gap["suggestions"].items()), None)
        rows.append({
            "rank": i, "career": r["career"], "confidence": r["confidence"],
            "skill_alignment": r["skill_alignment"], "missing_skills": r["missing_skills"],
            "next_step": f"{first[0]}: {first[1]}" if first else "You have all core skills.",
        })
    return rows


def to_csv_bytes(rows):
    df = pd.DataFrame(rows)
    df["missing_skills"] = df["missing_skills"].apply(lambda m: "; ".join(m))
    return df.to_csv(index=False).encode("utf-8")


def to_pdf_bytes(name, rows):
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    w, h = A4
    y = h - 50
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, y, f"CareerCast skill roadmap for {name}")
    y -= 30
    for r in rows:
        lines = [
            f"{r['rank']}. {r['career']} - confidence {r['confidence']:.0%}, skill alignment {r['skill_alignment']:.0%}",
            "   Missing: " + (", ".join(r["missing_skills"]) or "none"),
            "   Next step: " + r["next_step"],
        ]
        if y < 110:
            c.showPage()
            y = h - 50
        for j, line in enumerate(lines):
            c.setFont("Helvetica-Bold" if j == 0 else "Helvetica", 11 if j == 0 else 10)
            c.drawString(50, y, line[:105])
            y -= 15
        y -= 10
    c.save()
    return buf.getvalue()


def to_cohort_pdf_bytes(n, avg_conf, avg_align, distribution, top_missing):
    """One-page cohort summary for institutions."""
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    w, h = A4
    y = h - 50
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, y, "CareerCast cohort report")
    y -= 28
    c.setFont("Helvetica", 11)
    for line in (f"Students: {n}", f"Average confidence: {avg_conf:.0%}", f"Average skill alignment: {avg_align:.0%}"):
        c.drawString(50, y, line)
        y -= 16
    for title, data in (("Predicted careers", distribution), ("Most common missing skills", top_missing)):
        y -= 12
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, y, title)
        y -= 18
        c.setFont("Helvetica", 11)
        for name, count in data.items():
            if y < 60:
                c.showPage()
                y = h - 50
                c.setFont("Helvetica", 11)
            c.drawString(60, y, f"{name}: {count}")
            y -= 15
    c.save()
    return buf.getvalue()
