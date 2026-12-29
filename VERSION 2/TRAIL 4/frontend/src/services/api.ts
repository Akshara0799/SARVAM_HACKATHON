import type {
  CustomLesson, ExerciseKind, ExerciseResult, Language, Learner, LearnerInput, LearningPath, PartnerReply, Progress, Question, Scenario, SpeakingResult, Unit,
} from '../types'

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

function send(body: unknown, method = 'POST'): RequestInit {
  return { method, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }
}

export const api = {
  health: () => request<{ live: boolean }>('/health'),
  languages: () => request<Language[]>('/languages'),
  scenarios: () => request<Scenario[]>('/scenarios'),
  course: (target: string, base: string) =>
    request<{ units: Unit[] }>(`/course?target=${target}&base=${base}`),
  createLearner: (body: LearnerInput) => request<Learner>('/learners', send(body)),
  learner: (id: number) => request<Learner>(`/learners/${id}`),
  updateLearner: ({ id, ...body }: Learner) => request<Learner>(`/learners/${id}`, send(body, 'PUT')),
  learnerCode: (id: number) => request<{ code: string }>(`/learners/${id}/code`, send({})),
  openWithCode: (code: string) => request<Learner>('/learners/open', send({ code })),
  path: (learnerId: number) => request<LearningPath>(`/path/${learnerId}`),
  completeMatch: (learnerId: number, unitId: string, mistakes: number) =>
    request('/match/complete', send({ learner_id: learnerId, unit_id: unitId, mistakes })),
  review: (learnerId: number) => request<{ questions: Question[] }>(`/review/${learnerId}`),
  completeLesson: (learnerId: number, unitId: string) =>
    request('/lessons/complete', send({ learner_id: learnerId, unit_id: unitId })),
  customLesson: (learnerId: number, topic: string) =>
    request<CustomLesson>('/lessons/custom', send({ learner_id: learnerId, topic })),
  startConversation: (learnerId: number, scenario: string) =>
    request<{ chat_id: number; reply: PartnerReply; demo: boolean }>(
      '/conversation/start', send({ learner_id: learnerId, scenario })),
  sendMessage: (chatId: number, message: string) =>
    request<{ reply: PartnerReply; demo: boolean }>('/conversation/message', send({ chat_id: chatId, message })),
  checkSpeaking: (body: { learner_id: number; target: string; transcript: string; phrase_id: string }) =>
    request<SpeakingResult>('/speaking/check', send(body)),
  exercises: (target: string, base: string, kind: ExerciseKind, ref: string) =>
    request<{ questions: Question[] }>(`/exercises?target=${target}&base=${base}&kind=${kind}&ref=${ref}`),
  completeExercise: (body: {
    learner_id: number
    kind: ExerciseKind
    ref: string
    answers: { phrase_id: string; chosen_id: string }[]
  }) => request<ExerciseResult>('/exercises/complete', send(body)),
  transcribe: (audio: Blob, languageCode: string) => {
    const form = new FormData()
    // Safari records MP4; Chrome, Edge and Firefox record WebM or Ogg.
    const extension = audio.type.includes('mp4') ? 'mp4' : audio.type.includes('ogg') ? 'ogg' : 'webm'
    form.append('file', audio, `speech.${extension}`)
    form.append('language_code', languageCode)
    return request<{ transcript: string }>('/speech/transcribe', { method: 'POST', body: form })
  },
  synthesize: (text: string, languageCode: string, pace: number) =>
    request<{ audio_base64: string; mime_type: string }>(
      '/speech/synthesize', send({ text, language_code: languageCode, pace })),
  progress: (learnerId: number) =>
    request<Progress>(`/progress/${learnerId}?utc_offset_minutes=${-new Date().getTimezoneOffset()}`),
}

export function errorText(cause: unknown): string {
  return cause instanceof Error ? cause.message : 'Something went wrong. Please try again.'
}
