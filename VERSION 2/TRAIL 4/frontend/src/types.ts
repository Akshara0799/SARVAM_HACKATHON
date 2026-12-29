export type Language = { code: string; name: string; native: string; script: string; glyph: string }

export type Level = 'beginner' | 'intermediate' | 'advanced'

export type LearnerInput = {
  name: string
  base_language: string
  target_language: string
  level: Level
  goal: string
  daily_goal: number
}

export type Learner = LearnerInput & { id: number }

export type PhraseText = { text: string; romanization: string; meaning: string }

export type Phrase = PhraseText & { id: string; unit_id: string }

export type Unit = {
  id: string
  title: string
  summary: string
  kind: 'words' | 'phrases'
  note: string | null
  phrases: Phrase[]
}

export type Step = 'learn' | 'match' | 'listen' | 'speak' | 'test'

export type PathUnit = {
  id: string
  title: string
  summary: string
  kind: 'words' | 'phrases'
  size: number
  unlocked: boolean
  completed: boolean
  steps: Record<Step, boolean>
  spoken: number
  speak_goal: number
  best_test: number | null
}

export type PathLevel = {
  id: string
  title: string
  summary: string
  scenario: string
  unlocked: boolean
  completed: boolean
  units: PathUnit[]
}

export type LearningPath = {
  levels: PathLevel[]
  next: { unit_id: string; step: Step } | null
  units_done: number
  units_total: number
  review_due: number
  items_known: number
  pass_percent: number
}

export type CustomLesson = { title: string; phrases: PhraseText[] }

export type Scenario = { id: string; title: string }

export type PartnerReply = PhraseText & {
  correction: { corrected: string; explanation: string } | null
  suggestions: PhraseText[]
}

export type SpeakingResult = {
  score: number
  passed: boolean
  words: { text: string; matched: boolean }[]
  extra_words: string[]
  transcript: string
}

export type Question = {
  mode: 'listen' | 'recall' | 'recognise' | 'build'
  phrase: Phrase
  options: Phrase[]
  tiles: string[] | null
}

export type ExerciseKind = 'listening' | 'quiz' | 'test' | 'checkpoint' | 'review'

export type ExerciseResult = { correct: number; total: number; score: number; passed: boolean }

export type ActivityKind = 'lesson' | 'match' | 'conversation' | 'speaking' | ExerciseKind

export type Progress = {
  language: string
  daily_goal: number
  today_count: number
  streak: number
  counts: Record<ActivityKind, number>
  average_scores: Record<'speaking' | 'listening' | 'test', number | null>
  week: { date: string; count: number }[]
  recent: { kind: ActivityKind; ref: string; score: number | null; text: string | null; created_at: string }[]
  languages: { code: string; count: number }[]
}
