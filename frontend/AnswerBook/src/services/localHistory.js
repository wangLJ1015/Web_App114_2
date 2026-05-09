const STORAGE_KEY = 'answerBook_local_history_v1'
const MAX_ENTRIES = 50

function readEntries() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (!raw) return []
    const parsed = JSON.parse(raw)
    return Array.isArray(parsed) ? parsed : []
  } catch {
    return []
  }
}

function writeEntries(list) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(list))
}

function newId() {
  if (typeof crypto !== 'undefined' && crypto.randomUUID) {
    return crypto.randomUUID()
  }
  return `${Date.now()}-${Math.random().toString(36).slice(2, 11)}`
}

/**
 * @param {{ question: string, answer: string, explanation: string, category: string }} entry
 */
export function prependEntry(entry) {
  const record = {
    id: newId(),
    question: entry.question ?? '',
    answer: entry.answer ?? '',
    explanation: entry.explanation ?? '',
    category: entry.category ?? '',
    createdAt: new Date().toISOString()
  }
  const next = [record, ...readEntries()].slice(0, MAX_ENTRIES)
  writeEntries(next)
  return record
}

export function getRecent(limit = 10) {
  return readEntries().slice(0, Math.max(0, limit))
}
