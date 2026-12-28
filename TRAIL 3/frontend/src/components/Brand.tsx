import { AudioLines } from 'lucide-react'

export function Brand() {
  return (
    <a className="brand" href="/" aria-label="AccentVerse home">
      <span className="brand-mark"><AudioLines size={21} /></span>
      <span><span className="brand-name">AccentVerse</span><span className="brand-sub">Speak with confidence</span></span>
    </a>
  )
}
