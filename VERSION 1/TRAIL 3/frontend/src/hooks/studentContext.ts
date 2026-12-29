import { createContext } from 'react'
import type { Student } from '../types'

export type StudentContextValue = {
  student: Student | null
  setStudent: (student: Student | null) => void
}

export const StudentContext = createContext<StudentContextValue | null>(null)
export const studentStorageKey = 'accentverse.student'
