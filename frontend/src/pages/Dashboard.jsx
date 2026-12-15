import { useEffect, useState } from 'react'
import { Alert, Card, Col, Container, Row, Spinner } from 'react-bootstrap'
import { useNavigate } from 'react-router-dom'

import { EXAMPLE_QUESTIONS } from '../constants'
import { getHealth, getTables } from '../services/api'

function StatCard({ icon, label, value, variant = 'primary' }) {
  return (
    <Card className="h-100 shadow-sm border-0">
      <Card.Body className="d-flex align-items-center gap-3">
        <div className={`fs-3 text-${variant}`}>
          <i className={`bi ${icon}`} />
        </div>
        <div className="min-w-0">
          <div className="small text-body-secondary">{label}</div>
          <div className="fw-semibold text-truncate">{value}</div>
        </div>
      </Card.Body>
    </Card>
  )
}

// Landing page: backend status at a glance plus example questions to try.
export default function Dashboard() {
  const navigate = useNavigate()
  const [health, setHealth] = useState(null)
  const [tables, setTables] = useState(null)
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    // allSettled: show whatever loaded even if one call fails
    // (e.g. /database/tables doesn't exist until a later step).
    Promise.allSettled([getHealth(), getTables()]).then(([h, t]) => {
      if (h.status === 'fulfilled') setHealth(h.value)
      else setError(h.reason.message)
      if (t.status === 'fulfilled') setTables(t.value.tables ?? [])
      setLoading(false)
    })
  }, [])

  const ask = (question) => navigate('/chat', { state: { question } })

  return (
    <Container className="py-4" style={{ maxWidth: 1100 }}>
      <h1 className="h3 mb-1">Dashboard</h1>
      <p className="text-body-secondary mb-4">
        Ask questions about your PostgreSQL database in plain English.
      </p>

      {error && (
        <Alert variant="danger">
          <i className="bi bi-exclamation-triangle-fill me-2" />
          {error}
        </Alert>
      )}

      {loading ? (
        <div className="text-center py-4">
          <Spinner animation="border" variant="primary" />
        </div>
      ) : (
        <Row xs={1} sm={2} lg={4} className="g-3 mb-4">
          <Col>
            <StatCard
              icon={health ? 'bi-check-circle-fill' : 'bi-x-circle-fill'}
              variant={health ? 'success' : 'danger'}
              label="Backend API"
              value={health ? `Online · v${health.version}` : 'Offline'}
            />
          </Col>
          <Col>
            <StatCard
              icon="bi-stars"
              variant={health?.openai_key_configured ? 'success' : 'warning'}
              label="OpenAI key"
              value={health ? (health.openai_key_configured ? 'Configured' : 'Missing') : '—'}
            />
          </Col>
          <Col>
            <StatCard
              icon="bi-database"
              variant={tables ? 'success' : 'secondary'}
              label="Database"
              value={tables ? 'Connected' : 'Not connected yet'}
            />
          </Col>
          <Col>
            <StatCard
              icon="bi-table"
              variant="info"
              label="Tables available"
              value={tables ? tables.length : '—'}
            />
          </Col>
        </Row>
      )}

      <Card className="shadow-sm border-0">
        <Card.Body>
          <Card.Title className="h5">
            <i className="bi bi-lightning-charge me-2 text-warning" />
            Try a question
          </Card.Title>
          <Row xs={1} md={2} className="g-2 mt-1">
            {EXAMPLE_QUESTIONS.map((q) => (
              <Col key={q}>
                <div
                  role="button"
                  tabIndex={0}
                  className="example-question border rounded p-3 h-100 d-flex align-items-center gap-2"
                  onClick={() => ask(q)}
                  onKeyDown={(e) => e.key === 'Enter' && ask(q)}
                >
                  <i className="bi bi-chat-left-quote text-primary" />
                  <span>{q}</span>
                  <i className="bi bi-arrow-right ms-auto text-body-secondary" />
                </div>
              </Col>
            ))}
          </Row>
        </Card.Body>
      </Card>
    </Container>
  )
}
