import { Check, Globe2, Play, Square } from 'lucide-react'
import { useState } from 'react'
import { accents, comparePhrases } from '../content'
import { useAccentVoice } from '../hooks/useAccentVoice'

export function AccentExplorerPage() {
  const [selected, setSelected] = useState(accents[0])
  const [phrase, setPhrase] = useState(comparePhrases[0])
  const { speak, stop, canSpeak, playing, error } = useAccentVoice()
  const available = canSpeak(selected.locale)

  function listen(text: string, locale: string) {
    const key = `${locale}:${text}`
    if (playing === key) stop()
    else void speak(text, locale, 1, key)
  }

  const icon = (text: string, locale: string) =>
    playing === `${locale}:${text}` ? <Square size={14} /> : <Play size={14} />

  return (
    <div className="page-content">
      <div className="page-heading"><div><h1>Hear the differences</h1><p>Play one sentence in each accent, then look closer at the one you want to understand better.</p></div></div>
      {error && <p className="error-text" role="alert">{error}</p>}
      <section className="card compare-card">
        <label htmlFor="compare">Sentence to compare</label>
        <select id="compare" value={phrase} onChange={(event) => { stop(); setPhrase(event.target.value) }}>
          {comparePhrases.map((item) => <option key={item}>{item}</option>)}
        </select>
        <div className="compare-row">
          {accents.map((accent) => (
            <button key={accent.locale} type="button" className="btn btn-secondary btn-small" disabled={!canSpeak(accent.locale)}
              title={canSpeak(accent.locale) ? undefined : 'No voice for this accent on this device'} onClick={() => listen(phrase, accent.locale)}>
              {icon(phrase, accent.locale)} {accent.name}
            </button>
          ))}
        </div>
      </section>
      <div className="accent-layout">
        <div className="accent-list">{accents.map((accent) => (
          <button key={accent.locale} type="button" aria-pressed={selected === accent} className={`accent-option ${selected === accent ? 'active' : ''}`} onClick={() => setSelected(accent)}>
            <span className="accent-orb"><Globe2 size={18} /></span><span><strong>{accent.name}</strong><small>{accent.region}</small></span>{selected === accent && <Check size={16} />}
          </button>
        ))}</div>
        <section className="accent-detail card">
          <h2>{selected.name}</h2>
          <p>{selected.summary}</p>
          <div className="grid-2">
            <article><h3>What to listen for</h3><ul>{selected.features.map((feature) => <li key={feature}>{feature}</li>)}</ul></article>
            <article>
              <h3>Example sentences</h3>
              {selected.phrases.map((text) => (
                <div className="phrase-box" key={text}>
                  <button type="button" className="icon-button" disabled={!available} aria-label={`Play: ${text}`} onClick={() => listen(text, selected.locale)}>{icon(text, selected.locale)}</button>
                  <span>{text}</span>
                </div>
              ))}
            </article>
          </div>
          {!available && <p className="feedback-warn">This browser has no {selected.name} voice. Microsoft Edge usually has more English accents, or you can add a speech voice in your device settings.</p>}
          <p className="sample-note">These are computer voices, not recordings of people. Indian English is spoken by Sarvam when a key is set, and the other accents come from your browser.</p>
        </section>
      </div>
    </div>
  )
}
