import { useContext } from 'react'
import { StudentContext } from './studentContext'

export function useStudent() {
  const context = useContext(StudentContext)
  if (!context) throw new Error('useStudent must be used inside StudentProvider')
  return context
}
