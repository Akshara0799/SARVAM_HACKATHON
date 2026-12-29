import { useState } from 'react'
import { AudioLines, Check, Globe2, Play } from 'lucide-react'
import { api, audioDataUrl } from '../services/api'

const accents = [
  { name: 'British English', region: 'United Kingdom', summary: 'Regional varieties include London, Yorkshire, Scottish and Northern Irish speech.', features: ['Non-rhotic in many southern varieties', 'Clear vowel distinctions', 'Vocabulary such as “lift” and “flat”'], phrase: 'Could you please help me find the nearest station?' },
  { name: 'American English', region: 'United States', summary: 'Regional varieties include Southern, Midwestern, New York and Western speech.', features: ['Rhotic /r/ in many varieties', 'Flapping in words like “water”', 'Vocabulary such as “elevator” and “apartment”'], phrase: 'Can you tell me where the elevator is?' },
  { name: 'Australian English', region: 'Australia', summary: 'Australian accents vary by region and social context.', features: ['Distinctive vowel patterns', 'Broad, general and cultivated styles', 'Vocabulary such as “biscuit” and “thong”'], phrase: 'Would you like a biscuit with your tea?' },
  { name: 'Canadian English', region: 'Canada', summary: 'Canadian speech varies across provinces and communities.', features: ['Rhotic /r/ in many varieties', 'Canadian raising in diphthongs', 'Vocabulary such as “loonie” and “washroom”'], phrase: 'Could you direct me to the washroom?' },
  { name: 'Indian English', region: 'India', summary: 'Many regional and multilingual varieties exist across India.', features: ['Varied rhoticity and vowel length', 'Influence from regional languages', 'Vocabulary varies by community and region'], phrase: 'I would like to place an order, please.' },
]

export function AccentExplorerPage() {
  const [selected, setSelected] = useState(accents[0])
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  async function listen(text: string) {
    setError('')
    setLoading(true)
    try {
      const result = await api.synthesize(text, 'en-IN')
      const audio = new Audio(audioDataUrl(result.audio_base64, result.mime_type))
      await audio.play()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Generated audio is unavailable')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="page-content">
      <div className="page-heading"><div><p className="eyebrow">ACCENT EXPLORER</p><h1>Hear the differences</h1></div><span className="status-pill"><Globe2 size={14} /> 5 accent families</span></div>
      <div className="accent-layout">
        <aside className="accent-list">{accents.map((accent) => (
          <button key={accent.name} className={`accent-option ${selected.name === accent.name ? 'active' : ''}`} onClick={() => setSelected(accent)}>
            <span className="accent-orb"><Globe2 size={18} /></span><span><strong>{accent.name}</strong><small>{accent.region}</small></span>{selected.name === accent.name && <Check size={16} />}
          </button>
        ))}</aside>
        <section className="accent-detail card">
          <div className="accent-detail-head"><div><p className="eyebrow">{selected.region}</p><h2>{selected.name}</h2></div><button className="icon-button" disabled={loading} onClick={() => listen(selected.phrase)} aria-label="Play example"><Play size={18} /></button></div>
          <p>{selected.summary}</p>
          <div className="grid-2">
            <article><h3>Pronunciation characteristics</h3><ul>{selected.features.map((feature) => <li key={feature}>{feature}</li>)}</ul></article>
            <article><h3>Example phrase</h3><div className="phrase-box"><AudioLines size={18} /><span>{selected.phrase}</span></div><button className="btn btn-small" onClick={() => listen(selected.phrase)} disabled={loading}>{loading ? 'Generating…' : 'Listen & repeat'} <Play size={14} /></button></article>
          </div>
          {error && <p className="error-text">{error}</p>}
          <p className="sample-note">Speech is generated and clearly labelled; it is not an authentic recording or evidence of native-accent cloning.</p>
        </section>
      </div>
    </div>
  )
}
