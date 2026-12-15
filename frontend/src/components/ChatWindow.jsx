import { useEffect, useRef } from 'react'
import { Spinner } from 'react-bootstrap'

import { EXAMPLE_QUESTIONS } from '../constants'
import ChatMessage from './ChatMessage'

function EmptyState({ onPick }) {
  return (
    <div className="text-center py-5 px-3">
      <i className="bi bi-chat-square-text display-5 text-primary" />
      <h2 className="h4 mt-3">Ask your database a question</h2>
      <p className="text-body-secondary">
        Type in plain English. The AI writes the SQL, runs it read-only, and explains it.
      </p>
      <div className="d-flex flex-wrap justify-content-center gap-2 mt-3">
        {EXAMPLE_QUESTIONS.map((q) => (
          <button key={q} type="button" className="btn btn-outline-secondary btn-sm" onClick={() => onPick(q)}>
            {q}
          </button>
        ))}
      </div>
    </div>
  )
}

// The scrolling list of messages, plus a "thinking" indicator while waiting.
export default function ChatWindow({ messages, loading, onPickExample }) {
  const bottomRef = useRef(null)

  // Keep the newest message in view.
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  if (messages.length === 0 && !loading) {
    return <EmptyState onPick={onPickExample} />
  }

  return (
    <div className="py-3">
      {messages.map((m) => (
        <ChatMessage key={m.id} message={m} />
      ))}

      {loading && (
        <div className="d-flex align-items-center gap-2 text-body-secondary small ms-5">
          <Spinner animation="grow" size="sm" variant="primary" />
          Generating SQL and querying the database…
        </div>
      )}

      <div ref={bottomRef} />
    </div>
  )
}
