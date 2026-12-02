# Udgiv Familiequiz 1.2.0

Projektet er klar til at erstatte den nuværende GitHub/Vercel-version.

## 1. Opret GitHub-repository

1. Åbn det eksisterende repository `Familiequiz`.
2. Upload indholdet af denne mappe til repositoryets rod, og overskriv de eksisterende filer. `package.json` og `vercel.json` skal ligge i roden.
3. Kontrollér, at `.env` og secret/service-role keys ikke er med. Den medfølgende publishable key er offentlig og må gerne være i browserkoden.

## 2. Importér i Vercel

1. Vælg **Add New → Project** i Vercel.
2. Vælg GitHub-repositoryet.
3. Vercel læser automatisk `vercel.json`:
   - Build command: `python3 scripts/build_static.py`
   - Output directory: `dist`
4. Der skal ikke tilføjes nye miljøvariabler.
5. Tryk **Deploy**.

## 3. Smoke-test den udgivne URL

1. Startskærmen skal vise enten `1.000 spørgsmål klar · Supabase` eller `1.000 spørgsmål klar · lokal bank`. Lokal bank er forventet, indtil databasen er opdateret.
2. Kontrollér, at `Marius` og `Far` er rigtige feltværdier, og at **Start spillet** kan trykkes med det samme.
3. Ret navn og alder efter behov, og start spillet.
4. Åbn mindst ét spørgsmål fra hver af de seks farver.
5. Kontrollér både korrekt og forkert svar-flow.
6. Kontrollér, at svarene er neutrale, før et svar vælges, og at der ikke vises sværhedsgrad eller stjerner.
7. Slå eventuelt netværket fra og genindlæs: appen skal stadig kunne bruge den lokale reservebank, når siden allerede er cachet eller serveres igen.

## 4. Opdatér Supabase-banken

1. Åbn Supabase **SQL Editor**.
2. Kopiér hele `supabase/update_questions.sql` ind, og tryk **Run**.
3. Resultatet skal vise: 1.000 spørgsmål, 0 rene matematikspørgsmål, 1 Ohms-lov-spørgsmål og 0 vage associationsspørgsmål.
4. Genindlæs appen. Status skal nu vise `1.000 spørgsmål klar · Supabase`.

## 5. Domæne senere

Et eget domæne kan tilknyttes efter smoke-testen. Det ændrer ikke Supabase-forbindelsen.