import { useState } from 'react'
import { Button, Form, InputGroup, Spinner } from 'react-bootstrap'

// Question box. Enter sends; Shift+Enter adds a new line.
export default function ChatInput({ onSend, disabled }) {
  const [text, setText] = useState('')

  const submit = (e) => {
    e?.preventDefault()
    if (!text.trim() || disabled) return
    onSend(text)
    setText('')
  }

  const onKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) submit(e)
  }

  return (
    <Form onSubmit={submit}>
      <InputGroup>
        <Form.Control
          as="textarea"
          rows={1}
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={onKeyDown}
          placeholder="e.g. Show the top 5 highest-paid employees"
          aria-label="Your question"
          style={{ resize: 'none' }}
          maxLength={1000}
        />
        <Button type="submit" variant="primary" disabled={disabled || !text.trim()}>
          {disabled ? <Spinner animation="border" size="sm" /> : <i className="bi bi-send-fill" />}
          <span className="d-none d-sm-inline ms-2">Ask</span>
        </Button>
      </InputGroup>
    </Form>
  )
}
