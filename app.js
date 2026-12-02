const CATEGORIES = [
  { id: 'world', name: 'Verden', color: '#2f80ed', icon: '🌍', description: 'Lande, flag og geografi' },
  { id: 'nature', name: 'Natur & dyr', color: '#27ae60', icon: '🦁', description: 'Dyr, kroppen og planter' },
  { id: 'science', name: 'Videnskab & teknik', color: '#eb5757', icon: '🚀', description: 'Rummet, opfindelser og forsøg' },
  { id: 'culture', name: 'Film, spil & bøger', color: '#f2c94c', icon: '🎬', description: 'Historier, helte og universer' },
  { id: 'history', name: 'Historie', color: '#9b51e0', icon: '🏛️', description: 'Fortiden, folk og begivenheder' },
  { id: 'fun', name: 'Sjov & blandet', color: '#f2994a', icon: '🎲', description: 'Sport, mad, gåder og overraskelser' },
]

// Databasen bruger farvenavne som kategori-id'er. Den lokale reservebank og
// brugerfladen bruger semantiske id'er. Begge formater accepteres, så appen
// også kan læse ældre eller lokalt genererede datasæt.
const SUPABASE_TO_APP_CATEGORY = {
  blue: 'world',
  green: 'nature',
  red: 'science',
  yellow: 'culture',
  purple: 'history',
  orange: 'fun',
}

const state = {
  // Brug rigtige startværdier i stedet for visuelle placeholders. Tidligere
  // lignede felterne "Marius" og "Far", men deres faktiske værdier var tomme,
  // så valideringen holdt Start spillet-knappen deaktiveret.
  players: [emptyPlayer('Marius'), emptyPlayer('Far')],
  questions: [],
  source: null,
  loadingError: '',
  screen: 'setup',
  activePlayerId: null,
  currentQuestion: null,
  selectedIndex: null,
  usedByPlayer: {},
}

const root = document.querySelector('#root')
const escapeHtml = (value) => String(value).replace(/[&<>'"]/g, (char) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', "'": '&#039;', '"': '&quot;' })[char])
function emptyPlayer(name = '') { return { id: crypto.randomUUID(), name, age: 8 } }
function ageGroupFor(age) { return age <= 9 ? '8-9' : age <= 12 ? '10-12' : age <= 15 ? '13-15' : '16+' }
function categoryById(id) { return CATEGORIES.find((category) => category.id === id) }
function randomItem(items) { return items[Math.floor(Math.random() * items.length)] }
function activePlayer() { return state.players.find((player) => player.id === state.activePlayerId) ?? null }
function setupIsValid() { return state.players.length >= 2 && state.players.every((player) => player.name.trim() && player.age >= 8 && player.age <= 120) }
function setupValidationMessage() {
  if (state.players.some((player) => !player.name.trim())) return 'Skriv et navn til alle spillere.'
  if (state.players.some((player) => player.age < 8 || player.age > 120)) return 'Alder skal være mellem 8 og 120 år.'
  return ''
}

// Den eksterne database kan stadig indeholde en ældre spørgebank. Afvis den,
// hvis den bryder de redaktionelle regler, og brug den kuraterede lokale bank,
// indtil Supabase er opdateret med den medfølgende SQL-fil.
function isPureMathQuestion(text) {
  if (/ohms lov/i.test(text)) return false
  return [
    /(?:^|\s)\d+(?:[,.]\d+)?\s*(?:\+|−|-|×|÷|\/)\s*\d+/,
    /^Hvad er \d/i,
    /Hvor mange minutter er \d+ timer/i,
    /klodser.*hvor mange.*i alt/i,
    /hjørner har \d+ trekanter/i,
    /billetter koster.*tilsammen/i,
    /cirkel på 360°.*lige store dele/i,
    /sættes \d+ % ned/i,
    /hvor mange håndtryk/i,
    /hvad er \d+ % af/i,
    /hvor mange forskellige par kan dannes/i,
    /medianen af/i,
    /hvor mange diagonaler/i,
    /næste tal i (?:række|rækken)/i,
  ].some((pattern) => pattern.test(text))
}

