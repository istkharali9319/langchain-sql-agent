import { Card } from 'react-bootstrap'

import ResultsTable from './ResultsTable'
import SQLViewer from './SQLViewer'

function UserMessage({ message }) {
  return (
    <div className="d-flex justify-content-end mb-3">
      <div className="chat-bubble-user bg-primary text-white rounded-4 px-3 py-2 shadow-sm">
        {message.content}
      </div>
    </div>
  )
}

function AssistantMessage({ message }) {
  return (
    <div className="d-flex gap-2 mb-3">
      <div
        className="flex-shrink-0 rounded-circle bg-dark text-white d-flex align-items-center justify-content-center"
        style={{ width: 34, height: 34 }}
      >
        <i className="bi bi-robot" />
      </div>
      <Card className="chat-bubble flex-grow-1 shadow-sm border-0 bg-body-tertiary">
        <Card.Body className="d-flex flex-column gap-3">
          {message.content && <div style={{ whiteSpace: 'pre-wrap' }}>{message.content}</div>}

          {message.sql && <SQLViewer query={message.sql} />}

          {message.explanation && (
            <div className="small border-start border-3 border-info ps-2">
              <div className="fw-semibold mb-1">
                <i className="bi bi-lightbulb me-1" />
                What this query does
              </div>
              <div className="text-body-secondary">{message.explanation}</div>
            </div>
          )}

          <ResultsTable
            columns={message.columns}
            rows={message.rows}
            rowCount={message.rowCount}
            truncated={message.truncated}
          />
        </Card.Body>
      </Card>
    </div>
  )
}

// One chat message: user questions on the right, AI answers on the left.
export default function ChatMessage({ message }) {
  return message.role === 'user' ? (
    <UserMessage message={message} />
  ) : (
    <AssistantMessage message={message} />
  )
}
