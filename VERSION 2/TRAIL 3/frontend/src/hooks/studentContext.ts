import { createContext, useContext } from 'react'
import type { Student } from '../types'

export type StudentContextValue = {
  student: Student | null
  setStudent: (student: Student | null) => void
  live: boolean | null
  serverError: string
}

export const StudentContext = createContext<StudentContextValue | null>(null)

export function useStudentContext(): StudentContextValue {
  const context = useContext(StudentContext)
  if (!context) throw new Error('useStudentContext must be used inside StudentProvider')
  return context
}

/** For pages inside AppShell, which only shows them once there is a profile. */
export function useStudent(): Student {
  const { student } = useStudentContext()
  if (!student) throw new Error('This page needs a learner profile')
  return student
}
