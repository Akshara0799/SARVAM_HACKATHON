import { useState } from 'react'
import { AudioLines, Check, Eye, Volume2 } from 'lucide-react'
import { api, audioDataUrl } from '../services/api'

const exercise = {
  title: 'A journey through the airport',
  passage: 'The passenger asked at the information desk whether there was a direct train to the city centre. The attendant explained that a train left every fifteen minutes and that the ticket machine accepted cards.',
  question: 'How often does the train leave?',
  options: ['Every five minutes', 'Every fifteen minutes', 'Every thirty minutes', 'Every hour'],
  answer: 1,
}

export function ListeningLabPage() {
  const [answer, setAnswer] = useState<number | null>(null)
  const [revealed, setRevealed] = useState(false)
  const [error, setError] = useState('')

  async function listen() {
    setError('')
    try {
      const result = await api.synthesize(exercise.passage, 'en-IN')
      await new Audio(audioDataUrl(result.audio_base64, result.mime_type)).play()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Generated audio unavailable')
    }
  }

  return (
    <div className="page-content">
      <div className="page-heading"><div><p className="eyebrow">LISTENING LAB</p><h1>Understand in context</h1></div><span className="status-pill">Intermediate · Airport</span></div>
      <section className="card listening-card">
        <div className="listening-head"><span className="feature-icon"><AudioLines /></span><div><h2>{exercise.title}</h2><p>Listen once, then choose the best answer.</p></div><button className="icon-button" onClick={listen} aria-label="Play passage"><Volume2 size={18} /></button></div>
        <div className="waveform" aria-hidden="true">{Array.from({ length: 36 }).map((_, index) => <span key={index} style={{ height: `${18 + (index * 17 % 42)}px` }} />)}</div>
        <h3>{exercise.question}</h3>
        <div className="answer-grid">{exercise.options.map((option, index) => <button key={option} className={`answer-option ${answer === index ? 'selected' : ''}`} onClick={() => setAnswer(index)}>{answer === index && <Check size={15} />}<span>{option}</span></button>)}</div>
        {answer !== null && <p className={answer === exercise.answer ? 'feedback-good' : 'feedback-bad'}>{answer === exercise.answer ? 'Correct — the train leaves every fifteen minutes.' : 'Not quite. Listen again and look for the frequency.'}</p>}
        <button className="text-button" onClick={() => setRevealed(!revealed)}><Eye size={15} /> {revealed ? 'Hide transcript' : 'Reveal transcript'}</button>
        {revealed && <div className="transcript-box"><strong>Transcript</strong><p>{exercise.passage}</p></div>}
        {error && <p className="error-text">{error}</p>}
        <p className="sample-note">This exercise uses generated or sample audio. It does not represent an authentic native-speaker recording.</p>
      </section>
    </div>
  )
}
