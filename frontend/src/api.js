// Client API minimal vers le backend FastAPI.
// En dev, Vite proxifie /ask et /health vers http://localhost:8000 (voir vite.config.js).

export async function askQuestion(question) {
  const res = await fetch('/ask', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question }),
  })
  if (!res.ok) {
    const detail = await res.text().catch(() => '')
    throw new Error(`Le service a repondu ${res.status}. ${detail}`)
  }
  return res.json()
}

export async function fetchHealth() {
  try {
    const res = await fetch('/health')
    if (!res.ok) return null
    return res.json()
  } catch {
    return null
  }
}
