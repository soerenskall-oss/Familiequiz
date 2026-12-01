import { readFile } from 'node:fs/promises'

const url = process.env.SUPABASE_URL
const serviceKey = process.env.SUPABASE_SERVICE_ROLE_KEY
if (!url || !serviceKey) {
  console.error('Mangler SUPABASE_URL eller SUPABASE_SERVICE_ROLE_KEY i miljøet.')
  process.exit(1)
}

const source = new URL('../data/questions.json', import.meta.url)
const questions = JSON.parse(await readFile(source, 'utf8'))
const rows = questions.map((question) => ({
  id: question.id,
  category: question.category,
  age_group: question.ageGroup,
  min_age: question.minAge,
  difficulty: question.difficulty,
  question: question.question,
  options: question.options,
  correct_index: question.correctIndex,
  explanation: question.explanation,
  emoji: question.emoji,
}))

const chunkSize = 200
for (let start = 0; start < rows.length; start += chunkSize) {
  const chunk = rows.slice(start, start + chunkSize)
  const response = await fetch(`${url}/rest/v1/questions?on_conflict=id`, {
    method: 'POST',
    headers: {
      apikey: serviceKey,
      Authorization: `Bearer ${serviceKey}`,
      'Content-Type': 'application/json',
      Prefer: 'resolution=merge-duplicates,return=minimal',
    },
    body: JSON.stringify(chunk),
  })
  if (!response.ok) {
    console.error(`Import fejlede ved række ${start + 1}:`, await response.text())
    process.exit(1)
  }
  console.log(`Importerede ${Math.min(start + chunk.length, rows.length)} / ${rows.length}`)
}

const countResponse = await fetch(`${url}/rest/v1/questions?select=id`, {
  method: 'HEAD',
  headers: {
    apikey: serviceKey,
    Authorization: `Bearer ${serviceKey}`,
    Prefer: 'count=exact',
  },
})
if (!countResponse.ok) {
  console.error('Kunne ikke kontrollere antal:', await countResponse.text())
  process.exit(1)
}
const range = countResponse.headers.get('content-range') ?? ''
const count = range.includes('/') ? range.split('/')[1] : 'et ukendt antal'
console.log(`Færdig. Tabellen indeholder ${count} spørgsmål.`)
