#!/usr/bin/env python3
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
errors = []
for name in ("index.html", "app.js", "styles.css", "config.js", "data/questions.json"):
    path = DIST / name
    if not path.exists() or path.stat().st_size == 0:
        errors.append(f"Mangler eller tom fil: dist/{name}")

if not errors:
    html = (DIST / "index.html").read_text(encoding="utf-8")
    for asset in ("/styles.css", "/config.js", "/app.js"):
        if asset not in html: errors.append(f"index.html refererer ikke til {asset}")
    js = (DIST / "app.js").read_text(encoding="utf-8")
    for required in ("chooseCategory", "continueAfterAnswer", "loadQuestions", "ageGroupFor"):
        if required not in js: errors.append(f"app.js mangler {required}")
    questions = json.loads((DIST / "data/questions.json").read_text(encoding="utf-8"))
    if len(questions) != 1000: errors.append(f"Produktionsbuild har {len(questions)} spørgsmål")
    if re.search(r"@supabase|react|vite", js, re.I): errors.append("app.js har en uventet pakkereference")

if errors:
    print("STATISK KONTROL FEJLEDE")
    for error in errors: print("-", error)
    sys.exit(1)
print("STATISK KONTROL OK")
print("- Alle produktionsfiler findes")
print("- 1.000 spørgsmål er med i buildet")
print("- Quizflowets kernefunktioner er til stede")
