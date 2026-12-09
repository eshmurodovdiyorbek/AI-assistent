import { useEffect, useRef } from 'react'
import './AssistantPanel.css'

function RobotAvatar({ listening, thinking, speaking }) {
  const state = listening ? 'listening' : thinking ? 'thinking' : speaking ? 'speaking' : 'idle'
  return (
    <div className={`robot-stage robot-${state}`} aria-label={`Robot assistant: ${state}`}>
      <div className="robot-aura" />
      <div className="robot-orbit orbit-one" />
      <div className="robot-orbit orbit-two" />
      <div className="robot-ground" />
      <svg className="robot-svg" viewBox="0 0 340 470" role="img" aria-label="Full body futuristic humanoid robot">
        <defs>
          <linearGradient id="armor" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stopColor="#ffffff"/><stop offset=".48" stopColor="#b9c9dc"/><stop offset="1" stopColor="#647d9a"/></linearGradient>
          <linearGradient id="darkArmor" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stopColor="#405875"/><stop offset="1" stopColor="#101e35"/></linearGradient>
          <linearGradient id="blueLight" x1="0" x2="1"><stop offset="0" stopColor="#4ce5ff"/><stop offset="1" stopColor="#4388ff"/></linearGradient>
          <filter id="glow"><feGaussianBlur stdDeviation="5" result="blur"/><feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
        </defs>
        <ellipse cx="170" cy="452" rx="76" ry="10" fill="#071326" opacity=".8"/>
        {/* legs */}
        <path d="M137 305 L116 370 L120 425 Q122 437 137 437 L151 432 L158 369 L166 315Z" fill="url(#armor)" stroke="#8198b4" strokeWidth="2"/>
        <path d="M176 315 L184 369 L190 432 L205 438 Q220 438 220 425 L224 370 L202 305Z" fill="url(#armor)" stroke="#8198b4" strokeWidth="2"/>
        <path d="M120 418 L151 418 L153 435 L143 448 L105 449 Q98 447 104 438Z" fill="url(#darkArmor)" stroke="#718ba9" strokeWidth="2"/>
        <path d="M190 418 L220 418 L236 438 Q242 447 232 449 L194 448 L185 435Z" fill="url(#darkArmor)" stroke="#718ba9" strokeWidth="2"/>
        <path d="M133 344 L151 350 M190 350 L208 344" stroke="#55dfff" strokeWidth="4" strokeLinecap="round" opacity=".8"/>
        {/* arms */}
        <path d="M111 174 Q91 178 82 204 L60 273 Q55 290 68 296 Q81 301 88 284 L116 226 L132 202Z" fill="url(#armor)" stroke="#829ab6" strokeWidth="2"/>
        <path d="M229 174 Q249 178 258 204 L280 273 Q285 290 272 296 Q259 301 252 284 L224 226 L208 202Z" fill="url(#armor)" stroke="#829ab6" strokeWidth="2"/>
        <path d="M60 272 Q48 286 57 303 L69 314 Q80 317 86 305 L87 289Z" fill="url(#darkArmor)" stroke="#7890ad" strokeWidth="2"/>
        <path d="M280 272 Q292 286 283 303 L271 314 Q260 317 254 305 L253 289Z" fill="url(#darkArmor)" stroke="#7890ad" strokeWidth="2"/>
        <path d="M83 220 L105 229 M235 229 L257 220" stroke="#52dfff" strokeWidth="4" strokeLinecap="round"/>
        {/* torso */}
        <path d="M130 157 Q170 143 210 157 L232 190 L219 304 Q170 328 121 304 L108 190Z" fill="url(#armor)" stroke="#91a8c2" strokeWidth="2.5"/>
        <path d="M132 174 Q170 163 208 174 L216 286 Q170 305 124 286Z" fill="url(#darkArmor)" stroke="#617b9a" strokeWidth="2"/>
        <path d="M145 187 L170 178 L195 187 L202 270 L170 286 L138 270Z" fill="#172d49" stroke="#52708f" strokeWidth="2"/>
        <path d="M150 205 Q170 193 190 205 L187 251 Q170 262 153 251Z" fill="#10243d" stroke="#4bcff6" strokeWidth="2"/>
        <path d="M158 225 L170 214 L182 225 L170 242Z" fill="url(#blueLight)" filter="url(#glow)"/>
        <path d="M127 183 L111 196 L119 222 M213 183 L229 196 L221 222" fill="none" stroke="#e9f5ff" strokeWidth="5"/>
        <path d="M140 296 L200 296" stroke="#5ce3ff" strokeWidth="3" opacity=".85"/>
        {/* shoulders */}
        <path d="M111 160 Q94 151 88 171 L94 203 Q109 214 126 197 L130 174Z" fill="url(#armor)" stroke="#91a8c2" strokeWidth="2"/>
        <path d="M229 160 Q246 151 252 171 L246 203 Q231 214 214 197 L210 174Z" fill="url(#armor)" stroke="#91a8c2" strokeWidth="2"/>
        <circle cx="108" cy="181" r="6" fill="#55ddff" filter="url(#glow)"/><circle cx="232" cy="181" r="6" fill="#55ddff" filter="url(#glow)"/>
        {/* neck and head */}
        <path d="M151 137 L151 157 Q170 169 189 157 L189 137Z" fill="url(#darkArmor)" stroke="#8198b4" strokeWidth="2"/>
        <path d="M128 65 Q130 35 170 31 Q210 35 212 65 L207 119 Q199 145 170 148 Q141 145 133 119Z" fill="url(#armor)" stroke="#a9bdd2" strokeWidth="2.5"/>
        <path d="M138 69 Q170 48 202 69 L199 111 Q192 132 170 135 Q148 132 141 111Z" fill="#172c47" stroke="#587493" strokeWidth="2"/>
        <path d="M146 86 Q158 77 166 86 L165 97 Q155 103 146 96Z M174 86 Q182 77 194 86 L194 96 Q184 103 175 97Z" fill="url(#blueLight)" filter="url(#glow)"/>
        <path d="M158 116 Q170 122 182 116" fill="none" stroke="#59dfff" strokeWidth="3" strokeLinecap="round"/>
        <path d="M128 79 L116 91 L126 111 M212 79 L224 91 L214 111" fill="none" stroke="#dce9f7" strokeWidth="5" strokeLinecap="round"/>
        <path d="M170 31 L170 18 M162 20 L178 20" stroke="#62ddff" strokeWidth="3" strokeLinecap="round" filter="url(#glow)"/>
        <path d="M134 55 Q170 18 206 55" fill="none" stroke="#eaf5ff" strokeWidth="5" opacity=".8"/>
        {/* details */}
        <path d="M99 246 L89 267 M241 246 L251 267" stroke="#526e8e" strokeWidth="5" strokeLinecap="round"/>
        <path d="M145 371 L140 406 M195 371 L200 406" stroke="#526e8e" strokeWidth="5" strokeLinecap="round"/>
      </svg>
      <div className="robot-state-label"><span className="state-pulse" />{listening ? 'I AM LISTENING' : thinking ? 'THINKING' : speaking ? 'SPEAKING' : 'READY TO ASSIST'}</div>
      {speaking && <div className="sound-wave" aria-hidden="true">{Array.from({ length: 19 }, (_, i) => <i key={i} style={{ '--bar': `${10 + ((i * 17) % 28)}px`, '--delay': `${i * 45}ms` }} />)}</div>}
    </div>
  )
}

