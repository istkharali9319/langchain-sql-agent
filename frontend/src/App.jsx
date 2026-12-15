import { useState } from 'react'
import { Navigate, Route, Routes } from 'react-router-dom'

import Navbar from './components/Navbar'
import Sidebar from './components/Sidebar'
import { useChat } from './hooks/useChat'
import ChatPage from './pages/ChatPage'
import Dashboard from './pages/Dashboard'
import DatabasePage from './pages/DatabasePage'

// App layout: navbar on top, sidebar on the left, the current page on the right.
export default function App() {
  const [showSidebar, setShowSidebar] = useState(false)
  // Chat state lives here (not in ChatPage) so the sidebar can show the
  // history and the conversation survives navigating between pages.
  const chat = useChat()

  return (
    <div className="app-shell">
      <Navbar onToggleSidebar={() => setShowSidebar(true)} />
      <div className="app-body">
        <Sidebar show={showSidebar} onHide={() => setShowSidebar(false)} chat={chat} />
        <main className="app-main bg-body-secondary">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/chat" element={<ChatPage chat={chat} />} />
            <Route path="/database" element={<DatabasePage />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </main>
      </div>
    </div>
  )
}
