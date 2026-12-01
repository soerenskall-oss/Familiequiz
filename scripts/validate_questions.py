#!/usr/bin/env python3
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "data" / "questions.json"
EXPECTED_MATRIX = {
    "world": {"8-9": 42, "10-12": 42, "13-15": 33, "16+": 50},
    "nature": {"8-9": 42, "10-12": 42, "13-15": 34, "16+": 50},
    "science": {"8-9": 42, "10-12": 42, "13-15": 33, "16+": 50},
    "culture": {"8-9": 42, "10-12": 42, "13-15": 34, "16+": 50},
    "history": {"8-9": 41, "10-12": 41, "13-15": 33, "16+": 50},
    "fun": {"8-9": 41, "10-12": 41, "13-15": 33, "16+": 50},
}
REQUIRED = {"id", "category", "ageGroup", "minAge", "difficulty", "question", "options", "correctIndex", "explanation", "emoji"}

errors = []
try:
    data = json.loads(PATH.read_text(encoding="utf-8"))
except Exception as exc:
    print(f"UGYLDIG JSON: {exc}")
    sys.exit(1)

if len(data) != 1000:
    errors.append(f"Forventede 1000 spørgsmål, fandt {len(data)}")

ids = [q.get("id") for q in data]
texts = [q.get("question") for q in data]
if len(set(ids)) != len(ids): errors.append("ID'er er ikke unikke")
if len(set(texts)) != len(texts): errors.append("Spørgsmålstekster er ikke unikke")

matrix = Counter((q.get("category"), q.get("ageGroup")) for q in data)
for category, ages in EXPECTED_MATRIX.items():
    for age, expected in ages.items():
        actual = matrix[(category, age)]
        if actual != expected:
            errors.append(f"{category}/{age}: forventede {expected}, fandt {actual}")

for i, q in enumerate(data, start=1):
    prefix = f"Række {i} ({q.get('id', '?')})"
    missing = REQUIRED - set(q)
    if missing: errors.append(f"{prefix}: mangler {sorted(missing)}")
    options = q.get("options")
    if not isinstance(options, list) or len(options) != 4:
        errors.append(f"{prefix}: skal have fire svar")
        continue
    if len(set(options)) != 4: errors.append(f"{prefix}: svar er ikke unikke")
    answer = q.get("correctIndex")
    if not isinstance(answer, int) or not 0 <= answer <= 3: errors.append(f"{prefix}: ugyldig correctIndex")
    if q.get("difficulty") not in (1, 2, 3): errors.append(f"{prefix}: ugyldig sværhedsgrad")
    if not str(q.get("explanation", "")).strip(): errors.append(f"{prefix}: mangler forklaring")
    if re.search(r"Ingen af de andre|Alle de andre|Det kan ikke afgøres", " | ".join(map(str, options))):
        errors.append(f"{prefix}: har generisk fyldsvar")

if errors:
    print("VALIDERING FEJLEDE")
    for error in errors[:100]: print(f"- {error}")
    if len(errors) > 100: print(f"... samt {len(errors)-100} flere")
    sys.exit(1)

print("VALIDERING OK")
print(f"- {len(data)} unikke spørgsmål")
print(f"- Kategorier: {dict(Counter(q['category'] for q in data))}")
print(f"- Aldersgrupper: {dict(Counter(q['ageGroup'] for q in data))}")
print("- Fire unikke svar, gyldige facitindeks og forklaring på alle spørgsmål")