function bankQualityError(questions) {
  if (!Array.isArray(questions) || questions.length !== 1000) return 'Spørgebanken skal indeholde præcis 1.000 spørgsmål.'
  const pureMath = questions.filter((question) => isPureMathQuestion(question.question))
  const ohm = questions.filter((question) => /ohms lov/i.test(`${question.question} ${question.explanation}`))
  const vague = questions.filter((question) => /forbind(?:er man|es).*?(?:med|især)|associeres|kendetegner bedst|hører til|Hvilken type værk|Hvilket udsagn beskriver|central del af/i.test(question.question))
  if (pureMath.length) return `Spørgebanken indeholder ${pureMath.length} rene matematikspørgsmål.`
  if (ohm.length !== 1) return `Spørgebanken skal indeholde præcis ét spørgsmål om Ohms lov, men indeholder ${ohm.length}.`
  if (vague.length) return `Spørgebanken indeholder ${vague.length} skabelonspørgsmål.`
  return ''
}
function updateSetupControls() {
  const start = document.querySelector('#start-game')
  if (start) start.disabled = !setupIsValid() || !state.questions.length
  const message = document.querySelector('#setup-message')
  if (message) {
    message.textContent = setupValidationMessage()
    message.hidden = !message.textContent
  }
}

function mapRow(row) {
  return {
    id: row.id,
    category: SUPABASE_TO_APP_CATEGORY[row.category] ?? row.category,
    ageGroup: row.age_group,
    minAge: row.min_age,
    difficulty: row.difficulty,
    question: row.question,
    options: row.options,
    correctIndex: row.correct_index,
    explanation: row.explanation,
    emoji: row.emoji,
  }
}

async function loadQuestions() {
  const config = window.FAMILIEQUIZ_CONFIG ?? {}
  const supabaseKey = config.supabasePublishableKey ?? config.supabaseAnonKey
  if (config.supabaseUrl && supabaseKey) {
    try {
      const select = 'id,category,age_group,min_age,difficulty,question,options,correct_index,explanation,emoji'
      const response = await fetch(`${config.supabaseUrl}/rest/v1/questions?select=${select}&order=id&limit=1000`, {
        headers: { apikey: supabaseKey, Authorization: `Bearer ${supabaseKey}` },
      })
      if (!response.ok) throw new Error(`Supabase svarede ${response.status}`)
      const rows = await response.json()
      const questions = rows.map(mapRow)
      const qualityError = bankQualityError(questions)
      if (qualityError) throw new Error(qualityError)
      return { questions, source: 'supabase' }
    } catch (error) {
      console.warn('Supabase kunne ikke indlæses; bruger lokal bank.', error)
    }
  }
  const response = await fetch('/data/questions.json?v=1.3.0', { cache: 'no-store' })
  if (!response.ok) throw new Error('Den lokale spørgebank kunne ikke indlæses.')
  const questions = await response.json()
  const qualityError = bankQualityError(questions)
  if (qualityError) throw new Error(`Den lokale spørgebank blev afvist: ${qualityError}`)
  return { questions, source: 'local' }
}

function playerPills() {
  return `<div class="player-pills" aria-label="Spillere">
    ${state.players.map((player) => `<button class="player-pill ${player.id === state.activePlayerId ? 'active' : ''}" data-action="choose-player" data-id="${player.id}" type="button">
      <span class="avatar">${escapeHtml(player.name.slice(0, 1).toUpperCase())}</span><span>${escapeHtml(player.name)}</span><small>${player.age} år</small>
    </button>`).join('')}
  </div>`
}

function setupScreen() {
  const validationMessage = setupValidationMessage()
  return `<section class="panel setup-panel">
    <div class="eyebrow">QUIZMASTER TIL JERES SPILLEPLADE</div>
    <h1>Hvem spiller med?</h1>
    <p class="lead">Tilføj 2–6 spillere. Alderen vælger automatisk den rigtige sværhedsgrad.</p>
    <div class="setup-list">
      ${state.players.map((player, index) => `<div class="player-row">
        <div class="number-badge">${index + 1}</div>
        <label><span>Navn</span><input data-field="name" data-id="${player.id}" value="${escapeHtml(player.name)}" placeholder="Skriv navn" maxlength="24" autocomplete="off" /></label>
        <label class="age-field"><span>Alder</span><input data-field="age" data-id="${player.id}" type="number" min="8" max="120" value="${player.age}" /></label>
        ${state.players.length > 2 ? `<button class="remove-button" data-action="remove-player" data-id="${player.id}" type="button" aria-label="Fjern spiller ${index + 1}">×</button>` : '<span></span>'}
      </div>`).join('')}
    </div>
    <div class="setup-actions">
      <button class="secondary-button" data-action="add-player" type="button" ${state.players.length >= 6 ? 'disabled' : ''}>＋ Tilføj spiller</button>
      <button class="primary-button" id="start-game" data-action="start-game" type="button" ${!setupIsValid() || !state.questions.length ? 'disabled' : ''}>${state.questions.length ? 'Start spillet →' : 'Indlæser spørgsmål…'}</button>
    </div>
    <p class="setup-message" id="setup-message" role="status" ${validationMessage ? '' : 'hidden'}>${validationMessage}</p>
    <div class="bank-status"><span class="status-dot ${state.questions.length ? 'online' : ''}"></span>${state.questions.length ? `${state.questions.length.toLocaleString('da-DK')} spørgsmål klar · ${state.source === 'supabase' ? 'Supabase' : 'lokal bank'}` : 'Forbinder til spørgebanken'}</div>
  </section>`
}

