import { useState } from 'react'
import { Button, Card } from 'react-bootstrap'
// PrismLight = the small build: we register only the SQL language we need.
import { PrismLight as SyntaxHighlighter } from 'react-syntax-highlighter'
import sql from 'react-syntax-highlighter/dist/esm/languages/prism/sql'
import { oneLight } from 'react-syntax-highlighter/dist/esm/styles/prism'

SyntaxHighlighter.registerLanguage('sql', sql)

// Shows a generated SQL query with syntax highlighting and a copy button.
export default function SQLViewer({ query }) {
  const [copied, setCopied] = useState(false)

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(query)
      setCopied(true)
      setTimeout(() => setCopied(false), 1500)
    } catch {
      // clipboard blocked; nothing else to do
    }
  }

  return (
    <Card className="border">
      <Card.Header className="d-flex justify-content-between align-items-center py-1 small">
        <span className="fw-semibold">
          <i className="bi bi-code-square me-1" />
          Generated SQL
        </span>
        <Button variant="link" size="sm" className="text-decoration-none p-0" onClick={copy}>
          <i className={`bi ${copied ? 'bi-check2' : 'bi-clipboard'} me-1`} />
          {copied ? 'Copied' : 'Copy'}
        </Button>
      </Card.Header>
      <SyntaxHighlighter
        language="sql"
        style={oneLight}
        wrapLongLines
        customStyle={{ margin: 0, fontSize: '0.85rem', background: 'transparent' }}
      >
        {query}
      </SyntaxHighlighter>
    </Card>
  )
}
