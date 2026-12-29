import type { Language } from '../types'

type Props = {
  languages: Language[]
  value: string
  exclude: string
  onChange: (code: string) => void
}

export function LanguagePicker({ languages, value, exclude, onChange }: Props) {
  return (
    <div className="language-picker" role="radiogroup" aria-label="Language to learn">
      {languages.filter((language) => language.code !== exclude).map((language) => (
        <button key={language.code} type="button" role="radio" aria-checked={value === language.code}
          className={`language-choice${value === language.code ? ' active' : ''}`} onClick={() => onChange(language.code)}>
          <span className="language-glyph" lang={language.code}>{language.glyph}</span>
          <span><strong>{language.name}</strong><small lang={language.code}>{language.native}</small></span>
        </button>
      ))}
    </div>
  )
}
