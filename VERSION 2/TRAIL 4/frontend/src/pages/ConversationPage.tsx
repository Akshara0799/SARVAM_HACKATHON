import { Loader2, Mic, RotateCcw, Send, Square } from 'lucide-react'
import { useCallback, useEffect, useRef, useState, type FormEvent } from 'react'
import { useSearchParams } from 'react-router-dom'
import { ListenButtons, PhraseLines } from '../components/PhraseLines'
import { useLearner } from '../hooks/learnerContext'
import { useAudioRecorder } from '../hooks/useAudioRecorder'
import { useLoad } from '../hooks/useLoad'
import { useSpeaker } from '../hooks/useSpeaker'
import { api, errorText } from '../services/api'
import type { PartnerReply } from '../types'

type Turn = { role: 'user'; text: string } | { role: 'assistant'; reply: PartnerReply }

export function ConversationPage() {
  const { learner, target } = useLearner()
  const { speak, stop: stopSpeaking, loadingText, error: speechError } = useSpeaker(target.code)
  const [params] = useSearchParams()
  const scenarios = useLoad('scenarios', api.scenarios)
  const [scenario, setScenario] = useState(params.get('scenario') ?? 'everyday')
  const [round, setRound] = useState(0)
  const opening = useLoad(`${learner.id}:${scenario}:${round}`, () => api.startConversation(learner.id, scenario))
  const [turns, setTurns] = useState<Turn[]>([])
  const [draft, setDraft] = useState('')
  const [busy, setBusy] = useState('')
  const [error, setError] = useState('')
  const [readAloud, setReadAloud] = useState(true)
  const history = useRef<HTMLDivElement>(null)
  // Goes up on every restart, so a reply to an abandoned conversation is dropped.
  const session = useRef(0)

  const chatId = opening.data?.chat_id
  const demo = opening.data?.demo
  const shown: Turn[] = opening.data ? [{ role: 'assistant', reply: opening.data.reply }, ...turns] : []
  const lastTurn = shown[shown.length - 1]
  const suggestions = lastTurn?.role === 'assistant' ? lastTurn.reply.suggestions : []

  useEffect(() => {
    history.current?.scrollTo({ top: history.current.scrollHeight })
  }, [shown.length, busy])

  function restart(next = scenario) {
    session.current += 1
    stopSpeaking()
    setTurns([])
    setError('')
    setBusy('')
    setScenario(next)
    setRound((value) => value + 1)
  }

  const send = useCallback(async (text: string) => {
    const message = text.trim()
    if (!message || !chatId) return
    const current = session.current
    setError('')
    setDraft('')
    setBusy('Thinking of a reply…')
    setTurns((list) => [...list, { role: 'user', text: message }])
    try {
      const { reply, demo: isDemo } = await api.sendMessage(chatId, message)
      if (current !== session.current) return
      setTurns((list) => [...list, { role: 'assistant', reply }])
      if (readAloud && !isDemo) void speak(reply.text)
    } catch (cause) {
      if (current !== session.current) return
      // Nothing was saved, so put the message back to send again.
      setTurns((list) => list.slice(0, -1))
      setDraft(message)
      setError(errorText(cause))
    } finally {
      if (current === session.current) setBusy('')
    }
  }, [chatId, readAloud, speak])

  const recorder = useAudioRecorder(useCallback(async (clip: Blob) => {
    const current = session.current
    setError('')
    setBusy('Listening to your recording…')
    try {
      const { transcript } = await api.transcribe(clip, target.code)
      if (current !== session.current) return
      if (transcript.trim()) {
        await send(transcript)
        return
      }
      setError('No speech was heard. Move closer to the microphone and try again.')
    } catch (cause) {
      if (current === session.current) setError(errorText(cause))
    }
    if (current === session.current) setBusy('')
  }, [send, target.code]))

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

  const problem = error || recorder.error || speechError || opening.error || scenarios.error
  return (
    <div className="page-content">
      <div className="page-heading">
        <div><h1>Talk in {target.name}</h1><p>Speak or type. If you get stuck, use your own language and your partner will show you how to say it.</p></div>
        <div className="heading-tools">
          <select className="select" aria-label="Situation" value={scenario} disabled={recorder.recording} onChange={(event) => restart(event.target.value)}>
            {(scenarios.data ?? [{ id: 'everyday', title: 'Everyday chat' }]).map((item) => <option key={item.id} value={item.id}>{item.title}</option>)}
          </select>
          <button type="button" className="btn btn-secondary" disabled={recorder.recording} onClick={() => restart()}><RotateCcw size={15} /> Start over</button>
        </div>
      </div>
      {demo && <p className="status-message notice">Demo mode: without a Sarvam key, replies are fixed course phrases and do not respond to what you say.</p>}
      <div className="conversation-layout">
        <section className="chat-card card">
          <div className="chat-history" ref={history} aria-live="polite">
            {shown.map((turn, index) => turn.role === 'user' ? (
              <div className="chat-message user" key={index}><p>{turn.text}</p></div>
            ) : (
              <div className="chat-message assistant" key={index}>
                {turn.reply.correction && (
                  <div className="correction"><small>A better way to say it</small><strong lang={target.code}>{turn.reply.correction.corrected}</strong><span>{turn.reply.correction.explanation}</span></div>
                )}
                <div className="chat-bubble"><PhraseLines phrase={turn.reply} lang={target.code} /><ListenButtons text={turn.reply.text} loadingText={loadingText} speak={speak} /></div>
              </div>
            ))}
            {busy && <p className="loading-text"><Loader2 size={14} className="spin" /> {busy}</p>}
          </div>
          {problem && <p className="error-text" role="alert">{problem}</p>}
          <form className="chat-compose" onSubmit={submit}>
            <input aria-label="Your message" value={draft} onChange={(event) => setDraft(event.target.value)} maxLength={1000} placeholder={`Type in ${target.name}`} />
            <button className="icon-button" disabled={Boolean(busy) || !draft.trim() || !chatId} aria-label="Send"><Send size={17} /></button>
          </form>
        </section>
        <aside className="voice-card card">
          <button type="button" className={`record-button${recorder.recording ? ' recording' : ''}`} onClick={toggleRecording} disabled={!recorder.recording && (Boolean(busy) || !chatId)}>
            {recorder.recording ? <Square /> : <Mic />}<span>{recorder.recording ? 'Stop and send' : 'Speak'}</span>
          </button>
          <label className="check-row"><input type="checkbox" checked={readAloud} onChange={(event) => setReadAloud(event.target.checked)} /> Read replies aloud</label>
          {suggestions.length > 0 && <h2>You could say</h2>}
          {suggestions.map((item, index) => (
            <button type="button" className="suggestion" key={index} disabled={Boolean(busy)} onClick={() => setDraft(item.text)}><PhraseLines phrase={item} lang={target.code} /></button>
          ))}
        </aside>
      </div>
    </div>
  )
}
