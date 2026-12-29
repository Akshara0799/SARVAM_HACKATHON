import { Mic, RotateCcw, Send, Square, Volume2 } from 'lucide-react'
import { useCallback, useEffect, useRef, useState, type FormEvent } from 'react'
import { useStudent, useStudentContext } from '../hooks/studentContext'
import { useAccentVoice } from '../hooks/useAccentVoice'
import { useAudioRecorder } from '../hooks/useAudioRecorder'
import { useLoad } from '../hooks/useLoad'
import { api, errorText } from '../services/api'
import type { PartnerReply } from '../types'

type Turn = { role: 'user'; text: string } | { role: 'assistant'; reply: PartnerReply }

export function ConversationPage() {
  const student = useStudent()
  const { live } = useStudentContext()
  const voice = useAccentVoice()
  const { speak, stop: stopSpeaking } = voice
  const scenarios = useLoad('scenarios', api.scenarios)
  const [scenario, setScenario] = useState('casual')
  const [round, setRound] = useState(0)
  const opening = useLoad(`${student.id}:${scenario}:${round}`, () => api.startConversation(student.id, scenario))
  const [turns, setTurns] = useState<Turn[]>([])
  const [draft, setDraft] = useState('')
  const [busy, setBusy] = useState('')
  const [error, setError] = useState('')
  const [readAloud, setReadAloud] = useState(true)
  const history = useRef<HTMLDivElement>(null)
  // Goes up on every restart, so a reply to an abandoned conversation is dropped.
  const session = useRef(0)

  const conversationId = opening.data?.conversation_id
  const shown: Turn[] = opening.data ? [{ role: 'assistant', reply: opening.data.reply }, ...turns] : []
  const lastTurn = shown[shown.length - 1]
  const suggestions = lastTurn?.role === 'assistant' ? lastTurn.reply.suggestions : []

  useEffect(() => { history.current?.scrollTo({ top: history.current.scrollHeight }) }, [shown.length, busy])

  function restart(next = scenario) {
    session.current += 1
    stopSpeaking()
    setTurns([])
    setError('')
    setBusy('')
    setScenario(next)
    setRound((value) => value + 1)
  }

  const send = useCallback(async (text: string, seconds = 0) => {
    const message = text.trim()
    if (!message || !conversationId) return
    const current = session.current
    setError('')
    setDraft('')
    setBusy('Thinking of a reply…')
    setTurns((list) => [...list, { role: 'user', text: message }])
    try {
      const { reply, demo } = await api.sendMessage(conversationId, message, seconds)
      if (current !== session.current) return
      setTurns((list) => [...list, { role: 'assistant', reply }])
      if (readAloud && !demo) void speak(reply.text)
    } catch (cause) {
      if (current !== session.current) return
      // Nothing was saved, so put the message back to send again.
      setTurns((list) => list.slice(0, -1))
      setDraft(message)
      setError(errorText(cause))
    } finally {
      if (current === session.current) setBusy('')
    }
  }, [conversationId, readAloud, speak])

  const recorder = useAudioRecorder(useCallback(async (clip: Blob, seconds: number) => {
    const current = session.current
    setError('')
    setBusy('Listening to your recording…')
    try {
      const { transcript } = await api.transcribe(clip)
      if (current !== session.current) return
      if (transcript.trim()) {
        await send(transcript, seconds)
        return
      }
      setError('No speech was heard. Move closer to the microphone and try again.')
    } catch (cause) {
      if (current === session.current) setError(errorText(cause))
    }
    if (current === session.current) setBusy('')
  }, [send]))

  function submit(event: FormEvent) {
    event.preventDefault()
    if (!busy) void send(draft)
  }

  function toggleRecording() {
    if (recorder.recording) recorder.stop()
    else {
      stopSpeaking()
      void recorder.start()
    }
  }

  const problem = error || recorder.error || voice.error || opening.error || scenarios.error
  return (
    <div className="page-content">
      <div className="page-heading">
        <div><h1>Practise speaking naturally</h1><p>Speak or type. Your partner remembers the conversation and points out mistakes.</p></div>
        <div className="heading-tools">
          <select className="select-small" aria-label="Situation" value={scenario} disabled={recorder.recording} onChange={(event) => restart(event.target.value)}>
            {(scenarios.data ?? [{ id: 'casual', title: 'Casual conversation' }]).map((item) => <option key={item.id} value={item.id}>{item.title}</option>)}
          </select>
          <button type="button" className="btn btn-secondary btn-small" disabled={recorder.recording} onClick={() => restart()}><RotateCcw size={14} /> Start over</button>
        </div>
      </div>
      {opening.data?.demo && <p className="status-message">Demo mode: without a Sarvam key, replies are fixed lines and do not respond to what you say.</p>}
      <div className="conversation-layout">
        <section className="chat-card card">
          <div className="chat-history" ref={history} aria-live="polite">
            {shown.map((turn, index) => (
              <div className={`chat-message ${turn.role}`} key={index}>
                <span>{turn.role === 'assistant' ? 'AI' : 'You'}</span>
                {turn.role === 'user' ? <p>{turn.text}</p> : (
                  <div className="partner-turn">
                    {turn.reply.correction && (
                      <div className="correction"><strong>Better: {turn.reply.correction.corrected}</strong>{turn.reply.correction.explanation && <small>{turn.reply.correction.explanation}</small>}</div>
                    )}
                    <p>{turn.reply.text}</p>
                    {voice.canSpeak('en-IN') && <button type="button" className="text-button" onClick={() => void speak(turn.reply.text)}><Volume2 size={14} /> Listen</button>}
                  </div>
                )}
              </div>
            ))}
            {busy && <p className="muted" role="status">{busy}</p>}
          </div>
          {suggestions.length > 0 && !busy && (
            <div className="suggestions"><small>You could say</small>{suggestions.map((text) => <button type="button" key={text} className="weak-chip" onClick={() => setDraft(text)}>{text}</button>)}</div>
          )}
          {problem && <p className="error-text" role="alert">{problem}</p>}
          <form className="chat-compose" onSubmit={submit}>
            <input value={draft} maxLength={1000} onChange={(event) => setDraft(event.target.value)} aria-label="Your reply" placeholder="Type your reply" />
            <button className="icon-button" aria-label="Send" disabled={Boolean(busy) || !draft.trim() || !conversationId}><Send size={17} /></button>
          </form>
        </section>
        <aside className="voice-card card">
          <h3>Say it aloud</h3>
          <p>{live === false ? 'Recording needs a Sarvam key on the server.' : 'Record a short reply. It is sent when you stop.'}</p>
          <button type="button" className={`record-button ${recorder.recording ? 'recording' : ''}`} disabled={live === false || !conversationId || (Boolean(busy) && !recorder.recording)} onClick={toggleRecording}>{recorder.recording ? <Square /> : <Mic />}<span>{recorder.recording ? 'Stop and send' : 'Record'}</span></button>
          <label className="check-label"><input type="checkbox" checked={readAloud} onChange={(event) => setReadAloud(event.target.checked)} /> Read replies aloud</label>
        </aside>
      </div>
    </div>
  )
}
