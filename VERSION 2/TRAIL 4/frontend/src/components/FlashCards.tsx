import { ArrowLeft, ArrowRight } from 'lucide-react'
import { useEffect, useState } from 'react'
import { useLearner, useLearnerContext } from '../hooks/learnerContext'
import { useSpeaker } from '../hooks/useSpeaker'
import type { Unit } from '../types'
import { ListenButtons, PhraseLines } from './PhraseLines'

export function FlashCards({ unit, saving, onDone }: { unit: Unit; saving: boolean; onDone: () => void }) {
  const { target } = useLearner()
  const { live } = useLearnerContext()
  const { speak, loadingText, error } = useSpeaker(target.code)
  const [index, setIndex] = useState(0)
  const phrase = unit.phrases[index]
  const last = index === unit.phrases.length - 1

  useEffect(() => {
    if (live) void speak(phrase.text)
  }, [live, phrase.text, speak])

  return (
    <section className="card exercise-card">
      <div className="step-progress" role="progressbar" aria-label="Cards seen" aria-valuemin={0} aria-valuemax={unit.phrases.length} aria-valuenow={index + 1}><span style={{ width: `${((index + 1) / unit.phrases.length) * 100}%` }} /></div>
      {unit.note && index === 0 && <p className="unit-note"><strong>Good to know.</strong> {unit.note}</p>}
      <div className="flash-card" aria-live="polite">
        <PhraseLines phrase={phrase} lang={target.code} />
        <ListenButtons text={phrase.text} loadingText={loadingText} speak={speak} />
      </div>
      {error && <p className="error-text" role="alert">{error}</p>}
      <div className="pager">
        <button type="button" className="btn btn-secondary" disabled={index === 0} onClick={() => setIndex(index - 1)}><ArrowLeft size={15} /> Back</button>
        <span className="muted">{index + 1} of {unit.phrases.length}</span>
        <button type="button" className="btn" disabled={saving} onClick={() => last ? onDone() : setIndex(index + 1)}>{last ? saving ? 'Saving…' : 'Finish' : 'Next'} <ArrowRight size={15} /></button>
      </div>
    </section>
  )
}
