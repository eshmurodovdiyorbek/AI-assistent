
import { useCallback, useEffect, useRef, useState } from 'react'
import { useConversation } from '@elevenlabs/react'

import elevenLabsService from './services/elevenLabsService'
import Sidebar from './components/sidebar/Sidebar'
import AssistantPanel from './components/assistant/AssistantPanel'
import CameraManager from './components/camera/CameraManager'
import RightPanel from './components/dashboard/RightPanel'
import AuthPage from './components/auth/AuthPage'

import {
  CalendarPage,
  DashboardPage,
  IntegrationsPage,
  NotesPage,
  NotificationsPage,
  SettingsPage,
  TasksPage,
} from './components/pages/WorkspacePages'

import { useAuth } from './context/AuthContext'
import authService from './services/authService'
import assistantService from './services/assistantService'
import taskService from './services/taskService'
import noteService from './services/noteService'
import calendarService from './services/calendarService'
import integrationService from './services/integrationService'
import notificationService from './services/notificationService'

import './App.css'

const PAGE_TITLES = {
  Chat: ['Your personal AI assistant', 'Talk, ask, plan, and get things done.'],
  Dashboard: ['Your dashboard', 'A quick overview of your workspace.'],
  Tasks: ['Your tasks', 'Keep track of the things you want to complete.'],
  Calendar: ['Your calendar', 'Plan your day and keep important dates in view.'],
  Notes: ['Your notes', 'Capture ideas and useful information.'],
  Integrations: ['Integrations', 'Connect the tools you use every day.'],
  Notifications: ['Notifications', 'Updates and reminders from your assistant.'],
  Settings: ['Settings', 'Manage your account and assistant experience.'],
}

function toChatMessage(role, text, id = crypto.randomUUID()) {
  return {
    id,
    role,
    text,
    time: new Date().toLocaleTimeString([], {
      hour: '2-digit',
      minute: '2-digit',
    }),
  }
}

