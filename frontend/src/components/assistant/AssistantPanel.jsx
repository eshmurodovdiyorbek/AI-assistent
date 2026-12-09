
import { useEffect, useRef } from 'react'
import './AssistantPanel.css'

function RobotFace({ listening, thinking, speaking }) {
  const state = listening
    ? 'listening'
    : thinking
      ? 'thinking'
      : speaking
        ? 'speaking'
        : 'idle'

  return (
    <div
      className={`robot-face-stage robot-${state}`}
      aria-label={`Diyorbek AI robot: ${state}`}
    >
      <div className="face-aura" />
      <div className="face-ring face-ring-one" />
      <div className="face-ring face-ring-two" />

      <div className="robot-head">
        <div className="head-top-light" />

        <div className="head-side head-side-left">
          <span />
          <i />
        </div>

        <div className="head-side head-side-right">
          <span />
          <i />
        </div>

        <div className="head-shell">
          <div className="head-shell-highlight" />

          <div className="robot-visor">
            <div className="visor-reflection" />

            <div className="robot-eyes">
              <div className="robot-eye left-eye">
                <span />
              </div>
              <div className="robot-eye right-eye">
                <span />
              </div>
            </div>

            <div className="robot-nose-light" />

            <div className="robot-mouth">
              <span />
            </div>
          </div>

          <div className="jaw-section">
            <div className="jaw-line" />
            <div className="jaw-light" />
          </div>
        </div>

        <div className="neck-base">
          <span />
          <span />
          <span />
        </div>
      </div>

      <div className="face-energy">
        <span />
        <span />
        <span />
        <span />
      </div>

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

      {speaking && (
        <div className="face-sound-wave" aria-hidden="true">
          {Array.from({ length: 21 }, (_, index) => (
            <i
              key={index}
              style={{
                '--bar-height': `${9 + ((index * 13) % 25)}px`,
                '--bar-delay': `${index * 35}ms`,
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
}) {
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({
      behavior: 'smooth',
      block: 'end',
    })
  }, [messages, thinking])

  return (
    <section className="assistant-panel">
      <div className="assistant-panel-top">
        <div className="online-dot" />
        <span>DIYORBEK AI · LIVE ASSISTANT</span>
        <span className="secure-label">● Private workspace</span>
      </div>

      <div className="assistant-hero">
        <div className="hero-eyebrow">
          YOUR PERSONAL AI COMPANION
        </div>

        <h2>
          How can I help you <span>today?</span>
        </h2>

        <p>
          Talk naturally. I'm here to listen, think and help.
        </p>

        <RobotFace
          listening={listening}
          thinking={thinking}
          speaking={speaking}
        />

        <div className="quick-prompts">
          <button
            type="button"
            onClick={() => onSend('Help me plan my day')}
          >
            ✦ Plan my day
          </button>

          <button
            type="button"
            onClick={() => onSend('Give me a productivity tip')}
          >
            ⌁ Productivity tip
          </button>

          <button
            type="button"
            onClick={() => onSend('What can you help me with?')}
          >
            ＋ What can you do?
          </button>
        </div>
      </div>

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

        <form
          className="composer"
          onSubmit={(event) => {
            event.preventDefault()
            onSend(input)
          }}
        >
          <input
            value={input}
            onChange={(event) => setInput(event.target.value)}
            placeholder="Message Diyorbek AI..."
            aria-label="Message Diyorbek AI"
          />

          <button
            type="button"
            className={`mic-button ${
              listening ? 'recording' : ''
            }`}
            onClick={onListen}
            title="Speak to assistant"
            aria-label="Use microphone"
          >
            🎙
          </button>

          <button
            type="submit"
            className="send-button"
            disabled={!input.trim()}
            aria-label="Send message"
          >
            ➤
          </button>
        </form>

        <div className="composer-hint">
          Frontend preview · AI backend will be connected in the next stage
        </div>
      </div>
    </section>
  )
}
