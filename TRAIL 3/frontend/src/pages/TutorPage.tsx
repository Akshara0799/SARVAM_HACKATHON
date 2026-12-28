import { AudioLines, Bot, History, LoaderCircle, Mic, MicOff, Plus, Send, Square, Volume2 } from 'lucide-react'
import { useEffect, useRef, useState, type FormEvent } from 'react'
import { useLocation } from 'react-router-dom'
import { useAudioRecorder } from '../hooks/useAudioRecorder'
import { useStudent } from '../hooks/useStudent'
import { api, audioDataUrl } from '../services/api'

type ChatMessage = { role: 'user' | 'assistant'; content: string }
type SavedConversation = { id: number; title: string }
const conversationKey = 'skillsprint.conversation'
const conversationHistoryKey = 'skillsprint.conversations'
const languageNames: Record<string, string> = {
  'en-IN': 'English', 'hi-IN': 'हिंदी', 'ta-IN': 'தமிழ்', 'te-IN': 'తెలుగు', 'kn-IN': 'ಕನ್ನಡ',
  'ml-IN': 'മലയാളം', 'bn-IN': 'বাংলা', 'mr-IN': 'मराठी', 'gu-IN': 'ગુજરાતી', 'pa-IN': 'ਪੰਜਾਬੀ', 'od-IN': 'ଓଡ଼ିଆ',
}

function readConversationHistory(): SavedConversation[] {
  const value = localStorage.getItem(conversationHistoryKey)
  if (!value) return []
  try {
    const parsed = JSON.parse(value) as SavedConversation[]
    return Array.isArray(parsed)
      ? parsed.filter((item) => Number.isInteger(item.id) && typeof item.title === 'string').slice(0, 8)
      : []
  } catch (cause) {
    if (!(cause instanceof SyntaxError)) throw cause
    console.warn('Ignoring invalid saved conversation history.', cause)
    localStorage.removeItem(conversationHistoryKey)
    return []
  }
}

