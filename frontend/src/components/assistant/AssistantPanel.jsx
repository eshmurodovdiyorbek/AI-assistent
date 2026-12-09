import { useEffect, useRef } from 'react'
import './AssistantPanel.css'

export default function AssistantPanel({ messages, input, setInput, onSend, onListen, listening, speaking, onSpeak }) {
  const bottomRef = useRef(null)
  useEffect(() => {
  bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
}, [messages]);

  return <section className="assistant-panel">
    <div className="assistant-panel-top"><div className="online-dot" /><span>AI ASSISTANT</span><span className="secure-label">● Private workspace</span></div>
    <div className="conversation">
      {messages.map(message => <article className={`message-row ${message.role}`} key={message.id}>
        {message.role === 'assistant' && <div className="message-avatar">✦</div>}
        <div className="message-content"><div className="message-meta">{message.role === 'assistant' ? 'Diyorbek AI' : 'You'} <span>{message.time}</span></div><div className="message-bubble">{message.text}</div>
          {message.role === 'assistant' && <button className="message-speak" onClick={() => onSpeak(message.text)} title="Read message aloud">▶ Listen</button>}
        </div>
        {message.role === 'user' && <div className="user-message-avatar">D</div>}
      </article>)}
      <div ref={bottomRef} />
    </div>
    <div className="assistant-bottom">
      <div className={`voice-status ${listening ? 'is-listening' : ''} ${speaking ? 'is-speaking' : ''}`}>
        <span className="voice-orb">{listening ? '◉' : speaking ? '♫' : '✦'}</span>
        <div><strong>{listening ? 'Listening to you...' : speaking ? 'Assistant is speaking...' : 'Ready when you are'}</strong><span>{listening ? 'Speak clearly into your microphone' : 'Use your voice or type a message'}</span></div>
        <span className="voice-state">{listening ? 'LISTENING' : speaking ? 'SPEAKING' : 'READY'}</span>
      </div>
      <form className="composer" onSubmit={e => { e.preventDefault(); onSend(input) }}>
        <input value={input} onChange={e => setInput(e.target.value)} placeholder="Message Diyorbek AI..." aria-label="Message Diyorbek AI" />
        <button type="button" className={`mic-button ${listening ? 'recording' : ''}`} onClick={onListen} title="Speak to assistant">🎙</button>
        <button type="submit" className="send-button" disabled={!input.trim()} aria-label="Send message">➤</button>
      </form>
      <div className="composer-hint">Diyorbek AI can make mistakes. Check important information.</div>
    </div>
  </section>
}
