import { Badge, Table } from 'react-bootstrap'

function formatCell(value) {
  if (value === null || value === undefined) return <span className="text-body-tertiary">NULL</span>
  if (typeof value === 'object') return JSON.stringify(value)
  return String(value)
}

// Renders query results: `columns` is a list of names, `rows` a list of value lists.
export default function ResultsTable({ columns = [], rows = [], rowCount, truncated }) {
  if (columns.length === 0) return null

  const total = rowCount ?? rows.length

  return (
    <div>
      <div className="d-flex align-items-center gap-2 mb-2 small">
        <i className="bi bi-table" />
        <span className="fw-semibold">Results</span>
        <Badge bg="secondary" pill>
          {total} {total === 1 ? 'row' : 'rows'}
        </Badge>
        {truncated && <Badge bg="warning" text="dark">showing first {rows.length}</Badge>}
      </div>

      {rows.length === 0 ? (
        <p className="text-body-secondary small mb-0">The query returned no rows.</p>
      ) : (
        <div className="results-table-wrap border rounded">
          <Table striped hover size="sm" className="mb-0 small">
            <thead className="table-light">
              <tr>
                {columns.map((col) => (
                  <th key={col} className="text-nowrap">
                    {col}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {rows.map((row, i) => (
                <tr key={i}>
                  {row.map((value, j) => (
                    <td key={j} className="text-nowrap">
                      {formatCell(value)}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </Table>
        </div>
      )}
    </div>
  )
}