export function TutorPage() {
  const { student } = useStudent()
  const location = useLocation()
  const routeState = location.state as { lessonId?: number; lessonTitle?: string } | null
  const recorder = useAudioRecorder()
  const [conversationId, setConversationId] = useState<number | null>(() => {
    const value = localStorage.getItem(conversationKey)
    return value ? Number(value) : null
  })
  const [conversationHistory, setConversationHistory] = useState<SavedConversation[]>(readConversationHistory)
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [input, setInput] = useState('')
  const [language, setLanguage] = useState(student?.language || 'en-IN')
  const [level, setLevel] = useState(student?.experience_level || 'beginner')
  const [sending, setSending] = useState(false)
  const [transcribing, setTranscribing] = useState(false)
  const [error, setError] = useState('')
  const [audioBusy, setAudioBusy] = useState(false)
  const [playingIndex, setPlayingIndex] = useState<number | null>(null)
  const [speechNotice, setSpeechNotice] = useState('')
  const messagesEnd = useRef<HTMLDivElement>(null)
  const audioRef = useRef<HTMLAudioElement | null>(null)

  useEffect(() => {
    let active = true
    async function loadHistory() {
      if (!conversationId) {
        setMessages([])
        return
      }
      try {
        const conversation = await api.conversation(conversationId)
        if (active) {
          const savedMessages = conversation.messages.filter((item) => item.role === 'user' || item.role === 'assistant').map(({ role, content }) => ({ role: role as 'user' | 'assistant', content }))
          setMessages(savedMessages)
          if (!conversationHistory.some((item) => item.id === conversation.id)) {
            const firstQuestion = savedMessages.find((item) => item.role === 'user')?.content || conversation.title
            const history = [{ id: conversation.id, title: firstQuestion.slice(0, 42) }, ...conversationHistory].slice(0, 8)
            setConversationHistory(history)
            localStorage.setItem(conversationHistoryKey, JSON.stringify(history))
          }
        }
      } catch (cause) {
        if (active) {
          setMessages([])
          setError(cause instanceof Error ? cause.message : 'Could not load the saved conversation.')
        }
      }
    }
    void loadHistory()
    return () => { active = false }
  }, [conversationId, conversationHistory])

  useEffect(() => { messagesEnd.current?.scrollIntoView({ behavior: 'smooth' }) }, [messages, sending])
  useEffect(() => () => { audioRef.current?.pause() }, [])

  async function sendMessage(event?: FormEvent<HTMLFormElement>, text = input) {
    event?.preventDefault()
    const message = text.trim()
    if (!message || !student || sending) return
    setError('')
    setInput('')
    setMessages((current) => [...current, { role: 'user', content: message }])
    setSending(true)
    try {
      const response = await api.chat({
        message: `Respond in ${languageNames[language] || language}. Adapt the explanation for a ${level} learner. ${routeState?.lessonTitle ? `Current lesson: ${routeState.lessonTitle}. ` : ''}${message}`,
        user_id: student.id,
        conversation_id: conversationId,
        lesson_id: routeState?.lessonId ?? null,
      })
      setConversationId(response.conversation_id)
      localStorage.setItem(conversationKey, String(response.conversation_id))
      const savedConversation = conversationHistory.find((item) => item.id === response.conversation_id)
      const history = [
        { id: response.conversation_id, title: savedConversation?.title || message.slice(0, 42) },
        ...conversationHistory.filter((item) => item.id !== response.conversation_id),
      ].slice(0, 8)
      setConversationHistory(history)
      localStorage.setItem(conversationHistoryKey, JSON.stringify(history))
      setMessages((current) => [...current, { role: 'assistant', content: response.content }])
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'The tutor could not respond. Please try again.')
      setMessages((current) => current.slice(0, -1))
      setInput(message)
    } finally {
      setSending(false)
    }
  }

  async function toggleMicrophone() {
    setError('')
    if (!recorder.recording) {
      try {
        await recorder.start()
      } catch (cause) {
        setError(cause instanceof Error ? cause.message : 'Could not start microphone recording.')
      }
      return
    }
    try {
      setTranscribing(true)
      const blob = await recorder.stop()
      const result = await api.transcribe(blob, language)
      if (!result.transcript?.trim()) throw new Error('No speech was detected. Please try again or type your question.')
      setInput(result.transcript)
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Could not transcribe your recording.')
    } finally {
      setTranscribing(false)
    }
  }

  async function playSpeech(text: string, index: number) {
    if (playingIndex === index && audioRef.current) {
      audioRef.current.pause()
      audioRef.current.currentTime = 0
      audioRef.current = null
      setPlayingIndex(null)
      return
    }
    audioRef.current?.pause()
    audioRef.current = null
    setPlayingIndex(null)
    setAudioBusy(true)
    setError('')
    try {
      const result = await api.synthesize(text.slice(0, 2500), language)
      const audio = new Audio(audioDataUrl(result.audio_base64, result.mime_type))
      audioRef.current = audio
      audio.onended = () => {
        audioRef.current = null
        setPlayingIndex(null)
      }
      audio.onerror = () => {
        audioRef.current = null
        setPlayingIndex(null)
        setError('The generated audio could not be played.')
      }
      await audio.play()
      setPlayingIndex(index)
      setSpeechNotice(result.model === 'bulbul:v3'
        ? 'This language currently uses Bulbul v3 because a v4 persona is not available in the published SDK.'
        : '')
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Could not generate speech audio.')
      audioRef.current = null
      setPlayingIndex(null)
    } finally {
      setAudioBusy(false)
    }
  }

  function newConversation() {
    setConversationId(null)
    setMessages([])
    localStorage.removeItem(conversationKey)
    setError('')
  }

  function openConversation(id: number) {
    setConversationId(id)
    localStorage.setItem(conversationKey, String(id))
    setError('')
  }

  return (
    <div className="page-content">
      <div className="page-heading"><div><p className="eyebrow">ASK, EXPLORE, UNDERSTAND</p><h1>Meet your AI tutor</h1><p>{routeState?.lessonTitle ? `Learning about ${routeState.lessonTitle}? Ask anything.` : 'A patient learning partner, ready for your next question.'}</p></div><span className="hero-note"><span className="step-dot done"><AudioLines size={14} /></span> Text + voice learning</span></div>
      {!student && <div className="status-message" role="alert">Create your learner profile before starting a conversation.</div>}
      {error && <div className="status-message" role="alert">{error}</div>}
      <div className="tutor-layout card">
        <aside className="tutor-history">
          <div className="tutor-history-head"><strong><History size={14} style={{ verticalAlign: 'middle', marginRight: 5 }} />Conversations</strong><button className="icon-button" type="button" aria-label="Start new conversation" onClick={newConversation}><Plus size={15} /></button></div>
          {conversationHistory.length ? conversationHistory.map((item) => <button type="button" key={item.id} className={`history-item${conversationId === item.id ? ' selected' : ''}`} onClick={() => openConversation(item.id)}>{item.title}</button>) : <p className="muted" style={{ fontSize: 10, lineHeight: 1.7 }}>Your conversations will appear here.</p>}
          <div style={{ padding: '12px 10px', marginTop: 14, borderRadius: 10, background: '#f6f6fc', color: '#858ca3', fontSize: 9, lineHeight: 1.7 }}>Your chat history is saved with your learner profile on this device.</div>
        </aside>
        <section className="tutor-main">
          <div className="tutor-controls">
            <div><select className="select-small" aria-label="Tutor language" value={language} onChange={(event) => setLanguage(event.target.value)}>{Object.entries(languageNames).map(([code, label]) => <option key={code} value={code}>{label}</option>)}</select><select className="select-small" aria-label="Learning level" value={level} onChange={(event) => setLevel(event.target.value)}><option value="beginner">Beginner</option><option value="intermediate">Intermediate</option><option value="advanced">Advanced</option></select></div>
            <span className="hero-note"><span className="step-dot done"><Bot size={13} /></span> SkillSprint tutor</span>
          </div>
          <div className="tutor-messages">
            {!messages.length && <div className="empty-state" style={{ margin: 'auto' }}><span className="feature-icon" style={{ margin: '0 auto' }}><Bot size={20} /></span><strong>What would you like to understand?</strong><p>Ask for an explanation, an example, or a quick way to practice.</p><div style={{ display: 'flex', justifyContent: 'center', flexWrap: 'wrap', gap: 7, marginTop: 14 }}><button className="weak-chip" onClick={() => void sendMessage(undefined, 'Explain the basics with a simple example.')}>Explain the basics</button><button className="weak-chip" onClick={() => void sendMessage(undefined, 'Give me a small practice exercise.')}>Give me a practice exercise</button></div></div>}
            {messages.map((message, index) => <div className={`chat-msg ${message.role}`} key={`${index}-${message.role}`}><span className="chat-avatar">{message.role === 'assistant' ? <Bot size={14} /> : student?.name.charAt(0).toUpperCase()}</span><div><div className="chat-bubble">{message.content}</div>{message.role === 'assistant' && <button className="audio-action" type="button" disabled={audioBusy && playingIndex !== index} onClick={() => void playSpeech(message.content, index)}>{playingIndex === index ? <Square size={11} /> : <Volume2 size={12} />} {audioBusy ? 'Preparing audio…' : playingIndex === index ? 'Stop' : 'Listen'}</button>}</div></div>)}
            {sending && <div className="chat-msg"><span className="chat-avatar"><Bot size={14} /></span><div className="chat-bubble"><LoaderCircle size={15} className="spin" /> Thinking through that…</div></div>}
            <div ref={messagesEnd} />
          </div>
          <form className="tutor-composer" onSubmit={(event) => void sendMessage(event)}>
            <div className="composer-box"><button className={`icon-button${recorder.recording ? ' recording' : ''}`} type="button" aria-label={recorder.recording ? 'Stop and transcribe recording' : 'Record a question'} onClick={() => void toggleMicrophone()} disabled={transcribing}>{transcribing ? <LoaderCircle size={16} className="spin" /> : recorder.recording ? <MicOff size={16} /> : <Mic size={16} />}</button><textarea value={input} onChange={(event) => setInput(event.target.value)} placeholder={recorder.recording ? 'Listening… tap the mic to finish' : 'Ask a question or share what you’re working on…'} aria-label="Message your tutor" onKeyDown={(event) => { if (event.key === 'Enter' && !event.shiftKey) { event.preventDefault(); void sendMessage() } }} /><button className="btn" type="submit" aria-label="Send message" disabled={!input.trim() || sending}><Send size={15} /></button></div>
            <p className="composer-note">{speechNotice || (recorder.recording ? 'Tap the microphone again when you’re done speaking.' : 'Press Enter to send · Shift + Enter for a new line')}</p>
          </form>
        </section>
      </div>
    </div>
  )
}
