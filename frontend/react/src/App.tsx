import { useMemo, useState, useEffect, useRef } from 'react'
import type { FormEvent } from 'react'
import './App.css'

type ChatMessage = {
  role: 'user' | 'assistant'
  content: string
}

type ChatResponse = {
  response: string
  history?: ChatMessage[]
}

const API_URL = 'http://localhost:8000/chat'

const starterPrompts = [
  'I want to book an appointment with Dr. Ahuja tomorrow morning.',
  'Check Dr. Ahuja availability for Friday afternoon.',
  'How many appointments do I have today?',
]

function App() {
  const [input, setInput] = useState('')
  const [isFirstChatLoader, setIsFirstChatLoader] = useState(false)
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      role: 'assistant',
      content:
        'Ask about appointments, availability, or doctor summaries. The backend is connected to /chat.',
    },
  ])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const chatRef = useRef<HTMLDivElement | null>(null)

  // Auto-scroll to bottom when messages or loading state change
  useEffect(() => {
    const el = chatRef.current
    if (!el) return
    requestAnimationFrame(() => {
      try {
        el.scrollTo({ top: el.scrollHeight, behavior: 'smooth' })
      } catch {
        el.scrollTop = el.scrollHeight
      }
    })
  }, [messages, loading])

  const canSend = useMemo(() => input.trim().length > 0 && !loading, [input, loading])

  const sendMessage = async (prompt: string) => {
    const trimmed = prompt.trim()
    if (!trimmed || loading) return

    setMessages((currentMessages => [...currentMessages, { role: 'user', content: trimmed }]))
    setInput('')
    setLoading(true)
    setError('')

    try {
      setIsFirstChatLoader(true)

      const response = await fetch(API_URL, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: trimmed,
          history: messages.filter((msg) => msg.role === 'user' || msg.role === 'assistant')
        }),
      })

      if (!response.ok) {
        throw new Error(`Request failed with status ${response.status}`)
      }

      const data = (await response.json()) as ChatResponse
      const assistantReply = data.response?.trim() || 'No response returned by the server.'

      setMessages((prev)=>[...prev, { role: 'assistant', content: assistantReply }])
    } catch (requestError) {
      const message = requestError instanceof Error ? requestError.message : 'Unable to reach the backend chat endpoint.'
      setError(message)
      setMessages((currentMessages) => [
        ...currentMessages,
        {
          role: 'assistant',
          content: 'I could not contact the backend. Check that FastAPI is running on port 8000.',
        },
      ])
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    await sendMessage(input)
  }

  return (
    <main className="app-shell">
      <section className="hero-panel">
        <div>
          <p className="eyebrow">MCP Doctor Assistant</p>
          <h1>Minimal React chat for booking and reporting</h1>
          <p className="lede">
            Type a natural-language request and the frontend will forward it to
            <span> localhost:8000/chat</span>.
          </p>
        </div>

        <div className="status-card">
          <span className={`status-dot ${loading ? 'loading' : 'ready'}`} />
          <div>
            <strong>{loading ? 'Waiting for backend reply' : 'Ready'}</strong>
            <p>{error || 'Conversation state is kept in the browser for multi-turn prompts.'}</p>
          </div>
        </div>
      </section>

      <section className="chat-panel" aria-label="Chat interface">
        <div ref={chatRef} className="chat-messages" role="log" aria-live="polite" aria-relevant="additions text">
          {messages.map((message, index) => (
            <article key={`${message.role}-${index}`} className={`bubble ${message.role}`}>
              <span className="bubble-label">{message.role}</span>
              <p>{message.content}</p>
            </article>
          ))}

          {/* Typing indicator bubble shown while waiting for backend */}
          {loading && (
            <article className={`bubble assistant typing`} role="status" aria-live="polite">
              <span className="bubble-label">assistant</span>
              <div className="typing-dots" aria-hidden>
                <span />
                <span />
                <span />
              </div>
            </article>
          )}
        </div>

        {!isFirstChatLoader && <div className="prompt-chips" aria-label="Quick prompts">
          {starterPrompts.map((prompt) => (
            <button key={prompt} type="button" onClick={() => setInput(prompt)}>
              {prompt}
            </button>
          ))}
        </div>}

        <form className="composer" onSubmit={handleSubmit}>
          <label htmlFor="chat-input">Your prompt</label>
          <div className="composer-row">
            <input
              id="chat-input"
              value={input}
              onChange={(event) => setInput(event.target.value)}
              placeholder="Ask about availability, book a slot, or request a summary..."
              autoComplete="off"
            />
            <button type="submit" disabled={!canSend}>
              {loading ? (
                <>
                  <span className="spinner" aria-hidden></span>
                  Sending...
                </>
              ) : (
                'Send'
              )}
            </button>
          </div>
        </form>
      </section>
    </main>
  )
}

export default App
