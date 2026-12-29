import { useCallback, useMemo, useState, type ReactNode } from 'react'
import type { Student } from '../types'
import { StudentContext, studentStorageKey } from './studentContext'

function readStudent(): Student | null {
  const value = localStorage.getItem(studentStorageKey)
  if (!value) return null
  try {
    const parsed = JSON.parse(value) as Student
    return Number.isInteger(parsed.id) && parsed.name ? parsed : null
  } catch (cause) {
    if (!(cause instanceof SyntaxError)) throw cause
    console.warn('Ignoring an invalid saved learner profile.', cause)
    localStorage.removeItem(studentStorageKey)
    return null
  }
}

export function StudentProvider({ children }: { children: ReactNode }) {
  const [student, updateStudent] = useState<Student | null>(readStudent)
  const setStudent = useCallback((value: Student | null) => {
    if (value) localStorage.setItem(studentStorageKey, JSON.stringify(value))
    else localStorage.removeItem(studentStorageKey)
    updateStudent(value)
  }, [])
  const context = useMemo(() => ({ student, setStudent }), [student, setStudent])
  return <StudentContext.Provider value={context}>{children}</StudentContext.Provider>
}
