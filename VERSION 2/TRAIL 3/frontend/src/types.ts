export type Level = 'beginner' | 'intermediate' | 'advanced'

export type StudentInput = {
  name: string
  target_role: string
  daily_minutes: number
  language: string
  experience_level: Level
}

export type Student = StudentInput & { id: number }

export type Scenario = { id: string; title: string }

export type PartnerReply = {
  text: string
  correction: { corrected: string; explanation: string } | null
  suggestions: string[]
}

export type SpeakingResult = {
  score: number
  passed: boolean
  words: { text: string; matched: boolean }[]
  extra_words: string[]
  transcript: string
  words_per_minute: number | null
}

export type ActivityKind = 'conversation' | 'speaking' | 'listening'

export type Progress = {
  today_count: number
  streak: number
  counts: Record<ActivityKind, number>
  average_scores: { speaking: number | null; listening: number | null }
  words: number
  speaking_seconds: number
  week: { date: string; count: number }[]
  recent: { kind: ActivityKind; ref: string; score: number | null; created_at: string }[]
}
