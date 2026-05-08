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