# Familiequiz 1.2.0

En mobilvenlig quizmaster til en fysisk spilleplade. Appen har seks farvekategorier, 2–6 spillere og aldersbestemte spørgsmål fra 8 år og opefter.

## Udgivelsesstatus

- Appen er forbundet til Supabase-projektet `ruggvkhcyyqwpltwirlp` med projektets offentlige publishable key.
- Databasen er importeret med 1.000 spørgsmål og har offentlig læseadgang via RLS.
- Produktionsbuildet indeholder fortsat den lokale bank som automatisk reserve.
- Projektet kan nu lægges i GitHub og importeres direkte i Vercel; Supabase-variablerne er allerede indbygget som offentlige standardværdier.
- Databasens farvekoder (`blue`, `green`, `red`, `yellow`, `purple`, `orange`) oversættes i klienten til appens kategori-id'er.
- Startskærmen har nu rigtige standardværdier for `Marius` og `Far`; de vises ikke længere som tomme placeholders. Derfor er **Start spillet** aktiv, så snart spørgebanken er indlæst.
- Spørgsmålsbanken indeholder ingen rene matematikspørgsmål. Der er præcis ét anvendt regnespørgsmål om Ohms lov.
- De tidligere vage historieformuleringer som “hvor forbindes … især med?” er erstattet af konkrete spørgsmål om sted og hændelse.
- Sværhedsgraden bruges fortsat internt, men vises ikke længere som stjerner eller anden markering på spørgsmålet.
- Et svar markeres først, når brugeren vælger det. Hover-effekten er begrænset til enheder med rigtig mus, så en tidligere berøring ikke ser ud som et forhåndsvalgt svar på mobil og iPad.
- Appen kvalitetskontrollerer Supabase-banken. Hvis databasen endnu har den gamle bank, bruges den nye lokale bank automatisk, indtil `supabase/update_questions.sql` er kørt.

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

Hvert spørgsmål har unikt ID, kategori, aldersgruppe, minimumsalder, intern sværhedsgrad 1–3, fire svarmuligheder, facit, forklaring og emoji. Banken genereres deterministisk af `scripts/generate_questions.py` og kontrolleres af `scripts/validate_questions.py`.

Validatoren kontrollerer struktur, fordeling, unikke spørgsmål/svar, gyldige facitindeks, fravær af rene matematikspørgsmål, højst ét spørgsmål om Ohms lov og fravær af vage associationsformuleringer. Før en bred offentlig lancering bør banken desuden gennemgå en redaktionel faktakontrol og en spiltest med børn i de enkelte aldersgrupper.

## Kør lokalt

Krav: Python 3.10+. Node.js er kun nødvendigt til Supabase-import via `npm run seed:supabase`.

```bash
npm run check
npm run dev
```

Åbn `http://localhost:5173`. Uden Supabase-konfiguration bruger appen automatisk den lokale spørgebank.

## Supabase-forbindelse

Den aktive forbindelse er allerede sat i `config.js` og som sikre, offentlige standardværdier i `scripts/build_static.py`:

```dotenv
VITE_SUPABASE_URL=https://ruggvkhcyyqwpltwirlp.supabase.co
VITE_SUPABASE_PUBLISHABLE_KEY=sb_publishable_...
```

En publishable key må ligge i browserkode. Adgangen begrænses af Supabase RLS, og appen kan kun læse spørgsmål. Miljøvariabler med samme navne kan bruges til at overskrive standarderne ved et senere projektskifte.

Databasen bruger farver som kategori-id'er, mens den lokale bank bruger semantiske id'er. `app.js` oversætter automatisk mellem de to formater.

### Opdatér den aktive database til version 1.2.0

Den nemmeste metode kræver ingen secret key:

1. Åbn Supabase **SQL Editor**.
2. Åbn `supabase/update_questions.sql` fra projektpakken.
3. Kopiér hele filen ind i editoren, og tryk **Run**.
4. Kontrolresultatet nederst skal vise `1000`, `0`, `1`, `0`.

Filen erstatter alle rækker i `public.questions` i én transaktion. Appen virker også før dette trin, fordi den automatisk afviser den gamle bank og bruger den lokale bank.

### Alternativ import med secret key

`supabase/schema.sql` matcher den aktive tabelstruktur. En eventuel ny database kan oprettes med skemaet og derefter fyldes fra den lokale bank:

```bash
npm run seed:supabase
```

Importen bruger `upsert`. Den kræver `SUPABASE_SECRET_KEY` eller en ældre `SUPABASE_SERVICE_ROLE_KEY`, som **aldrig** må lægges i Git, Vercel eller klientkode.

## Udgiv på Vercel

1. Læg mappen i et GitHub-repository.
2. Importér repository'et i Vercel som et almindeligt webprojekt.
3. Tryk **Deploy**. Build command er `python3 scripts/build_static.py`, og output directory er `dist`; begge er allerede angivet i `vercel.json`.

Der skal ikke indtastes miljøvariabler for den første udgivelse. Hvis forbindelsen senere skal pege på et andet Supabase-projekt, kan `VITE_SUPABASE_URL` og `VITE_SUPABASE_PUBLISHABLE_KEY` sættes under **Project Settings → Environment Variables**.

`vercel.json` angiver build/output og caching af den lokale fallback-bank.

## Sikkerhedsmodel

- Supabase RLS er slået til.
- Anonyme og loggede brugere kan kun læse spørgsmål.
- Browseren kan ikke indsætte, rette eller slette spørgsmål.
- En secret/service-role key bruges kun af den valgfrie lokale importkommando og er ikke med i projektet.
- Første version har bevidst intet login og gemmer ingen persondata i databasen.

## Nyttige kommandoer

```bash
npm run generate:questions   # genskab questions.json
npm run validate:questions   # kontroller antal, fordeling og datastruktur
npm run test:flow            # kør quizflow-smoke-test uden browser
npm run build:supabase-sql   # byg SQL-filen til Supabase SQL Editor
npm run build                # produktionsbuild
npm run check                # valider bank og byg app
npm run seed:supabase        # importer/opdater banken i Supabase
```
