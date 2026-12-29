import { useCallback, useEffect, useMemo, useState, type ReactNode } from 'react'
import { ApiError, api, errorText } from '../services/api'
import type { Language, Learner } from '../types'
import { LearnerContext } from './learnerContext'

const storageKey = 'linguaverse.learner'

function readSaved(): Learner | null {
  try {
    const value = JSON.parse(localStorage.getItem(storageKey) ?? 'null') as Learner | null
    return value && Number.isInteger(value.id) && value.target_language ? value : null
  } catch {
    return null
  }
}

export function LearnerProvider({ children }: { children: ReactNode }) {
  const [learner, updateLearner] = useState<Learner | null>(readSaved)
  const [languages, setLanguages] = useState<Language[]>([])
  const [live, setLive] = useState<boolean | null>(null)
  const [serverError, setServerError] = useState('')

  const setLearner = useCallback((value: Learner | null) => {
    if (value) localStorage.setItem(storageKey, JSON.stringify(value))
    else localStorage.removeItem(storageKey)
    updateLearner(value)
  }, [])

  useEffect(() => {
    Promise.all([api.languages(), api.health()])
      .then(([list, health]) => {
        setLanguages(list)
        setLive(health.live)
      })
      .catch((cause) => setServerError(errorText(cause)))
    const saved = readSaved()
    if (saved) {
      // The database may have been reset since this browser saved the profile.
      api.learner(saved.id).then(setLearner).catch((cause) => {
        if (cause instanceof ApiError && cause.status === 404) setLearner(null)
      })
    }
  }, [setLearner])

  const context = useMemo(() => ({
    learner, setLearner, languages, live, serverError,
    languageOf: (code: string) => languages.find((language) => language.code === code)
      ?? { code, name: code, native: code, script: '', glyph: '' },
  }), [learner, setLearner, languages, live, serverError])

  return <LearnerContext.Provider value={context}>{children}</LearnerContext.Provider>
}
