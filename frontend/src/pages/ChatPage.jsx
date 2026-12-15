import { useEffect, useRef } from 'react'
import { Alert, Container, Spinner } from 'react-bootstrap'
import { useLocation, useNavigate } from 'react-router-dom'

import ChatInput from '../components/ChatInput'
import ChatWindow from '../components/ChatWindow'

// The AI chat screen. `chat` comes from useChat() in App, so the conversation
// survives switching between pages.
export default function ChatPage({ chat }) {
  const { messages, loading, loadingHistory, error, setError, send } = chat
  const location = useLocation()
  const navigate = useNavigate()
  const handledRef = useRef(null)

  // A Dashboard example question arrives as router state: ask it once.
  useEffect(() => {
    const question = location.state?.question
    if (question && handledRef.current !== location.key) {
      handledRef.current = location.key
      send(question)
      navigate('/chat', { replace: true, state: null })
    }
  }, [location, navigate, send])

  return (
    <div className="chat-layout">
      <div className="chat-scroll">
        <Container className="py-2" style={{ maxWidth: 960 }}>
          {loadingHistory ? (
            <div className="text-center py-5 text-body-secondary">
              <Spinner animation="border" size="sm" className="me-2" />
              Loading conversation…
            </div>
          ) : (
            <ChatWindow messages={messages} loading={loading} onPickExample={send} />
          )}
        </Container>
      </div>

      <div className="border-top bg-body py-3">
        <Container style={{ maxWidth: 960 }}>
          {error && (
            <Alert variant="danger" dismissible onClose={() => setError(null)} className="py-2 small">
              <i className="bi bi-exclamation-triangle-fill me-2" />
              {error}
            </Alert>
          )}
          <ChatInput onSend={send} disabled={loading} />
          <div className="form-text text-center">
            Queries run read-only. Always check the generated SQL.
          </div>
        </Container>
      </div>
    </div>
  )
}
