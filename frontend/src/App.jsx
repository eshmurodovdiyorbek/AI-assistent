import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import Sidebar from './components/sidebar/Sidebar'
import AssistantPanel from './components/assistant/AssistantPanel'
import CameraManager from './components/camera/CameraManager'
import RightPanel from './components/dashboard/RightPanel'
import './App.css'

const initialMessages = [
  {
    id: 1,
    role: 'assistant',
    text: "Hello, I'm your personal AI assistant from building Diyorbek developer. You can type a message or use the microphone to talk with me.",
    time: 'Just now',
  },
]

const pageTitles = {
  Chat: ['Your personal AI assistant', 'Talk, ask, plan, and get things done.'],
  Dashboard: ['Your dashboard', 'A quick overview of your workspace.'],
  Tasks: ['Your tasks', 'Keep track of the things you want to complete.'],
  Calendar: ['Your calendar', 'Plan your day and keep important dates in view.'],
  Notes: ['Your notes', 'Capture ideas and useful information.'],
  Integrations: ['Integrations', 'Connect the tools you use every day.'],
  Settings: ['Settings', 'Manage your assistant experience.'],
}

function App() {
  const [activePage, setActivePage] = useState('Chat')
  const [messages, setMessages] = useState(initialMessages)
  const [tasks, setTasks] = useState([])
  const [notes, setNotes] = useState([])
  const [input, setInput] = useState('')
  const [listening, setListening] = useState(false)
  const [speaking, setSpeaking] = useState(false)
  const [thinking, setThinking] = useState(false)
  const [selectedIntegration, setSelectedIntegration] = useState(null)

  // Kamera orqali olingan oxirgi rasm faylini saqlaymiz.
  // Backend endpoint tayyor bo‘lganda shu faylni API orqali yuboramiz.
  const capturedImageRef = useRef(null)

  const handleImageCapture = useCallback((imageFile) => {
    if (!imageFile) return

    capturedImageRef.current = imageFile

    setMessages((current) => [
      ...current,
      {
        id: Date.now(),
        role: 'user',
        text: `📷 Rasm olindi: ${imageFile.name}. Hozircha rasm frontendda qabul qilindi; backendga yuborish keyingi bosqichda ulanadi.`,
        time: 'Now',
      },
    ])
  }, [])

  const title =
    activePage === 'Integrations' && selectedIntegration === 'Camera'
      ? ['Camera System', 'Connect and manage USB, phone, and IP cameras.']
      : pageTitles[activePage] || pageTitles.Chat

  const handleNavigation = useCallback((page) => {
    setActivePage(page)
    if (page !== 'Integrations') {
      setSelectedIntegration(null)
    }
  }, [])

  useEffect(() => {
    return () => {
      if ('speechSynthesis' in window) window.speechSynthesis.cancel()
    }
  }, [])

  const sendMessage = (text) => {
    const clean = text.trim()
    if (!clean) return
    const userMessage = { id: Date.now(), role: 'user', text: clean, time: 'Now' }
    const reply = {
      id: Date.now() + 1,
      role: 'assistant',
      text: `I received your message: "${clean}". This is the frontend preview, so I can demonstrate the conversation interface for now. When the FastAPI and AI backend are connected, I will be able to answer using the AI agent and your saved context.`,
      time: 'Now',
    }
    setMessages((current) => [...current, userMessage])
    setInput('')
    setThinking(true)
    window.setTimeout(() => {
      setMessages((current) => [...current, reply])
      setThinking(false)
    }, 850)
  }

  const speak = (text) => {
    if (!('speechSynthesis' in window)) {
      window.alert('Speech output is not supported in this browser.')
      return
    }
    window.speechSynthesis.cancel()
    const utterance = new SpeechSynthesisUtterance(text)
    utterance.lang = 'uz-UZ'
    utterance.onstart = () => setSpeaking(true)
    utterance.onend = () => setSpeaking(false)
    utterance.onerror = () => setSpeaking(false)
    window.speechSynthesis.speak(utterance)
  }

  const startListening = () => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
    if (!SpeechRecognition) {
      window.alert('Speech recognition is not supported in this browser. Try a supported version of Chrome.')
      return
    }
    if (listening) return
    const recognition = new SpeechRecognition()
    recognition.lang = 'uz-UZ'
    recognition.interimResults = false
    recognition.continuous = false
    recognition.onstart = () => setListening(true)
    recognition.onend = () => setListening(false)
    recognition.onerror = () => setListening(false)
    recognition.onresult = (event) => {
      const transcript = event.results?.[0]?.[0]?.transcript || ''
      if (transcript) sendMessage(transcript)
    }
    recognition.start()
  }

  const addTask = (task) => {
    const clean = task.trim()
    if (!clean) return
    setTasks((current) => [...current, { id: Date.now(), title: clean, done: false }])
  }

  const toggleTask = (id) => setTasks((current) =>
    current.map((task) => task.id === id ? { ...task, done: !task.done } : task)
  )

  const addNote = (note) => {
    const clean = note.trim()
    if (clean) setNotes((current) => [...current, { id: Date.now(), text: clean }])
  }

  const content = useMemo(() => {
    if (activePage === 'Chat') {
      return (
        <div className="chat-layout">
          <AssistantPanel
            messages={messages}
            input={input}
            setInput={setInput}
            onSend={sendMessage}
            onListen={startListening}
            listening={listening}
            speaking={speaking}
            thinking={thinking}
            onSpeak={speak}
            onImageCapture={handleImageCapture}
          />
          <RightPanel tasks={tasks} notes={notes} onNavigate={handleNavigation} />
        </div>
      )
    }
    if (activePage === 'Dashboard') {
      return (
        <section className="page-grid">
          <div className="stat-card"><span className="stat-icon blue">✦</span><span className="muted">Workspace</span><strong>Ready</strong><small>Your assistant workspace is set up.</small></div>
          <div className="stat-card"><span className="stat-icon purple">✓</span><span className="muted">Tasks</span><strong>{tasks.filter(t => !t.done).length} pending</strong><small>{tasks.filter(t => t.done).length} completed</small></div>
          <div className="stat-card"><span className="stat-icon cyan">▤</span><span className="muted">Notes</span><strong>{notes.length}</strong><small>Notes saved in this session</small></div>
          <div className="wide-card"><h3>Welcome to Diyorbek AI</h3><p>Your personal assistant workspace. Use the navigation on the left to explore chat, tasks, calendar, notes, and integrations.</p><button className="primary-button" onClick={() => setActivePage('Chat')}>Open assistant <span>→</span></button></div>
        </section>
      )
    }
    if (activePage === 'Tasks') {
      return <TasksPage tasks={tasks} onAdd={addTask} onToggle={toggleTask} />
    }
    if (activePage === 'Notes') {
      return <NotesPage notes={notes} onAdd={addNote} />
    }
    if (activePage === 'Calendar') {
      return <section className="wide-card empty-page"><div className="empty-icon">▦</div><h3>Your calendar</h3><p>Calendar events will appear here when calendar functionality is connected.</p><span className="coming-soon">Coming in a later stage</span></section>
    }
    if (activePage === 'Integrations') {
      if (selectedIntegration === 'Camera') {
        return (
          <CameraManager
            onBack={() => setSelectedIntegration(null)}
          />
        )
      }

      const integrations = [
        { name: 'Google Calendar', icon: '◷' },
        { name: 'Gmail', icon: '✉' },
        { name: 'Telegram', icon: '➤' },
        { name: 'Search', icon: '⌕' },
      ]

      return (
        <section className="integration-grid">
          {integrations.map((item) => (
            <div className="integration-card" key={item.name}>
              <div className="integration-symbol">{item.icon}</div>
              <div>
                <h3>{item.name}</h3>
                <p>Connect this service in a future backend stage.</p>
              </div>
              <span className="coming-soon">Not connected</span>
            </div>
          ))}

          <div
            className="integration-card camera-integration-card"
            role="button"
            tabIndex={0}
            style={{ cursor: 'pointer' }}
            onClick={() => setSelectedIntegration('Camera')}
            onKeyDown={(event) => {
              if (event.key === 'Enter' || event.key === ' ') {
                event.preventDefault()
                setSelectedIntegration('Camera')
              }
            }}
          >
            <div className="integration-symbol">◉</div>
            <div>
              <h3>Camera System</h3>
              <p>Manage USB, phone, and IP cameras in one place.</p>
            </div>
            <span className="coming-soon">Open Camera Manager →</span>
          </div>
        </section>
      )
    }
    return <section className="wide-card settings-card"><h3>Preferences</h3><div className="setting-row"><div><strong>Appearance</strong><p>Dark navy theme</p></div><span className="setting-value">Dark</span></div><div className="setting-row"><div><strong>Assistant voice</strong><p>Browser speech synthesis</p></div><span className="setting-value">Available</span></div><div className="setting-row"><div><strong>Backend connection</strong><p>AI responses and persistent data</p></div><span className="status-pill">Not connected</span></div></section>
  }, [activePage, selectedIntegration, messages, input, listening, speaking, thinking, tasks, notes, handleImageCapture, handleNavigation])

  return (
    <div className="app-shell">
      <Sidebar activePage={activePage} onNavigate={handleNavigation} />
      <main className="main-area">
        <header className="topbar">
          <div className="mobile-brand"><span className="brand-mark">✦</span> Diyorbek AI</div>
          <div className="page-heading"><h1>{title[0]}</h1><p>{title[1]}</p></div>
          <button className="profile-button" aria-label="Account profile">DE</button>
        </header>
        {content}
        <footer className="app-footer"><span>✦ Diyorbek AI</span><span>Personal Assistant · Frontend preview</span></footer>
      </main>
    </div>
  )
}

