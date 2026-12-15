import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'

// Bootstrap's CSS + icon font first, then our small overrides.
import 'bootstrap/dist/css/bootstrap.min.css'
import 'bootstrap-icons/font/bootstrap-icons.css'
import './index.css'

import App from './App.jsx'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    {/* BrowserRouter makes URL changes (/chat, /database) render different pages. */}
    <BrowserRouter>
      <App />
    </BrowserRouter>
  </StrictMode>,
)