function pickScreen() {
  return `<section class="panel pick-panel">
    <div class="turn-icon">☝️</div><div class="eyebrow">NY TUR</div><h1>Vælg spiller</h1><p class="lead">Tryk på den spiller, der har tur.</p>
    <div class="player-grid">${state.players.map((player) => `<button class="player-card" data-action="choose-player" data-id="${player.id}" type="button">
      <span class="large-avatar">${escapeHtml(player.name.slice(0, 1).toUpperCase())}</span><strong>${escapeHtml(player.name)}</strong><span>${player.age} år · niveau ${ageGroupFor(player.age)}</span>
    </button>`).join('')}</div>
  </section>`
}

function categoryScreen() {
  const player = activePlayer()
  return `<section class="game-stage">
    ${playerPills()}
    <div class="stage-heading"><div><div class="eyebrow">${escapeHtml(player.name.toUpperCase())} SPILLER</div><h1>Vælg en farve</h1></div><button class="ghost-button" data-action="pick-player" type="button">Skift spiller</button></div>
    <div class="category-grid">${CATEGORIES.map((category) => `<button class="category-card" style="--category-color:${category.color}" data-action="choose-category" data-category="${category.id}" type="button">
      <span class="category-orb">${category.icon}</span><span class="category-copy"><strong>${category.name}</strong><small>${category.description}</small></span><span class="category-arrow">→</span>
    </button>`).join('')}</div>
  </section>`
}

function questionScreen() {
  const question = state.currentQuestion
  const player = activePlayer()
  const category = categoryById(question.category)
  const result = state.screen === 'result'
  const isCorrect = result && state.selectedIndex === question.correctIndex
  return `<section class="question-stage" style="--category-color:${category.color}">
    <div class="question-meta"><span class="category-tag"><span>${category.icon}</span>${category.name}</span><span>${escapeHtml(player.name)} · ${player.age} år</span><button class="text-button" data-action="pick-player" type="button">Skift spiller</button></div>
    <article class="question-card">
      <div class="question-emoji" aria-hidden="true">${question.emoji}</div>
      <h1>${escapeHtml(question.question)}</h1>
      <div class="answer-grid">${question.options.map((option, index) => {
        const answer = result && index === question.correctIndex
        const wrong = result && state.selectedIndex === index && !answer
        return `<button class="answer-button ${answer ? 'correct' : ''} ${wrong ? 'wrong' : ''}" data-action="answer" data-index="${index}" ${result ? 'disabled' : ''} type="button">
          <span class="answer-letter">${String.fromCharCode(65 + index)}</span><span>${escapeHtml(option)}</span>${answer ? '<span class="answer-state">✓</span>' : wrong ? '<span class="answer-state">×</span>' : ''}
        </button>`
      }).join('')}</div>
    </article>
    ${result ? `<div class="result-panel ${isCorrect ? 'success' : 'failure'}" role="status">
      <div class="result-icon">${isCorrect ? '✓' : '×'}</div><div class="result-copy"><strong>${isCorrect ? 'Korrekt!' : 'Desværre'}</strong><p>${escapeHtml(question.explanation)}</p></div>
      <button class="primary-button compact" data-action="continue" type="button">${isCorrect ? 'Næste farve →' : 'Vælg spiller →'}</button>
    </div>` : ''}
  </section>`
}

