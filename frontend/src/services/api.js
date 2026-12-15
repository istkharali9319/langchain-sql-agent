/*
 * All calls to the FastAPI backend live here, so components stay simple.
 *
 * API contract (the backend implements these step by step):
 *
 *   GET  /health                 -> { status, app_name, version, environment, openai_key_configured }
 *   POST /chat/ask               body { question, session_id? }
 *                                -> { session_id, answer, sql, explanation,
 *                                     columns: string[], rows: any[][], row_count, truncated }
 *   GET  /chat/history/{id}      -> { session_id, messages: [{ role, content, sql?, explanation?,
 *                                     columns?, rows?, row_count?, truncated? }] }
 *   GET  /database/tables        -> { tables: string[] }
 *   GET  /database/schema        -> { tables: [{ name, columns: [{ name, type, nullable, primary_key }] }] }
 */
import axios from 'axios'

const client = axios.create({
  baseURL: import.meta.env.VITE_API_URL ?? '/api/v1',
  timeout: 60_000, // AI + SQL calls can take a while
})

// Turn every failure into an Error with one readable message, so components
// can simply show `err.message` in an alert.
client.interceptors.response.use(
  (response) => response,
  (error) => {
    let message = 'Something went wrong. Please try again.'

    if (error.code === 'ECONNABORTED') {
      message = 'The request timed out. Please try again.'
    } else if (!error.response) {
      message = 'Cannot reach the backend. Is the FastAPI server running on port 8020?'
    } else {
      const { status, data } = error.response
      const detail = data?.detail
      if (status === 404 && detail === 'Not Found') {
        message = `This API endpoint does not exist yet: ${error.config.url}`
      } else if (typeof detail === 'string') {
        message = detail
      } else if (Array.isArray(detail)) {
        // FastAPI validation errors: [{ msg: "..." }, ...]
        message = detail.map((d) => d.msg).join(', ')
      } else if (status === 502 || status === 504) {
        // The Vite proxy could not reach FastAPI.
        message = 'Cannot reach the backend. Is the FastAPI server running on port 8020?'
      } else {
        message = `Request failed (${status})`
      }
    }
    return Promise.reject(new Error(message))
  },
)

export async function getHealth() {
  const { data } = await client.get('/health')
  return data
}

export async function askQuestion(question, sessionId) {
  const { data } = await client.post('/chat/ask', { question, session_id: sessionId })
  return data
}

export async function getChatHistory(sessionId) {
  const { data } = await client.get(`/chat/history/${encodeURIComponent(sessionId)}`)
  return data
}

export async function getTables() {
  const { data } = await client.get('/database/tables')
  return data
}

export async function getSchema() {
  const { data } = await client.get('/database/schema')
  return data
}
