#!/usr/bin/env python3
import json
import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"

# Enkel .env-understøttelse uden eksterne pakker. Eksisterende miljøvariabler vinder.
env_file = ROOT / ".env"
if env_file.exists():
    for raw_line in env_file.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("\"'"))

if DIST.exists(): shutil.rmtree(DIST)
(DIST / "data").mkdir(parents=True)

for name in ("index.html", "app.js", "styles.css"):
    shutil.copy2(ROOT / name, DIST / name)
shutil.copy2(ROOT / "data" / "questions.json", DIST / "data" / "questions.json")

config = {
    "supabaseUrl": os.getenv("VITE_SUPABASE_URL", ""),
    "supabaseAnonKey": os.getenv("VITE_SUPABASE_ANON_KEY", ""),
}
config_text = "window.FAMILIEQUIZ_CONFIG = " + json.dumps(config, ensure_ascii=False) + ";\n"
(DIST / "config.js").write_text(config_text, encoding="utf-8")
print(f"Byggede statisk app i {DIST}")
print("Supabase-konfiguration:", "aktiv" if all(config.values()) else "lokal fallback")
