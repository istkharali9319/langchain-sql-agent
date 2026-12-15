import { useEffect, useState } from 'react'
import { Accordion, Alert, Badge, Button, Container, Spinner, Table } from 'react-bootstrap'

import { getSchema } from '../services/api'

// Schema viewer: every table the AI is allowed to query, with its columns.
export default function DatabasePage() {
  const [tables, setTables] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  // Only sets state after the request finishes (never synchronously).
  const fetchSchema = () =>
    getSchema()
      .then((data) => {
        setTables(data.tables ?? [])
        setError(null)
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))

  useEffect(() => {
    fetchSchema()
  }, [])

  const refresh = () => {
    setLoading(true)
    fetchSchema()
  }

  return (
    <Container className="py-4" style={{ maxWidth: 1000 }}>
      <div className="d-flex flex-wrap justify-content-between align-items-center gap-2 mb-3">
        <div>
          <h1 className="h3 mb-1">Database</h1>
          <p className="text-body-secondary mb-0">Tables and columns the assistant can read.</p>
        </div>
        <Button variant="outline-primary" size="sm" onClick={refresh} disabled={loading}>
          <i className="bi bi-arrow-clockwise me-1" />
          Refresh
        </Button>
      </div>

      {loading && (
        <div className="text-center py-5">
          <Spinner animation="border" variant="primary" />
        </div>
      )}

      {!loading && error && (
        <Alert variant="danger">
          <i className="bi bi-exclamation-triangle-fill me-2" />
          {error}
        </Alert>
      )}

      {!loading && !error && tables.length === 0 && (
        <Alert variant="info">No tables found.</Alert>
      )}

      {!loading && !error && tables.length > 0 && (
        <Accordion defaultActiveKey={tables[0].name} alwaysOpen>
          {tables.map((table) => (
            <Accordion.Item key={table.name} eventKey={table.name}>
              <Accordion.Header>
                <i className="bi bi-table me-2 text-primary" />
                <span className="fw-semibold me-2">{table.name}</span>
                <Badge bg="secondary" pill>
                  {table.columns.length} columns
                </Badge>
              </Accordion.Header>
              <Accordion.Body className="p-0">
                <Table responsive size="sm" className="mb-0 small">
                  <thead className="table-light">
                    <tr>
                      <th className="ps-3">Column</th>
                      <th>Type</th>
                      <th>Nullable</th>
                      <th>Key</th>
                    </tr>
                  </thead>
                  <tbody>
                    {table.columns.map((col) => (
                      <tr key={col.name}>
                        <td className="ps-3 font-monospace">{col.name}</td>
                        <td className="font-monospace text-body-secondary">{col.type}</td>
                        <td>{col.nullable ? 'yes' : 'no'}</td>
                        <td>{col.primary_key && <Badge bg="warning" text="dark">PK</Badge>}</td>
                      </tr>
                    ))}
                  </tbody>
                </Table>
              </Accordion.Body>
            </Accordion.Item>
          ))}
        </Accordion>
      )}
    </Container>
  )
}
