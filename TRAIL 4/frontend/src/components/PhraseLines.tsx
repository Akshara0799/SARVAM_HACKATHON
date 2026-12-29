import { Loader2, Snail, Volume2 } from 'lucide-react'
import { SLOW_PACE } from '../hooks/useSpeaker'
import type { PhraseText } from '../types'

export function PhraseLines({ phrase, lang }: { phrase: PhraseText; lang: string }) {
  return (
    <div className="phrase-lines">
      <strong lang={lang}>{phrase.text}</strong>
      {phrase.romanization && <em>{phrase.romanization}</em>}
      <span>{phrase.meaning}</span>
    </div>
  )
}

type ListenProps = { text: string; loadingText: string; speak: (text: string, pace?: number) => void }

export function ListenButtons({ text, loadingText, speak }: ListenProps) {
  const loading = loadingText === text
  return (
    <span className="listen-buttons">
      <button type="button" className="icon-button" onClick={() => speak(text)} disabled={loading} aria-label={`Listen: ${text}`} title="Listen">
        {loading ? <Loader2 size={17} className="spin" /> : <Volume2 size={17} />}
      </button>
      <button type="button" className="icon-button" onClick={() => speak(text, SLOW_PACE)} disabled={loading} aria-label={`Listen slowly: ${text}`} title="Listen slowly">
        <Snail size={17} />
      </button>
    </span>
  )
}
