import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import App from './App.jsx'
import './App.css'

// Render our CyberShield AI application.
createRoot(document.getElementById('root')).render(
  <StrictMode>
    <App />
  </StrictMode>
)