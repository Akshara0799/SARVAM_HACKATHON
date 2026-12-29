export type Student = {
  id: number
  name: string
  target_role: string
  daily_minutes: number
  language: string
  experience_level: string
  goal?: string
  focus?: string
  goal_id?: number
}

export type Lesson = {
  id: number
  title: string
  summary: string | null
  content: string | null
  position: number
  estimated_minutes: number
}

export type Module = {
  id: number
  title: string
  description: string | null
  position: number
  lessons: Lesson[]
}

export type Roadmap = {
  goal_id: number
  title: string
  modules: Module[]
}

export type QuizQuestion = {
  question: string
  options: string[]
  answer_index: number
  explanation: string | null
}

export type Quiz = {
  quiz_id: number
  title: string
  questions: QuizQuestion[]
}

export type Progress = {
  user_id: number
  completed_lessons: number
  total_attempted_lessons: number
  lessons: { lesson_id: number; completed: boolean; completed_at: string | null }[]
  quiz_attempts: number
  average_quiz_score: number | null
  missed_questions: number
  mastery: { module_id: number; title: string; answered: number; percent: number | null }[]
}
