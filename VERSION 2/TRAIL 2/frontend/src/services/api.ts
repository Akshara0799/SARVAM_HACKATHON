import type { Progress, Quiz, Roadmap, Student } from '../types'

const apiBase = import.meta.env.VITE_API_BASE_URL ?? '/api'

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${apiBase}${path}`, init)
  if (!response.ok) {
    let message = `Request failed (${response.status})`
    try {
      const body = (await response.json()) as { detail?: string | { message?: string } }
      if (typeof body.detail === 'string') message = body.detail
      else if (body.detail?.message) message = body.detail.message
    } catch {
      // Keep the HTTP status as the visible error when the server did not return JSON.
    }
    throw new Error(message)
  }
  return (await response.json()) as T
}

function json(body: unknown): RequestInit {
  return {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  }
}

export const api = {
  health: () => request<{ status: string }>('/health'),
  onboard: (body: {
    name: string
    target_role: string
    daily_minutes: number
    language: string
    experience_level: string
  }) => request<Student>('/onboarding', json(body)),
  createRoadmap: (body: {
    user_id: number
    goal_title: string
    description: string
    focus: string
  }) => request<Roadmap>('/roadmap', json(body)),
  roadmap: (goalId: number) => request<Roadmap>(`/roadmap/${goalId}`),
  lesson: (lessonId: number) => request<{
    id: number
    title: string
    summary: string | null
    content: string | null
    estimated_minutes: number
  }>(`/lessons/${lessonId}`),
  completeLesson: (lessonId: number, userId: number) =>
    request<{ completed: boolean }>(`/lessons/${lessonId}/complete`, json({ user_id: userId })),
  chat: (body: { message: string; user_id: number; language: string; level: string; conversation_id?: number | null; lesson_id?: number | null }) =>
    request<{ conversation_id: number; content: string }>('/tutor/chat', json(body)),
  conversation: (conversationId: number) =>
    request<{ id: number; title: string; messages: { id: number; role: string; content: string }[] }>(
      `/tutor/conversations/${conversationId}`,
    ),
  transcribe: async (file: Blob, languageCode: string) => {
    const form = new FormData()
    form.append('file', file, 'question.webm')
    form.append('language_code', languageCode)
    return request<{ transcript?: string }>('/speech/transcribe', { method: 'POST', body: form })
  },
  synthesize: (text: string, languageCode: string) =>
    request<{ audio_base64: string; mime_type: string; model?: string }>(
      '/speech/synthesize',
      json({
        text,
        language_code: languageCode,
        model: 'bulbul:v4-flash',
      }),
    ),
  generateQuiz: (body: { user_id: number; topic: string; question_count: number; lesson_id?: number }) =>
    request<Quiz>('/quiz/generate', json(body)),
  reviewQuiz: (userId: number) => request<Quiz>('/quiz/review', json({ user_id: userId })),
  evaluateQuiz: (body: { quiz_id: number; user_id: number; answers: number[] }) =>
    request<{ score: number; passed: boolean; correct_answers: number[] }>('/quiz/evaluate', json(body)),
  progress: (userId: number) => request<Progress>(`/progress/${userId}`),
}

export function audioDataUrl(base64: string, mimeType: string): string {
  return `data:${mimeType};base64,${base64}`
}
