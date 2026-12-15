/*
 * Chat state in one place: the message list, loading/error flags, and the
 * session id the backend uses to remember the conversation (so follow-up
 * questions like "only the ones in Sales" work).
 */
import { useCallback, useEffect, useState } from 'react'

import { askQuestion, getChatHistory } from '../services/api'

const SESSION_KEY = 'ai-sql-session-id'

function readSessionId() {
  try {
    return localStorage.getItem(SESSION_KEY)
  } catch {
    return null
  }
}

function saveSessionId(id) {
  try {
    if (id) localStorage.setItem(SESSION_KEY, id)
    else localStorage.removeItem(SESSION_KEY)
  } catch {
    // storage blocked (private mode): the chat still works, it just won't survive a reload
  }
}

let nextId = 0
const makeId = () => `msg-${Date.now()}-${nextId++}`

// Backend message -> the shape our components render.
function fromServer(message) {
  return {
    id: makeId(),
    role: message.role === 'user' ? 'user' : 'assistant',
    content: message.content ?? message.answer ?? '',
    sql: message.sql ?? null,
    explanation: message.explanation ?? null,
    columns: message.columns ?? [],
    rows: message.rows ?? [],
    rowCount: message.row_count ?? message.rows?.length ?? 0,
    truncated: Boolean(message.truncated),
  }
}

export function useChat() {
  const [sessionId, setSessionId] = useState(readSessionId)
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)
  // If a saved session exists we start in "loading history" mode.
  const [loadingHistory, setLoadingHistory] = useState(() => Boolean(readSessionId()))
  const [error, setError] = useState(null)

  // On first load, restore the previous conversation from the backend.
  useEffect(() => {
    if (!sessionId) return
    let cancelled = false
    getChatHistory(sessionId)
      .then((data) => {
        if (!cancelled) setMessages((data.messages ?? []).map(fromServer))
      })
      .catch(() => {
        // Unknown/expired session (e.g. backend restarted): start fresh quietly.
        if (!cancelled) {
          saveSessionId(null)
          setSessionId(null)
        }
      })
      .finally(() => {
        if (!cancelled) setLoadingHistory(false)
      })
    return () => {
      cancelled = true
    }
    // Only on mount: later session ids come from our own answers.
  }, []) // eslint-disable-line react-hooks/exhaustive-deps

  const send = useCallback(
    async (question) => {
      const text = question.trim()
      if (!text || loading) return

      setError(null)
      setMessages((prev) => [...prev, { id: makeId(), role: 'user', content: text }])
      setLoading(true)
      try {
        const data = await askQuestion(text, sessionId)
        if (data.session_id && data.session_id !== sessionId) {
          setSessionId(data.session_id)
          saveSessionId(data.session_id)
        }
        setMessages((prev) => [...prev, fromServer({ ...data, role: 'assistant' })])
      } catch (err) {
        setError(err.message)
      } finally {
        setLoading(false)
      }
    },
    [loading, sessionId],
  )

  const newChat = useCallback(() => {
    saveSessionId(null)
    setSessionId(null)
    setMessages([])
    setError(null)
  }, [])

  return { sessionId, messages, loading, loadingHistory, error, setError, send, newChat }
}
