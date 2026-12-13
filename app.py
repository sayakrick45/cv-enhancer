"""CV Enhancer - Flask backend. Run: python app.py"""
import json
from pathlib import Path

import fitz  # PyMuPDF
import pandas as pd
import spacy
from flask import Flask, jsonify, render_template, request
from nltk.tokenize import wordpunct_tokenize  # needs no extra NLTK downloads
from spacy.matcher import PhraseMatcher

BASE = Path(__file__).parent
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB upload limit

# ---- Dataset: skill dictionary (JSON) + job roles (CSV, read with Pandas) ----
SKILLS = json.loads((BASE / "data/skills.json").read_text(encoding="utf-8"))
ROLES = pd.read_csv(BASE / "data/job_roles.csv")
ROLE_SKILLS = {row.role: row.skills.split(";") for row in ROLES.itertuples()}

# ---- spaCy: tokenizer + PhraseMatcher (case-insensitive) over the skill dictionary ----
nlp = spacy.blank("en")
matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
for skill, aliases in SKILLS.items():
    matcher.add(skill, [nlp.make_doc(a) for a in aliases])


def find_skills(text):
    """Return {skill: number_of_mentions} found in the text."""
    doc = nlp.make_doc(text)
    counts = {}
    for match_id, start, end in matcher(doc):
        name = nlp.vocab.strings[match_id]
        # "C" must not match the start of "C++" or "C#"
        if name == "C" and end < len(doc) and doc[end].text[:1] in "+#":
            continue
        counts[name] = counts.get(name, 0) + 1
    return counts


def extract_text(data):
    with fitz.open(stream=data, filetype="pdf") as pdf:
        return "\n".join(page.get_text() for page in pdf)


def error(message, code=400):
    return jsonify(error=message), code


@app.route("/")
def index():
    return render_template("index.html", roles=list(ROLE_SKILLS))


@app.errorhandler(413)
def too_large(_):
    return error("File is too large. Upload a PDF under 5 MB.", 413)


@app.post("/analyze")
def analyze():
    f = request.files.get("cv")
    if not f or not f.filename:
        return error("Choose a PDF file to upload.")
    data = f.read()
    if not f.filename.lower().endswith(".pdf") or not data.startswith(b"%PDF"):
        return error("Only valid PDF files are accepted.")
    try:
        text = extract_text(data)
    except Exception:
        return error("This PDF could not be read. Try exporting it again.")
    if len(text.strip()) < 50:
        return error("No readable text found. Scanned PDFs are not supported yet.")

    role = request.form.get("role", "")
    job_desc = request.form.get("job_description", "").strip()

    cv_skills = find_skills(text)
    jd_skills = list(find_skills(job_desc)) if job_desc else []

    if jd_skills:
        required, source = jd_skills, "your job description"
    elif role in ROLE_SKILLS:
        required, source = ROLE_SKILLS[role], role
    else:
        return error("Select a job role, or paste a job description that names skills.")

    matched = [s for s in required if s in cv_skills]
    missing = [s for s in required if s not in cv_skills]
    # Required skills mentioned only once have weak evidence on the CV
    improve = [s for s in matched if cv_skills[s] == 1]
    extra = [s for s in cv_skills if s not in required]
    percent = round(len(matched) / len(required) * 100, 1)  # matched / total * 100

    return jsonify(
        source=source, percent=percent, required=required, matched=matched,
        missing=missing, improve=improve, extra=extra,
        words=len(wordpunct_tokenize(text)),
    )


if __name__ == "__main__":
    app.run(debug=True)
