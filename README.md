# Familiequiz

En mobilvenlig quizmaster til en fysisk spilleplade. Appen har seks farvekategorier, 2–6 spillere og aldersbestemte spørgsmål fra 8 år og opefter.

## Det aftalte spilflow

- Opret spillere med navn og alder (minimum 8 år).
- Vælg aktiv spiller og derefter farve/kategori.
- Appen vælger et tilfældigt spørgsmål til spillerens aldersgruppe.
- **Korrekt svar:** samme spiller fortsætter og vælger næste farve.
- **Forkert svar:** appen går til spiller-valget. Den vælger aldrig automatisk næste spiller.
- En spiller får ikke samme spørgsmål igen, før den relevante kategori-/alderspulje er brugt.
- Der styres ikke brikker, oste eller felter; den fysiske spilleplade bestemmer spillet.

## Spørgsmålsbank

`data/questions.json` indeholder præcis 1.000 spørgsmål:

| Kategori | 8–9 | 10–12 | 13–15 | 16+ | I alt |
|---|---:|---:|---:|---:|---:|
| Verden | 42 | 42 | 33 | 50 | 167 |
| Natur & dyr | 42 | 42 | 34 | 50 | 168 |
| Videnskab & teknik | 42 | 42 | 33 | 50 | 167 |
| Film, spil & bøger | 42 | 42 | 34 | 50 | 168 |
| Historie | 41 | 41 | 33 | 50 | 165 |
| Sjov & blandet | 41 | 41 | 33 | 50 | 165 |
| **I alt** | **250** | **250** | **200** | **300** | **1.000** |

Hvert spørgsmål har unikt ID, kategori, aldersgruppe, minimumsalder, sværhedsgrad 1–3, fire svarmuligheder, facit, forklaring og emoji. Banken genereres deterministisk af `scripts/generate_questions.py` og kontrolleres af `scripts/validate_questions.py`.

Validatoren kontrollerer struktur, fordeling, unikke spørgsmål/svar og gyldige facitindeks. Før en bred offentlig lancering bør banken desuden gennemgå en redaktionel faktakontrol og en spiltest med børn i de enkelte aldersgrupper.

## Kør lokalt

Krav: Python 3.10+. Node.js er kun nødvendigt til Supabase-import via `npm run seed:supabase`.

```bash
npm run check
npm run dev
```

Åbn `http://localhost:5173`. Uden Supabase-konfiguration bruger appen automatisk den lokale spørgebank.

## Opret Supabase-backend

1. Opret et nyt Supabase-projekt.
2. Åbn **SQL Editor**, indsæt `supabase/schema.sql`, og kør scriptet.
3. Kopiér `.env.example` til `.env`.
4. Udfyld de to servervariabler lokalt:

```dotenv
SUPABASE_URL=https://DIT-PROJEKT.supabase.co
SUPABASE_SERVICE_ROLE_KEY=DIN-SERVICE-ROLE-KEY
```

5. Importér banken:

```bash
npm run seed:supabase
```

Importen bruger `upsert`, så den kan køres igen. Service role-nøglen må **aldrig** lægges i Git, Vercel eller klientkode.

6. Udfyld browserens offentlige variabler i `.env`:

```dotenv
VITE_SUPABASE_URL=https://DIT-PROJEKT.supabase.co
VITE_SUPABASE_ANON_KEY=DIN-ANON-KEY
```

Genstart `npm run dev`. Ved lokal udvikling kan værdierne også indsættes i `config.js`. Nederst på startskærmen står nu `Supabase`. Hvis Supabase er tom eller utilgængelig, falder appen sikkert tilbage til den lokale bank.

## Udgiv på Vercel

1. Læg mappen i et GitHub-repository.
2. Importér repository'et i Vercel som et almindeligt webprojekt.
3. Tilføj `VITE_SUPABASE_URL` og `VITE_SUPABASE_ANON_KEY` under **Project Settings → Environment Variables**.
4. Deploy. Build command er `python3 scripts/build_static.py`, og output directory er `dist` (begge er allerede angivet i `vercel.json`).

`vercel.json` angiver build/output og caching af den lokale fallback-bank.

## Sikkerhedsmodel

- Supabase RLS er slået til.
- Anonyme og loggede brugere kan kun læse spørgsmål.
- Browseren kan ikke indsætte, rette eller slette spørgsmål.
- Service role bruges kun af den lokale importkommando.
- Første version har bevidst intet login og gemmer ingen persondata i databasen.

## Nyttige kommandoer

```bash
npm run generate:questions   # genskab questions.json
npm run validate:questions   # kontroller antal, fordeling og datastruktur
npm run build                # produktionsbuild
npm run check                # valider bank og byg app
npm run seed:supabase        # importer/opdater banken i Supabase
```