export default function AssistantPanel({ messages, input, setInput, onSend, onListen, listening, speaking, thinking, onSpeak }) {
  const bottomRef = useRef(null)
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth', block: 'end' })
  }, [messages, thinking])

  return (
    <section className="assistant-panel">
      <div className="assistant-panel-top"><div className="online-dot" /><span>DIyorBEK AI · LIVE ASSISTANT</span><span className="secure-label">● Private workspace</span></div>
      <div className="assistant-hero">
        <div className="hero-eyebrow">YOUR PERSONAL AI COMPANION</div>
        <h2>How can I help you <span>today?</span></h2>
        <p>Talk naturally. I'm here to listen, think and help.</p>
        <RobotAvatar listening={listening} thinking={thinking} speaking={speaking} />
        <div className="quick-prompts">
          <button type="button" onClick={() => onSend('Help me plan my day')}>✦ Plan my day</button>
          <button type="button" onClick={() => onSend('Give me a productivity tip')}>⌁ Productivity tip</button>
          <button type="button" onClick={() => onSend('What can you help me with?')}>＋ What can you do?</button>
        </div>
      </div>
      <div className="conversation-drawer">
        <div className="conversation-heading"><span>CONVERSATION</span><span>{messages.length} messages</span></div>
        <div className="conversation">
          {messages.map(message => <article className={`message-row ${message.role}`} key={message.id}>
            {message.role === 'assistant' && <div className="message-avatar">✦</div>}
            <div className="message-content"><div className="message-meta">{message.role === 'assistant' ? 'Diyorbek AI' : 'You'} <span>{message.time}</span></div><div className="message-bubble">{message.text}</div>
              {message.role === 'assistant' && <button className="message-speak" onClick={() => onSpeak(message.text)} title="Read message aloud">▶ Listen</button>}
            </div>
            {message.role === 'user' && <div className="user-message-avatar">D</div>}
          </article>)}
          {thinking && <div className="thinking-line"><span /><span /><span /> Diyorbek AI is thinking...</div>}
          <div ref={bottomRef} />
        </div>
      </div>
      <div className="assistant-bottom">
        <div className={`voice-status ${listening ? 'is-listening' : ''} ${speaking ? 'is-speaking' : ''} ${thinking ? 'is-thinking' : ''}`}>
          <span className="voice-orb">{listening ? '◉' : speaking ? '♫' : thinking ? '⋯' : '✦'}</span>
          <div><strong>{listening ? 'Listening to you...' : thinking ? 'Preparing an answer...' : speaking ? 'Assistant is speaking...' : 'Ready when you are'}</strong><span>{listening ? 'Speak clearly into your microphone' : 'Use your voice or type a message'}</span></div>
          <span className="voice-state">{listening ? 'LISTENING' : thinking ? 'THINKING' : speaking ? 'SPEAKING' : 'READY'}</span>
        </div>
        <form className="composer" onSubmit={e => { e.preventDefault(); onSend(input) }}>
          <input value={input} onChange={e => setInput(e.target.value)} placeholder="Message Diyorbek AI..." aria-label="Message Diyorbek AI" />
          <button type="button" className={`mic-button ${listening ? 'recording' : ''}`} onClick={onListen} title="Speak to assistant" aria-label="Use microphone">🎙</button>
          <button type="submit" className="send-button" disabled={!input.trim()} aria-label="Send message">➤</button>
        </form>
        <div className="composer-hint">Frontend preview · AI backend will be connected in the next stage</div>
      </div>
    </section>
  )
}