function render() {
  const body = state.screen === 'setup' ? setupScreen() : state.screen === 'pick' ? pickScreen() : state.screen === 'categories' ? categoryScreen() : questionScreen()
  root.innerHTML = `<main class="app-shell">
    <div class="glow glow-one"></div><div class="glow glow-two"></div>
    <header class="topbar"><button class="brand" data-action="reset" type="button" aria-label="Gå til start"><span class="brand-mark">✦</span><span>FAMILIEQUIZ</span></button>${state.screen !== 'setup' ? '<button class="ghost-button" data-action="reset" type="button">Nyt spil</button>' : ''}</header>
    ${state.loadingError ? `<div class="error-banner" role="alert">${escapeHtml(state.loadingError)}</div>` : ''}
    ${body}
    <footer><span>Familiequiz</span><span>Samme spiller fortsætter ved korrekt svar</span></footer>
  </main>`
}

function startGame() {
  if (!setupIsValid() || !state.questions.length) return
  state.players.forEach((player) => { player.name = player.name.trim() })
  state.usedByPlayer = {}
  state.activePlayerId = null
  state.screen = 'pick'
  render()
}

function choosePlayer(id) {
  state.activePlayerId = id
  state.currentQuestion = null
  state.selectedIndex = null
  state.screen = 'categories'
  render()
}

function pickPlayer() {
  state.activePlayerId = null
  state.currentQuestion = null
  state.selectedIndex = null
  state.screen = 'pick'
  render()
}

function chooseCategory(categoryId) {
  const player = activePlayer()
  if (!player) return
  const group = ageGroupFor(player.age)
  const pool = state.questions.filter((question) => question.category === categoryId && question.ageGroup === group)
  if (!pool.length) {
    state.loadingError = `Ingen spørgsmål fundet i ${categoryById(categoryId).name} for aldersgruppen ${group}.`
    render(); return
  }
  const usedIds = new Set(state.usedByPlayer[player.id] ?? [])
  let available = pool.filter((question) => !usedIds.has(question.id))
  if (!available.length) {
    const poolIds = new Set(pool.map((question) => question.id))
    state.usedByPlayer[player.id] = (state.usedByPlayer[player.id] ?? []).filter((id) => !poolIds.has(id))
    available = pool
  }
  const question = randomItem(available)
  state.currentQuestion = question
  state.usedByPlayer[player.id] = [...(state.usedByPlayer[player.id] ?? []), question.id]
  state.selectedIndex = null
  state.screen = 'question'
  render()
}

function continueAfterAnswer() {
  const isCorrect = state.selectedIndex === state.currentQuestion.correctIndex
  state.currentQuestion = null
  state.selectedIndex = null
  if (isCorrect) state.screen = 'categories'
  else { state.activePlayerId = null; state.screen = 'pick' }
  render()
}

function resetGame() {
  state.activePlayerId = null
  state.currentQuestion = null
  state.selectedIndex = null
  state.usedByPlayer = {}
  state.loadingError = ''
  state.screen = 'setup'
  render()
}

root.addEventListener('input', (event) => {
  const input = event.target.closest('[data-field]')
  if (!input) return
  const player = state.players.find((item) => item.id === input.dataset.id)
  if (!player) return
  if (input.dataset.field === 'name') player.name = input.value
  if (input.dataset.field === 'age') player.age = Number(input.value)
  updateSetupControls()
})

root.addEventListener('click', (event) => {
  const button = event.target.closest('[data-action]')
  if (!button || button.disabled) return
  const action = button.dataset.action
  if (action === 'reset') resetGame()
  if (action === 'add-player' && state.players.length < 6) { state.players.push(emptyPlayer()); render() }
  if (action === 'remove-player' && state.players.length > 2) { state.players = state.players.filter((player) => player.id !== button.dataset.id); render() }
  if (action === 'start-game') startGame()
  if (action === 'choose-player') choosePlayer(button.dataset.id)
  if (action === 'pick-player') pickPlayer()
  if (action === 'choose-category') chooseCategory(button.dataset.category)
  if (action === 'answer' && state.screen === 'question') { button.blur(); state.selectedIndex = Number(button.dataset.index); state.screen = 'result'; render() }
  if (action === 'continue') continueAfterAnswer()
})

render()
loadQuestions().then(({ questions, source }) => {
  state.questions = questions
  state.source = source
  render()
}).catch((error) => {
  state.loadingError = error instanceof Error ? error.message : 'Spørgebanken kunne ikke indlæses.'
  render()
})
