const API_BASE_URL = 'http://127.0.0.1:5001'

async function parseApiResponse(response) {
  const payload = await response.json()

  if (!response.ok || !payload.success) {
    throw new Error(payload.message || 'API request failed')
  }

  return payload
}

export async function askQuestion(question) {
  const trimmedQuestion = question.trim()
  const response = await fetch(`${API_BASE_URL}/api/answer`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({ question: trimmedQuestion })
  })

  const payload = await parseApiResponse(response)

  // #region agent log
  fetch('http://127.0.0.1:7302/ingest/bb4c2105-bf65-4cef-ac0e-1e159b447927', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'X-Debug-Session-Id': '772e5e' },
    body: JSON.stringify({
      sessionId: '772e5e',
      location: 'api.js:askQuestion',
      message: 'answer_response_received',
      hypothesisId: 'H4',
      data: {
        hasExplanation: Boolean(payload.explanation),
        explLen: (payload.explanation || '').length,
        explStartsFallback: String(payload.explanation || '').startsWith('目前無法取得'),
        category: payload.category || null
      },
      timestamp: Date.now()
    })
  }).catch(() => {})
  // #endregion

  return {
    question: payload.question,
    answer: payload.answer,
    explanation: payload.explanation,
    category: payload.category
  }
}

export async function getHotTopics(limit = 5) {
  const response = await fetch(`${API_BASE_URL}/api/hot-topics?limit=${limit}`)
  const payload = await parseApiResponse(response)
  return payload.data || []
}

export async function getHistory(limit = 10) {
  const response = await fetch(`${API_BASE_URL}/api/history?limit=${limit}`)
  const payload = await parseApiResponse(response)
  return payload.data || []
}