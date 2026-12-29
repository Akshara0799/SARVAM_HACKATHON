import type { PartnerReply, Progress, Scenario, SpeakingResult, Student, StudentInput } from '../types'

const apiBase = import.meta.env.VITE_API_BASE_URL ?? '/api'

export class ApiError extends Error {
  status: number
  constructor(status: number, message: string) {
    super(message)
    this.status = status
  }
}

function readDetail(body: unknown): string | null {
  const detail = (body as { detail?: unknown } | null)?.detail
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) {
    const message = (detail[0] as { msg?: string } | undefined)?.msg
    return message ? message.replace(/^Value error, /, '') : null
  }
  return (detail as { message?: string } | undefined)?.message ?? null
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response
  try {
    response = await fetch(`${apiBase}${path}`, init)
  } catch {
    throw new ApiError(0, 'Cannot reach the server. Check that the backend is running on port 8000.')
  }
  const body: unknown = await response.json().catch(() => null)
  if (!response.ok) {
    // Vite's proxy answers with an empty 5xx when the backend is not running.
    const fallback = body === null && response.status >= 500
      ? 'Cannot reach the server. Check that the backend is running on port 8000.'
      : `Request failed (${response.status})`
    throw new ApiError(response.status, readDetail(body) ?? fallback)
  }
  return body as T
}

function send(body: unknown): RequestInit {
  return { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }
}

export const api = {
  health: () => request<{ live: boolean }>('/health'),
  onboard: (body: StudentInput) => request<Student>('/onboarding', send(body)),
  user: (id: number) => request<Student>(`/users/${id}`),
  scenarios: () => request<Scenario[]>('/scenarios'),
  startConversation: (userId: number, scenario: string) =>
    request<{ conversation_id: number; reply: PartnerReply; demo: boolean }>(
      '/conversation/start', send({ user_id: userId, scenario })),
  sendMessage: (conversationId: number, message: string, seconds: number) =>
    request<{ reply: PartnerReply; demo: boolean }>(
      '/conversation/message', send({ conversation_id: conversationId, message, seconds: Math.min(seconds, 60) })),
  analyzeSpeech: (body: { user_id: number; target: string; transcript: string; ref: string; seconds: number }) =>
    request<SpeakingResult>('/pronunciation/analyze', send({ ...body, seconds: Math.min(body.seconds, 60) })),
  completeListening: (userId: number, exerciseId: string, correct: number, total: number) =>
    request<{ score: number }>('/listening/complete', send({ user_id: userId, exercise_id: exerciseId, correct, total })),
  transcribe: (audio: Blob) => {
    const form = new FormData()
    // Safari records MP4; Chrome, Edge and Firefox record WebM or Ogg.
    const extension = audio.type.includes('mp4') ? 'mp4' : audio.type.includes('ogg') ? 'ogg' : 'webm'
    form.append('file', audio, `speech.${extension}`)
    form.append('language_code', 'en-IN')
    return request<{ transcript: string }>('/speech/transcribe', { method: 'POST', body: form })
  },
  synthesize: (text: string, pace: number) =>
    request<{ audio_base64: string; mime_type: string }>(
      '/speech/synthesize', send({ text, language_code: 'en-IN', pace })),
  progress: (userId: number) =>
    request<Progress>(`/progress/${userId}?utc_offset_minutes=${-new Date().getTimezoneOffset()}`),
}

export function errorText(cause: unknown): string {
  return cause instanceof Error ? cause.message : 'Something went wrong. Please try again.'
}
