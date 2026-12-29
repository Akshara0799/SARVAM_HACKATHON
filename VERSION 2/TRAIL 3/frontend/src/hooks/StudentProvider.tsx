import { useCallback, useEffect, useMemo, useState, type ReactNode } from 'react'
import { ApiError, api, errorText } from '../services/api'
import type { Student } from '../types'
import { StudentContext } from './studentContext'

const storageKey = 'accentverse.student'

function readSaved(): Student | null {
  try {
    const value = JSON.parse(localStorage.getItem(storageKey) ?? 'null') as Student | null
    return value && Number.isInteger(value.id) && value.name ? value : null
  } catch {
    return null
  }
}

export function StudentProvider({ children }: { children: ReactNode }) {
  const [student, updateStudent] = useState<Student | null>(readSaved)
  const [live, setLive] = useState<boolean | null>(null)
  const [serverError, setServerError] = useState('')

  const setStudent = useCallback((value: Student | null) => {
    if (value) localStorage.setItem(storageKey, JSON.stringify(value))
    else localStorage.removeItem(storageKey)
    updateStudent(value)
  }, [])

  useEffect(() => {
    api.health().then((health) => setLive(health.live)).catch((cause) => setServerError(errorText(cause)))
    const saved = readSaved()
    if (saved) {
      // The database may have been reset since this browser saved the profile.
      api.user(saved.id).then(setStudent).catch((cause) => {
        if (cause instanceof ApiError && cause.status === 404) setStudent(null)
      })
    }
  }, [setStudent])

  const context = useMemo(() => ({ student, setStudent, live, serverError }), [student, setStudent, live, serverError])
  return <StudentContext.Provider value={context}>{children}</StudentContext.Provider>
}
