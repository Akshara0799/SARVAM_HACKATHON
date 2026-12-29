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

export type Unit = { id: string; title: string; summary: string; phrases: Phrase[] }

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

export type Question = { phrase: Phrase; options: Phrase[] }

export type ActivityKind = 'lesson' | 'conversation' | 'speaking' | 'listening' | 'quiz'

export type Progress = {
  language: string
  daily_goal: number
  today_count: number
  streak: number
  counts: Record<ActivityKind, number>
  average_scores: Record<'speaking' | 'listening' | 'quiz', number | null>
  completed_units: string[]
  week: { date: string; count: number }[]
  recent: { kind: ActivityKind; ref: string; score: number | null; text: string | null; created_at: string }[]
  languages: { code: string; count: number }[]
}
