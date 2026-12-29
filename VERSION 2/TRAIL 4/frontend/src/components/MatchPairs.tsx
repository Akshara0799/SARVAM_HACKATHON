import { ArrowRight } from 'lucide-react'
import { useMemo, useState } from 'react'
import { useLearner } from '../hooks/learnerContext'
import type { Phrase } from '../types'

function shuffled<T>(items: T[]): T[] {
  const copy = [...items]
  for (let i = copy.length - 1; i > 0; i -= 1) {
    const j = Math.floor(Math.random() * (i + 1))
    ;[copy[i], copy[j]] = [copy[j], copy[i]]
  }
  return copy
}

type Props = { phrases: Phrase[]; saving: boolean; onDone: (mistakes: number) => void }

/** Pair each word with its meaning, at most five pairs on screen at once. */
export function MatchPairs({ phrases, saving, onDone }: Props) {
  const { target } = useLearner()
  const rounds = useMemo(() => {
    const order = shuffled(phrases)
    const count = Math.ceil(order.length / 5)
    const size = Math.ceil(order.length / count)
    return Array.from({ length: count }, (_, index) => {
      const items = order.slice(index * size, (index + 1) * size)
      return { left: items, right: shuffled(items) }
    })
  }, [phrases])
  const [round, setRound] = useState(0)
  const [matched, setMatched] = useState<string[]>([])
  const [left, setLeft] = useState('')
  const [right, setRight] = useState('')
  const [wrong, setWrong] = useState(false)
  const [mistakes, setMistakes] = useState(0)

  const current = rounds[round]
  const roundDone = current.left.every((phrase) => matched.includes(phrase.id))
  const lastRound = round === rounds.length - 1

  function pick(side: 'left' | 'right', id: string) {
    // After a wrong pair, the next pick starts a new pair.
    const nextLeft = side === 'left' ? id : wrong ? '' : left
    const nextRight = side === 'right' ? id : wrong ? '' : right
    setWrong(false)
    if (nextLeft && nextLeft === nextRight) {
      setMatched([...matched, id])
      setLeft('')
      setRight('')
      return
    }
    setLeft(nextLeft)
    setRight(nextRight)
    if (nextLeft && nextRight) {
      setWrong(true)
      setMistakes(mistakes + 1)
    }
  }

  const cardClass = (id: string, selected: string) =>
    `match-card${matched.includes(id) ? ' matched' : id === selected ? wrong ? ' wrong' : ' selected' : ''}`

  return (
    <section className="card exercise-card">
      <div className="step-progress" role="progressbar" aria-label="Pairs matched" aria-valuemin={0} aria-valuemax={phrases.length} aria-valuenow={matched.length}><span style={{ width: `${(matched.length / phrases.length) * 100}%` }} /></div>
      <p className="muted">Pick a {target.name} card, then its meaning.</p>
      <div className="match-grid">
        <div>{current.left.map((phrase) => (
          <button type="button" key={phrase.id} className={cardClass(phrase.id, left)} aria-pressed={left === phrase.id} disabled={matched.includes(phrase.id)} onClick={() => pick('left', phrase.id)}><strong lang={target.code}>{phrase.text}</strong>{phrase.romanization && <em>{phrase.romanization}</em>}</button>
        ))}</div>
        <div>{current.right.map((phrase) => (
          <button type="button" key={phrase.id} className={cardClass(phrase.id, right)} aria-pressed={right === phrase.id} disabled={matched.includes(phrase.id)} onClick={() => pick('right', phrase.id)}>{phrase.meaning}</button>
        ))}</div>
      </div>
      <p className={wrong ? 'feedback-bad' : 'feedback-good'} aria-live="polite">{wrong ? 'Not a pair. Try another.' : roundDone ? 'All matched.' : '\u00a0'}</p>
      {roundDone && <button type="button" className="btn" disabled={saving} onClick={() => lastRound ? onDone(mistakes) : setRound(round + 1)}>{lastRound ? saving ? 'Saving…' : 'Finish' : 'Next set'} <ArrowRight size={15} /></button>}
    </section>
  )
}
