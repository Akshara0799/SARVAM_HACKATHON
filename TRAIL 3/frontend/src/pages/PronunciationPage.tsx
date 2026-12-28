import { useState } from 'react'
import { Mic, Square, RotateCcw, Volume2 } from 'lucide-react'
import { useAudioRecorder } from '../hooks/useAudioRecorder'
import { api, audioDataUrl } from '../services/api'

const sentences = [
  'Could you please help me find the nearest station?',
  'I would like to order a coffee and a sandwich.',
  'Let me explain the idea clearly and briefly.',
]

export function PronunciationPage() {
  const recorder = useAudioRecorder()
  const [index, setIndex] = useState(0)
  const [transcript, setTranscript] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const target = sentences[index]

  function compare(text: string) {
    const normalize = (value: string) => value.toLowerCase().replace(/[^\w\s]/g, '').split(/\s+/).filter(Boolean)
    const targetWords = normalize(target)
    const speechWords = normalize(text)
    const targetSet = new Set(targetWords)
    const speechSet = new Set(speechWords)
    return {
      missing: targetWords.filter((word, i) => !speechSet.has(word) && targetWords.indexOf(word) === i),
      extra: speechWords.filter((word, i) => !targetSet.has(word) && speechWords.indexOf(word) === i),
    }
  }

  async function analyze() {
    if (!recorder.blob) return
    setLoading(true)
    setError('')
    try {
      const result = await api.transcribe(recorder.blob, 'unknown')
      setTranscript(result.transcript || '(No speech detected)')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Analysis unavailable')
    } finally {
      setLoading(false)
    }
  }

  async function listen() {
    try {
      const result = await api.synthesize(target, 'en-IN')
      await new Audio(audioDataUrl(result.audio_base64, result.mime_type)).play()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Reference audio unavailable')
    }
  }

  const result = transcript ? compare(transcript) : null
  return (
    <div className="page-content">
      <div className="page-heading"><div><p className="eyebrow">IMitation STUDIO</p><h1>Repeat and review</h1></div><span className="status-pill">Sentence {index + 1} of {sentences.length}</span></div>
      <div className="practice-layout">
        <section className="card practice-target"><p className="eyebrow">TARGET SENTENCE</p><h2>{target}</h2><button className="btn btn-secondary" onClick={listen}><Volume2 size={16} /> Listen to reference</button></section>
        <section className="card practice-record"><h3>Record your response</h3><button className={`record-button ${recorder.recording ? 'recording' : ''}`} onClick={recorder.recording ? recorder.stop : recorder.start}>{recorder.recording ? <Square /> : <Mic />}<span>{recorder.recording ? 'Stop' : 'Record'}</span></button>{recorder.url && <audio controls src={recorder.url} />}<button className="btn" onClick={analyze} disabled={!recorder.blob || loading}>{loading ? 'Analyzing…' : 'Compare transcript'}</button></section>
      </div>
      {error && <p className="error-text">{error}</p>}
      {result && <section className="card analysis-card"><h3>Transcript comparison</h3><p><strong>Recognised:</strong> {transcript}</p>{result.missing.length > 0 && <p className="feedback-bad">Missing words: {result.missing.join(', ')}</p>}{result.extra.length > 0 && <p className="feedback-warn">Additional words: {result.extra.join(', ')}</p>}<p className="sample-note">This is transcription similarity, not a phoneme-level accent or pronunciation score.</p></section>}
      <button className="text-button" onClick={() => { setIndex((index + 1) % sentences.length); setTranscript(''); recorder.clear() }}><RotateCcw size={15} /> Try another sentence</button>
    </div>
  )
}
