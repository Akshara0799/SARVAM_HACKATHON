import { Languages } from 'lucide-react'
import { Link } from 'react-router-dom'

export function Brand({ to = '/' }: { to?: string }) {
  return (
    <Link className="brand" to={to} aria-label="LinguaVerse home">
      <span className="brand-mark"><Languages size={21} /></span>
      <span><span className="brand-name">LinguaVerse</span><span className="brand-sub">Learn by speaking</span></span>
    </Link>
  )
}