function TasksPage({ tasks, onAdd, onToggle }) {
  const [value, setValue] = useState('')
  return <section className="wide-card list-page">
    <div className="section-heading"><div><h3>Task list</h3><p>Tasks added here are kept in this browser session.</p></div><span className="count-pill">{tasks.length} total</span></div>
    <form className="add-row" onSubmit={(e) => { e.preventDefault(); onAdd(value); setValue('') }}>
      <input value={value} onChange={e => setValue(e.target.value)} placeholder="Add a new task..." />
      <button className="primary-button" type="submit">Add task <span>+</span></button>
    </form>
    <div className="task-list">{tasks.length === 0 ? <div className="empty-state">No tasks yet. Add your first task above.</div> : tasks.map(task => <label className={`task-row ${task.done ? 'is-done' : ''}`} key={task.id}><input type="checkbox" checked={task.done} onChange={() => onToggle(task.id)} /><span>{task.title}</span><small>{task.done ? 'Completed' : 'To do'}</small></label>)}</div>
  </section>
}

function NotesPage({ notes, onAdd }) {
  const [value, setValue] = useState('')
  return <section className="wide-card list-page">
    <div className="section-heading"><div><h3>Quick notes</h3><p>Capture an idea before you forget it.</p></div><span className="count-pill">{notes.length} notes</span></div>
    <form className="add-row note-add" onSubmit={(e) => { e.preventDefault(); onAdd(value); setValue('') }}>
      <textarea value={value} onChange={e => setValue(e.target.value)} placeholder="Write a note..." rows="3" />
      <button className="primary-button" type="submit">Save note <span>+</span></button>
    </form>
    <div className="notes-grid">{notes.length === 0 ? <div className="empty-state">No notes yet. Your saved notes will appear here.</div> : notes.map(note => <article className="note-card" key={note.id}><span>NOTE</span><p>{note.text}</p></article>)}</div>
  </section>
}

export default App