function App() {
  const { user, loading: authLoading, logout, updateUser } = useAuth()

  const [activePage, setActivePage] = useState('Chat')
  const [selectedIntegration, setSelectedIntegration] = useState(null)

  const [messages, setMessages] = useState([
    toChatMessage(
      'assistant',
      'Salom! Men Shaxrezodaman. Menga yozishingiz yoki mikrofon orqali gaplashishingiz mumkin.'
    ),
  ])

  const [input, setInput] = useState('')
  const [listening, setListening] = useState(false)
  const [speaking, setSpeaking] = useState(false)
  const [thinking, setThinking] = useState(false)
  const [chatError, setChatError] = useState('')
  const [workspaceLoading, setWorkspaceLoading] = useState(false)

  // ElevenLabs real-time voice conversation
  const conversation = useConversation({
    onConnect: () => {
      setListening(true)
      setChatError('')
    },

    onDisconnect: () => {
      setListening(false)
      setSpeaking(false)
    },

    onMessage: (message) => {
      // ElevenLabs manages the live voice exchange.
      // Keep the event available for debugging without duplicating chat messages.
      console.log('ElevenLabs message:', message)
    },

    onError: (error) => {
      console.error('ElevenLabs error:', error)
      setListening(false)
      setSpeaking(false)
      setChatError(
        'ElevenLabs ovozli suhbatida xatolik yuz berdi. Qayta urinib ko‘ring.'
      )
    },
  })

  const [tasks, setTasks] = useState([])
  const [notes, setNotes] = useState([])
  const [events, setEvents] = useState([])
  const [integrations, setIntegrations] = useState([])
  const [notifications, setNotifications] = useState([])
  const [unreadCount, setUnreadCount] = useState(0)

  const [taskError, setTaskError] = useState('')
  const [noteError, setNoteError] = useState('')
  const [calendarError, setCalendarError] = useState('')
  const [integrationError, setIntegrationError] = useState('')
  const [notificationError, setNotificationError] = useState('')

  const [tasksLoading, setTasksLoading] = useState(false)
  const [notesLoading, setNotesLoading] = useState(false)
  const [calendarLoading, setCalendarLoading] = useState(false)
  const [notificationsLoading, setNotificationsLoading] = useState(false)

  const userId = user?.id
  const userFirstName = user?.full_name?.split(' ')[0] || ''

  const conversationStorageKey = userId
    ? `diyorbek_conversation_${userId}`
    : null

  const messagesStorageKey = userId
    ? `diyorbek_messages_${userId}`
    : null

  const conversationIdRef = useRef(null)
  const recognitionRef = useRef(null)

  const navigate = useCallback((page) => {
    setActivePage(page)

    if (page !== 'Integrations') {
      setSelectedIntegration(null)
    }
  }, [])

  // Load tasks
  const loadTasks = useCallback(async () => {
    setTasksLoading(true)
    setTaskError('')

    try {
      setTasks(await taskService.getAll())
    } catch (error) {
      setTaskError(error.message)
    } finally {
      setTasksLoading(false)
    }
  }, [])

  // Load notes
  const loadNotes = useCallback(async () => {
    setNotesLoading(true)
    setNoteError('')

    try {
      setNotes(await noteService.getAll())
    } catch (error) {
      setNoteError(error.message)
    } finally {
      setNotesLoading(false)
    }
  }, [])

  // Load calendar
  const loadCalendar = useCallback(async () => {
    setCalendarLoading(true)
    setCalendarError('')

    try {
      setEvents(await calendarService.getAll())
    } catch (error) {
      setCalendarError(error.message)
    } finally {
      setCalendarLoading(false)
    }
  }, [])

  // Load integrations
  const loadIntegrations = useCallback(async () => {
    setIntegrationError('')

    try {
      setIntegrations(await integrationService.getAll())
    } catch (error) {
      setIntegrationError(error.message)
    }
  }, [])

  // Load notifications
  const loadNotifications = useCallback(async () => {
    setNotificationsLoading(true)
    setNotificationError('')

    try {
      const [list, count] = await Promise.all([
        notificationService.getAll(),
        notificationService.getUnreadCount(),
      ])

      setNotifications(list.notifications || [])
      setUnreadCount(count.unread_count || 0)
    } catch (error) {
      setNotificationError(error.message)
    } finally {
      setNotificationsLoading(false)
    }
  }, [])

  // Reload workspace
  const reloadWorkspace = useCallback(async () => {
    setWorkspaceLoading(true)

    await Promise.allSettled([
      loadTasks(),
      loadNotes(),
      loadCalendar(),
      loadIntegrations(),
      loadNotifications(),
    ])

    setWorkspaceLoading(false)
  }, [
    loadTasks,
    loadNotes,
    loadCalendar,
    loadIntegrations,
    loadNotifications,
  ])

  // Load user workspace and conversation history
  useEffect(() => {
    if (!userId) return

    reloadWorkspace()

    conversationIdRef.current =
      localStorage.getItem(conversationStorageKey) || null

    try {
      const storedMessages = JSON.parse(
        localStorage.getItem(messagesStorageKey) || '[]'
      )

      if (Array.isArray(storedMessages) && storedMessages.length) {
        setMessages(storedMessages)
      } else {
        setMessages([
          toChatMessage(
            'assistant',
            `Salom, ${userFirstName}! Men Shaxrezodaman. Sizga qanday yordam bera olaman?`
          ),
        ])
      }
    } catch {
      setMessages([
        toChatMessage(
          'assistant',
          'Salom! Men Shaxrezodaman. Sizga qanday yordam bera olaman?'
        ),
      ])
    }
  }, [
    userId,
    userFirstName,
    reloadWorkspace,
    conversationStorageKey,
    messagesStorageKey,
  ])

  // Save messages
  useEffect(() => {
    if (messagesStorageKey) {
      localStorage.setItem(
        messagesStorageKey,
        JSON.stringify(messages)
      )
    }
  }, [messages, messagesStorageKey])

  // Cleanup
  useEffect(() => {
    return () => {
      if ('speechSynthesis' in window) {
        window.speechSynthesis.cancel()
      }

      recognitionRef.current?.stop?.()
      conversation.endSession?.()
    }
  }, [])

  // Send text message to existing Groq + LangGraph backend
  const sendMessage = useCallback(async (rawText) => {
    const clean = rawText.trim()

    if (!clean || thinking) return

    setChatError('')
    setInput('')

    setMessages((current) => [
      ...current,
      toChatMessage('user', clean),
    ])

    setThinking(true)

    try {
      const response = await assistantService.chat(
        clean,
        conversationIdRef.current
      )

      conversationIdRef.current = response.conversation_id

      if (conversationStorageKey) {
        localStorage.setItem(
          conversationStorageKey,
          response.conversation_id
        )
      }

      setMessages((current) => [
        ...current,
        toChatMessage(
          'assistant',
          response.message,
          response.message_id
        ),
      ])
    } catch (error) {
      setChatError(error.message)

      setMessages((current) => [
        ...current,
        toChatMessage(
          'assistant',
          `I could not complete that request. ${error.message}`
        ),
      ])
    } finally {
      setThinking(false)
    }
  }, [thinking, conversationStorageKey])

  // Existing browser speech output
  const speak = useCallback((text) => {
    if (!('speechSynthesis' in window)) {
      setChatError('This browser does not support speech output.')
      return
    }

    window.speechSynthesis.cancel()

    const utterance = new SpeechSynthesisUtterance(text)
    utterance.lang = 'uz-UZ'

    utterance.onstart = () => setSpeaking(true)
    utterance.onend = () => setSpeaking(false)
    utterance.onerror = () => setSpeaking(false)

    window.speechSynthesis.speak(utterance)
  }, [])

  // Start/stop the authenticated ElevenLabs voice session.
  const startListening = useCallback(async () => {
    if (conversation.status === 'connected') {
      try {
        await conversation.endSession()
      } catch (error) {
        console.error('ElevenLabs disconnect error:', error)
        setChatError('Ovozli suhbatni to‘xtatishda xatolik yuz berdi.')
      }
      return
    }

    if (conversation.status === 'connecting' || thinking) return

    setChatError('')

    try {
      // Ask for microphone permission from a user-initiated click.
      const permissionStream = await navigator.mediaDevices.getUserMedia({ audio: true })
      permissionStream.getTracks().forEach((track) => track.stop())

      const tokenResponse = await elevenLabsService.getConversationToken()
      const conversationToken = tokenResponse?.token

      if (!conversationToken) {
        throw new Error('Backend ElevenLabs conversation token qaytarmadi.')
      }

      await conversation.startSession({
        conversationToken,
        userId: userId ? String(userId) : undefined,
      })
    } catch (error) {
      console.error('ElevenLabs start error:', error)
      setListening(false)
      setChatError(
        error?.message || 'ElevenLabs bilan ovozli suhbatni boshlab bo‘lmadi.'
      )
    }
  }, [conversation, thinking, userId])

  // Camera image capture
  const handleImageCapture = useCallback((file) => {
    if (!file) return

    setMessages((current) => [
      ...current,
      toChatMessage(
        'user',
        `📷 Image captured: ${file.name}. Open Integrations → Camera System to select a registered camera and analyze an image.`
      ),
    ])
  }, [])

  // Task functions
  const createTask = async (data) => {
    try {
      await taskService.create(data)
      await loadTasks()
      return true
    } catch (error) {
      setTaskError(error.message)
      return false
    }
  }

  const completeTask = async (id) => {
    try {
      await taskService.complete(id)
      await loadTasks()
    } catch (error) {
      setTaskError(error.message)
    }
  }

  const deleteTask = async (id) => {
    if (!window.confirm('Delete this task?')) return

    try {
      await taskService.remove(id)
      await loadTasks()
    } catch (error) {
      setTaskError(error.message)
    }
  }

  // Note functions
  const createNote = async (data) => {
    try {
      await noteService.create(data)
      await loadNotes()
      return true
    } catch (error) {
      setNoteError(error.message)
      return false
    }
  }

  const deleteNote = async (id) => {
    if (!window.confirm('Delete this note?')) return

    try {
      await noteService.remove(id)
      await loadNotes()
    } catch (error) {
      setNoteError(error.message)
    }
  }

  // Calendar functions
  const createEvent = async (data) => {
    try {
      await calendarService.create(data)
      await loadCalendar()
      return true
    } catch (error) {
      setCalendarError(error.message)
      return false
    }
  }

  const deleteEvent = async (id) => {
    if (!window.confirm('Delete this calendar event?')) return

    try {
      await calendarService.remove(id)
      await loadCalendar()
    } catch (error) {
      setCalendarError(error.message)
    }
  }

  // Notification functions
  const markNotificationRead = async (id) => {
    try {
      await notificationService.markRead(id)
      await loadNotifications()
    } catch (error) {
      setNotificationError(error.message)
    }
  }

  const markAllNotificationsRead = async () => {
    try {
      await notificationService.markAllRead()
      await loadNotifications()
    } catch (error) {
      setNotificationError(error.message)
    }
  }

  const deleteNotification = async (id) => {
    try {
      await notificationService.remove(id)
      await loadNotifications()
    } catch (error) {
      setNotificationError(error.message)
    }
  }

  // Profile
  const saveProfile = async (data) => {
    const updated = await authService.updateProfile(data)
    updateUser(updated)
  }

  // Logout
  const handleLogout = async () => {
    await logout()
    setActivePage('Chat')
    conversationIdRef.current = null
  }

  if (authLoading) {
    return (
      <div className="app-loading">
        <div className="loading-orbit" />
        <span>Shaxrezoda yuklanmoqda...</span>
      </div>
    )
  }

  if (!user) {
    return <AuthPage />
  }

  const title =
    activePage === 'Integrations' && selectedIntegration === 'Camera'
      ? [
          'Camera System',
          'Manage your registered USB, phone, and IP cameras.',
        ]
      : PAGE_TITLES[activePage] || PAGE_TITLES.Chat

  const normalizedTasks = tasks.map((task) => ({
    ...task,
    done: task.is_completed,
  }))

  let content

  if (activePage === 'Chat') {
    content = (
      <div className="chat-layout">
        <div className="chat-main-column">
          {chatError && (
            <div className="workspace-error chat-error-banner">
              {chatError}
            </div>
          )}

          <AssistantPanel
            messages={messages}
            input={input}
            setInput={setInput}
            onSend={sendMessage}
            onListen={startListening}
            listening={listening}
            speaking={speaking || conversation.isSpeaking}
            thinking={thinking}
            onSpeak={speak}
            onImageCapture={handleImageCapture}
          />
        </div>

        <RightPanel
          tasks={normalizedTasks}
          notes={notes}
          onNavigate={navigate}
          user={user}
          integrations={integrations}
        />
      </div>
    )
  } else if (activePage === 'Dashboard') {
    content = (
      <DashboardPage
        user={user}
        tasks={tasks}
        notes={notes}
        events={events}
        integrations={integrations}
        onNavigate={navigate}
      />
    )
  } else if (activePage === 'Tasks') {
    content = (
      <TasksPage
        tasks={tasks}
        loading={tasksLoading}
        error={taskError}
        onCreate={createTask}
        onComplete={completeTask}
        onDelete={deleteTask}
      />
    )
  } else if (activePage === 'Notes') {
    content = (
      <NotesPage
        notes={notes}
        loading={notesLoading}
        error={noteError}
        onCreate={createNote}
        onDelete={deleteNote}
      />
    )
  } else if (activePage === 'Calendar') {
    content = (
      <CalendarPage
        events={events}
        loading={calendarLoading}
        error={calendarError}
        onCreate={createEvent}
        onDelete={deleteEvent}
      />
    )
  } else if (
    activePage === 'Integrations' &&
    selectedIntegration === 'Camera'
  ) {
    content = (
      <CameraManager
        onBack={() => setSelectedIntegration(null)}
      />
    )
  } else if (activePage === 'Integrations') {
    content = (
      <IntegrationsPage
        connections={integrations}
        onRefresh={loadIntegrations}
        error={integrationError}
        onOpenCamera={() => setSelectedIntegration('Camera')}
      />
    )
  } else if (activePage === 'Notifications') {
    content = (
      <NotificationsPage
        notifications={notifications}
        loading={notificationsLoading}
        error={notificationError}
        onRead={markNotificationRead}
        onReadAll={markAllNotificationsRead}
        onDelete={deleteNotification}
      />
    )
  } else {
    content = (
      <SettingsPage
        user={user}
        onSave={saveProfile}
        onLogout={handleLogout}
      />
    )
  }

  return (
    <div className="app-shell">
      <Sidebar
        activePage={activePage}
        onNavigate={navigate}
        user={user}
        onLogout={handleLogout}
        unreadCount={unreadCount}
      />

      <main className="main-area">
        <header className="topbar">
          <div className="mobile-brand">
            <span className="brand-mark">✦</span> Diyorbek AI
          </div>

          <div className="page-heading">
            <h1>{title[0]}</h1>
            <p>{title[1]}</p>
          </div>

          <div className="topbar-actions">
            <span className="backend-status">
              <i /> Backend connected
            </span>

            <button
              className="notification-button"
              aria-label="Notifications"
              onClick={() => navigate('Notifications')}
            >
              ♧
              {unreadCount > 0 && (
                <b>{unreadCount > 9 ? '9+' : unreadCount}</b>
              )}
            </button>

            <button
              className="profile-button"
              aria-label="Account settings"
              onClick={() => navigate('Settings')}
            >
              {(user.full_name || 'D')
                .split(' ')
                .map((part) => part[0])
                .slice(0, 2)
                .join('')
                .toUpperCase()}
            </button>
          </div>
        </header>

        {workspaceLoading && (
          <div className="sync-line">
            Syncing your workspace…
          </div>
        )}

        {content}

        <footer className="app-footer">
          <span>✦ Diyorbek AI</span>
          <span>Personal Assistant · Connected to FastAPI</span>
        </footer>
      </main>
    </div>
  )
}

export default App
