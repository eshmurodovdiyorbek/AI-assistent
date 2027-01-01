
import { useEffect, useRef, useState } from 'react'
import CameraCapture from '../camera/CameraCapture'
import './AssistantPanel.css'

function RobotAvatar({ listening, thinking, speaking }) {
  const state = listening
    ? 'listening'
    : thinking
      ? 'thinking'
      : speaking
        ? 'speaking'
        : 'idle'

  return (
    <div
      className={`robot-stage robot-${state}`}
      aria-label={`Diyorbek AI robot: ${state}`}
    >
      <div className="robot-aura" />
      <div className="robot-halo">
        <span className="halo-light" />
      </div>

      <div className="robot-avatar">
        {/* Robot bosh qismi */}
        <div className="robot-head">
          <div className="robot-head-highlight" />

          <div className="robot-ear robot-ear-left">
            <span />
          </div>

          <div className="robot-ear robot-ear-right">
            <span />
          </div>

          <div className="robot-visor">
            <div className="robot-eye robot-eye-left">
              <span />
            </div>

            <div className="robot-eye robot-eye-right">
              <span />
            </div>

            <div className="robot-mouth">
              <span />
            </div>
          </div>
        </div>

        {/* Bo'yin */}
        <div className="robot-neck">
          <span />
        </div>

        {/* Yelka va ko'krak */}
        <div className="robot-upper-body">
          <div className="robot-shoulder robot-shoulder-left" />
          <div className="robot-shoulder robot-shoulder-right" />

          <div className="robot-chest">
            <div className="robot-chest-inner">
              <div className="robot-core">
                <span>✧</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Robot holati */}
      <div className="robot-state-label">
        <span className="state-pulse" />
        {listening
          ? 'I AM LISTENING'
          : thinking
            ? 'THINKING'
            : speaking
              ? 'SPEAKING'
              : 'READY TO ASSIST'}
      </div>

      {/* Ovoz animatsiyasi */}
      {speaking && (
        <div className="robot-sound-wave" aria-hidden="true">
          {Array.from({ length: 19 }, (_, index) => (
            <i
              key={index}
              style={{
                '--bar-height': `${9 + ((index * 17) % 25)}px`,
                '--bar-delay': `${index * 40}ms`,
              }}
            />
          ))}
        </div>
      )}
    </div>
  )
}

