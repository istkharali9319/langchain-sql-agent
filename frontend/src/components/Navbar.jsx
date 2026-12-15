import { useEffect, useState } from 'react'
import { Badge, Button, Container, Navbar as BsNavbar } from 'react-bootstrap'
import { Link } from 'react-router-dom'

import { getHealth } from '../services/api'

// Top bar: menu button (mobile only), app name, and a live API status badge.
export default function Navbar({ onToggleSidebar }) {
  const [apiOnline, setApiOnline] = useState(null) // null = still checking

  useEffect(() => {
    getHealth()
      .then(() => setApiOnline(true))
      .catch(() => setApiOnline(false))
  }, [])

  return (
    <BsNavbar bg="dark" data-bs-theme="dark" className="shadow-sm flex-shrink-0">
      <Container fluid>
        <Button
          variant="outline-light"
          size="sm"
          className="d-md-none me-2"
          onClick={onToggleSidebar}
          aria-label="Open menu"
        >
          <i className="bi bi-list" />
        </Button>

        <BsNavbar.Brand as={Link} to="/" className="d-flex align-items-center gap-2 me-auto">
          <i className="bi bi-database-fill-gear text-primary" />
          <span className="fw-semibold">AI SQL Assistant</span>
        </BsNavbar.Brand>

        {apiOnline === null && <Badge bg="secondary">Checking API…</Badge>}
        {apiOnline === true && (
          <Badge bg="success">
            <i className="bi bi-circle-fill me-1 small" />
            API online
          </Badge>
        )}
        {apiOnline === false && (
          <Badge bg="danger">
            <i className="bi bi-exclamation-triangle-fill me-1" />
            API offline
          </Badge>
        )}
      </Container>
    </BsNavbar>
  )
}
