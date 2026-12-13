# CV Enhancer

A Flask web app that reads a PDF CV, detects technical skills, and compares them with the skills required for a chosen job role.

## Tech stack
Flask, PyMuPDF, spaCy, NLTK, Pandas, HTML/CSS/JavaScript

## Setup

1. Create and activate a virtual environment:

```
python -m venv venv
venv\Scripts\activate
```

On Mac/Linux, activate with `source venv/bin/activate`.

2. Install the packages:

```
pip install -r requirements.txt
```

3. Run the app:

```
python app.py
```

4. Open http://127.0.0.1:5000 in your browser.

## Customising
- Edit `data/job_roles.csv` to add or change job roles and their required skills.
- Edit `data/skills.json` to add skills and their aliases.
