import { createContext, useContext } from 'react'
import type { Language, Learner } from '../types'

export type LearnerContextValue = {
  learner: Learner | null
  setLearner: (learner: Learner | null) => void
  languages: Language[]
  languageOf: (code: string) => Language
  live: boolean | null
  serverError: string
}

export const LearnerContext = createContext<LearnerContextValue | null>(null)

export function useLearnerContext(): LearnerContextValue {
  const context = useContext(LearnerContext)
  if (!context) throw new Error('useLearnerContext must be used inside LearnerProvider')
  return context
}

/** For pages inside AppShell, which only renders them once a learner profile exists. */
export function useLearner() {
  const { learner, languageOf } = useLearnerContext()
  if (!learner) throw new Error('useLearner needs a learner profile')
  return { learner, target: languageOf(learner.target_language), base: languageOf(learner.base_language) }
}
