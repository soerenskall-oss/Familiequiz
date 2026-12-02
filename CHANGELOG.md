# Ændringer i Familiequiz 1.2.0

- Fjernet alle rene matematikspørgsmål fra den samlede bank på 1.000 spørgsmål.
- Beholdt præcis ét anvendt spørgsmål, hvor Ohms lov bruges.
- Omskrevet de vage historieformuleringer til konkrete spørgsmål om sted, tidspunkt og hændelse.
- Fjernet stjerner og al anden synlig visning af intern sværhedsgrad fra spørgsmålsskærmen.
- Sikret, at alle fire svar er neutrale, indtil brugeren vælger et svar.
- Begrænset hover-effekten til enheder med mus, så berøring på mobil/iPad ikke efterlader et svar visuelt markeret.
- Tilføjet kvalitetskontrol af Supabase-data. Den lokale bank bruges automatisk, hvis databasen stadig indeholder den gamle bank.
- Tilføjet `supabase/update_questions.sql`, der erstatter databasen med den nye bank i én transaktion.
- Beholdt quizflow, seks kategorier, fire aldersniveauer og Supabase/Vercel-konfiguration.

## Automatiske kontroller

- 1.000 unikke spørgsmål.
- 0 rene matematikspørgsmål.
- 1 spørgsmål om Ohms lov.
- 0 vage associationsformuleringer.
- Korrekt kategori- og aldersfordeling.
- Fire unikke svar og gyldigt facit til alle spørgsmål.
- Quizflow-smoke-test: ingen forhåndsmarkering, ingen synlig sværhedsgrad, facit først efter valg.
- Produktionsbuild og SQL-importfil valideret.
