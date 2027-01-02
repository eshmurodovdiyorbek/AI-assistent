import React from 'react'
import ReactDOM from 'react-dom/client'
import { ConversationProvider } from '@elevenlabs/react'

import App from './App'
import { AuthProvider } from './context/AuthContext'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <ConversationProvider>
      <AuthProvider>
        <App />
      </AuthProvider>
    </ConversationProvider>
  </React.StrictMode>,
)