export default function AssistantPanel({
  messages,
  input,
  setInput,
  onSend,
  onListen,
  listening,
  speaking,
  thinking,
  onSpeak,
  onImageCapture,
}) {
  const bottomRef = useRef(null)
  const [showCamera, setShowCamera] = useState(false)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({
      behavior: 'smooth',
      block: 'end',
    })
  }, [messages, thinking])

  const handlePrompt = (text) => {
    onSend(text)
  }

  return (
    <section className="assistant-panel">

      {/* Yuqori panel */}
      <div className="assistant-panel-top">
        <div className="online-dot" />
        <span>DIYORBEK AI · LIVE ASSISTANT</span>
        <span className="secure-label">● Private workspace</span>
      </div>

      {/* Asosiy robot interfeysi */}
      <div className="assistant-hero">

        <div className="hero-greeting">
          Hello, <span>I`m Diyorbek<br />AI agent</span> 👋
        </div>

        <h2>How can I help you today?</h2>

        <div className="robot-presentation">

          {/* Chap yuqoridagi prompt */}
          <button
            type="button"
            className="robot-prompt prompt-left-top"
            onClick={() =>
              handlePrompt('Create a content plan for this month')
            }
          >
            Create a content plan for this month
          </button>

          {/* O'ng yuqoridagi prompt */}
          <button
            type="button"
            className="robot-prompt prompt-right-top"
            onClick={() =>
              handlePrompt("What's the weather like tomorrow?")
            }
          >
            What's the weather like tomorrow?
          </button>

          {/* Chap pastdagi prompt */}
          <button
            type="button"
            className="robot-prompt prompt-left-bottom"
            onClick={() =>
              handlePrompt('Summarize this PDF document')
            }
          >
            Summarize this PDF document
          </button>

          {/* O'ng pastdagi prompt */}
          <button
            type="button"
            className="robot-prompt prompt-right-bottom"
            onClick={() =>
              handlePrompt('Help me write an email to my team')
            }
          >
            Help me write an email to my team
          </button>

          <RobotAvatar
            listening={listening}
            thinking={thinking}
            speaking={speaking}
          />

        </div>

        {/* Tezkor amallar */}
        <div className="quick-prompts">
          <button
            type="button"
            onClick={() => handlePrompt('Help me plan my day')}
          >
            ✦ Plan my day
          </button>

          <button
            type="button"
            onClick={() =>
              handlePrompt('Give me a productivity tip')
            }
          >
            ⌁ Productivity tip
          </button>

          <button
            type="button"
            onClick={() =>
              handlePrompt('What can you help me with?')
            }
          >
            + What can you do?
          </button>
        </div>

      </div>

      {/* Suhbatlar tarixi */}
      <div className="conversation-drawer">

        <div className="conversation-heading">
          <span>CONVERSATION</span>
          <span>{messages.length} messages</span>
        </div>

        <div className="conversation">

          {messages.map((message) => (
            <article
              className={`message-row ${message.role}`}
              key={message.id}
            >

              {message.role === 'assistant' && (
                <div className="message-avatar">✦</div>
              )}

              <div className="message-content">

                <div className="message-meta">
                  {message.role === 'assistant'
                    ? 'Diyorbek AI'
                    : 'You'}

                  <span>{message.time}</span>
                </div>

                <div className="message-bubble">
                  {message.text}
                </div>

                {message.role === 'assistant' && (
                  <button
                    type="button"
                    className="message-speak"
                    onClick={() => onSpeak(message.text)}
                    title="Read message aloud"
                  >
                    ▶ Listen
                  </button>
                )}

              </div>

              {message.role === 'user' && (
                <div className="user-message-avatar">D</div>
              )}

            </article>
          ))}

          {thinking && (
            <div className="thinking-line">
              <span />
              <span />
              <span />
              Diyorbek AI is thinking...
            </div>
          )}

          <div ref={bottomRef} />

        </div>
      </div>

      {/* Pastki ovozli va matnli boshqaruv */}
      <div className="assistant-bottom">

        <div
          className={`voice-status ${
            listening ? 'is-listening' : ''
          } ${speaking ? 'is-speaking' : ''} ${
            thinking ? 'is-thinking' : ''
          }`}
        >

          <span className="voice-orb">
            {listening
              ? '◉'
              : speaking
                ? '♫'
                : thinking
                  ? '⋯'
                  : '✦'}
          </span>

          <div>
            <strong>
              {listening
                ? 'Listening to you...'
                : thinking
                  ? 'Preparing an answer...'
                  : speaking
                    ? 'Assistant is speaking...'
                    : 'Ready when you are'}
            </strong>

            <span>
              {listening
                ? 'Speak clearly into your microphone'
                : 'Use your voice or type a message'}
            </span>
          </div>

          <span className="voice-state">
            {listening
              ? 'LISTENING'
              : thinking
                ? 'THINKING'
                : speaking
                  ? 'SPEAKING'
                  : 'READY'}
          </span>

        </div>

        {/* Kamera oynasi */}
        {showCamera && (
          <div className="camera-capture-panel">
            <CameraCapture
              onCapture={(imageFile) => {
                onImageCapture?.(imageFile)
              }}
            />
          </div>
        )}

        {/* Matn kiritish */}
        <form
          className="composer"
          onSubmit={(event) => {
            event.preventDefault()

            if (input.trim()) {
              onSend(input)
            }
          }}
        >

          <button
            type="button"
            className={`mic-button ${listening ? 'recording' : ''}`}
            onClick={onListen}
            title="Speak to assistant"
            aria-label="Use microphone"
          >
            <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="9" y="2.8" width="6" height="12" rx="3"/><path d="M5.8 11.5a6.2 6.2 0 0 0 12.4 0M12 17.8V21m-3.5 0h7"/></svg>
          </button>

          <input
            value={input}
            onChange={(event) => setInput(event.target.value)}
            placeholder="Message Diyorbek AI..."
            aria-label="Message Diyorbek AI"
          />

          <button
            type="button"
            className={`camera-button ${showCamera ? 'active' : ''}`}
            onClick={() => setShowCamera((current) => !current)}
            title={showCamera ? 'Close camera' : 'Open camera'}
            aria-label={showCamera ? 'Close camera' : 'Open camera'}
            aria-expanded={showCamera}
          >
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7.5h3l1.5-2h7l1.5 2h3a1.5 1.5 0 0 1 1.5 1.5v9A1.5 1.5 0 0 1 19 19.5H5A1.5 1.5 0 0 1 3.5 18V9A1.5 1.5 0 0 1 5 7.5Z"/><circle cx="12" cy="13" r="3.5"/></svg>
          </button>

          <button type="submit" className="send-button" disabled={!input.trim()} aria-label="Send message">
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="m4 4 17 8-17 8 3-8-3-8Z"/><path d="M7 12h14"/></svg>
          </button>

        </form>

        <div className="composer-hint">
          Connected to Diyorbek AI backend · Your messages are saved to your account
        </div>

      </div>

    </section>
  )
}
