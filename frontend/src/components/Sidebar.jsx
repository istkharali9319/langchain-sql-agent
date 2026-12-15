import { Button, Nav, Offcanvas } from 'react-bootstrap'
import { NavLink, useNavigate } from 'react-router-dom'

const LINKS = [
  { to: '/', label: 'Dashboard', icon: 'bi-speedometer2', end: true },
  { to: '/chat', label: 'AI Chat', icon: 'bi-chat-dots' },
  { to: '/database', label: 'Database', icon: 'bi-table' },
]

/*
 * Offcanvas with responsive="md": on phones it slides in from the left,
 * on md+ screens Bootstrap renders it as a normal, always-visible column.
 */
export default function Sidebar({ show, onHide, chat }) {
  const navigate = useNavigate()
  const questions = chat.messages.filter((m) => m.role === 'user')

  const go = (to) => {
    navigate(to)
    onHide()
  }

  const startNewChat = () => {
    chat.newChat()
    go('/chat')
  }

  return (
    <Offcanvas
      show={show}
      onHide={onHide}
      responsive="md"
      className="app-sidebar bg-body-tertiary border-end"
    >
      <Offcanvas.Header closeButton>
        <Offcanvas.Title>Menu</Offcanvas.Title>
      </Offcanvas.Header>

      <Offcanvas.Body className="d-flex flex-column p-3 w-100">
        <Nav className="flex-column gap-1">
          {LINKS.map((link) => (
            <Nav.Link
              key={link.to}
              as={NavLink}
              to={link.to}
              end={link.end}
              onClick={onHide}
              className="rounded d-flex align-items-center gap-2"
            >
              <i className={`bi ${link.icon}`} />
              {link.label}
            </Nav.Link>
          ))}
        </Nav>

        <hr />

        <Button variant="primary" size="sm" onClick={startNewChat}>
          <i className="bi bi-plus-lg me-1" />
          New chat
        </Button>

        {/* Conversation history: the questions asked in this session. */}
        <div className="small text-uppercase text-body-secondary fw-semibold mt-3 mb-2">
          This conversation
        </div>
        {questions.length === 0 ? (
          <p className="small text-body-secondary mb-0">No questions yet.</p>
        ) : (
          <div className="list-group list-group-flush small overflow-auto">
            {questions.map((q) => (
              <button
                key={q.id}
                type="button"
                className="list-group-item list-group-item-action bg-transparent text-truncate px-2"
                title={q.content}
                onClick={() => go('/chat')}
              >
                <i className="bi bi-chat-left-text me-2 text-body-secondary" />
                {q.content}
              </button>
            ))}
          </div>
        )}
      </Offcanvas.Body>
    </Offcanvas>
  )
}
