import { useState } from 'react'
import { Mic, Square, Send, Volume2 } from 'lucide-react'
import { useAudioRecorder } from '../hooks/useAudioRecorder'
import { api, audioDataUrl } from '../services/api'

const scenarios = ['Casual conversation', 'Restaurant ordering', 'Airport conversations', 'Job interviews', 'Business meetings', 'Travelling abroad']

export function ConversationPage() {
  const recorder = useAudioRecorder()
  const [scenario, setScenario] = useState(scenarios[0])
  const [messages, setMessages] = useState<{ role: 'user' | 'assistant'; content: string }[]>([
    { role: 'assistant', content: 'Hi! Let’s practise. Start by telling me one interesting thing about your day.' },
  ])
  const [draft, setDraft] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function sendMessage(text: string) {
    if (!text.trim()) return
    setError('')
    setLoading(true)
    setMessages((current) => [...current, { role: 'user', content: text }])
    setDraft('')
    try {
      const reply = await api.chat({ message: `Scenario: ${scenario}. ${text}`, user_id: 1 })
      setMessages((current) => [...current, { role: 'assistant', content: reply.content }])
    } catch (err) {
      setMessages((current) => [...current, { role: 'assistant', content: '[Development fallback] That is a good start. Try adding one detail and one follow-up question.' }])
      setError(err instanceof Error ? err.message : 'AI reply unavailable')
    } finally {
      setLoading(false)
    }
  }

  async function submitRecording() {
    if (!recorder.blob) return
    setLoading(true)
    setError('')
    try {
      const result = await api.transcribe(recorder.blob, 'unknown')
      await sendMessage(result.transcript || 'I would like to practise this conversation.')
      recorder.clear()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Recording transcription unavailable')
    } finally {
      setLoading(false)
    }
  }

  async function playLast() {
    const last = [...messages].reverse().find((message) => message.role === 'assistant')
    if (!last) return
    try {
      const result = await api.synthesize(last.content, 'en-IN')
      await new Audio(audioDataUrl(result.audio_base64, result.mime_type)).play()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Speech playback unavailable')
    }
  }

  return (
    <div className="page-content">
      <div className="page-heading"><div><p className="eyebrow">AI CONVERSATION PARTNER</p><h1>Practise speaking naturally</h1></div><select value={scenario} onChange={(event) => setScenario(event.target.value)}>{scenarios.map((item) => <option key={item}>{item}</option>)}</select></div>
      <div className="conversation-layout">
        <section className="chat-card card">
          <div className="chat-history">{messages.map((message, index) => <div className={`chat-message ${message.role}`} key={`${message.role}-${index}`}><span>{message.role === 'assistant' ? 'A' : 'You'}</span><p>{message.content}</p></div>)}</div>
          {loading && <p className="loading-text">Preparing a response…</p>}
          {error && <p className="error-text">{error}</p>}
          <div className="chat-compose"><input value={draft} onChange={(event) => setDraft(event.target.value)} onKeyDown={(event) => event.key === 'Enter' && sendMessage(draft)} placeholder="Type a response or record below…" /><button className="icon-button" onClick={() => sendMessage(draft)} aria-label="Send"><Send size={17} /></button></div>
        </section>
        <aside className="voice-card card">
          <h3>Voice response</h3><p>Record a short turn, transcribe it, and send it to the conversation partner.</p>
          <button className={`record-button ${recorder.recording ? 'recording' : ''}`} onClick={recorder.recording ? recorder.stop : recorder.start}>{recorder.recording ? <Square /> : <Mic />}<span>{recorder.recording ? 'Stop recording' : 'Start recording'}</span></button>
          {recorder.url && <audio controls src={recorder.url} />}
          <button className="btn btn-secondary" onClick={submitRecording} disabled={!recorder.blob || loading}>Submit recording</button>
          <button className="text-button" onClick={playLast}><Volume2 size={15} /> Listen to AI response</button>
        </aside>
      </div>
    </div>
  )
}
