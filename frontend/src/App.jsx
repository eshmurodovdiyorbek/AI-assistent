
import Sidebar from './components/sidebar/Sidebar'
import './App.css'

function App() {
  return (
    <div className="app-container">
      <Sidebar />

      <main className="main-content">
        <header className="top-header">
          <div>
            <h1>Diyorbek AI</h1>
            <p>Your personal AI assistant</p>
          </div>

          <div className="user-profile">
            <span>DE</span>
          </div>
        </header>

        <div className="workspace">
          <section className="assistant-section">
            <div className="assistant-welcome">
              <div className="assistant-avatar">
                AI
              </div>

              <h2>Hello, Diyorbek!</h2>
              <p>How can I help you today?</p>
            </div>

            <div className="chat-input-area">
              <input
                type="text"
                placeholder="Ask me anything..."
              />

              <button className="voice-button">
                🎙
              </button>

              <button className="send-button">
                ➤
              </button>
            </div>
          </section>

          <aside className="right-panel">
            <h2>Dashboard</h2>

            <div className="dashboard-card">
              <h3>Today's Tasks</h3>
              <p>No tasks yet</p>
            </div>

            <div className="dashboard-card">
              <h3>Productivity</h3>
              <p>Welcome to your workspace</p>
            </div>

            <div className="dashboard-card">
              <h3>Integrations</h3>
              <p>Manage your connected services</p>
            </div>
          </aside>
        </div>
      </main>
    </div>
  )
}

export default App
