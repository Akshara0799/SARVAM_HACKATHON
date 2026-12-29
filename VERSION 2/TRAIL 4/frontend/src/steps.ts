import type { PathUnit, Step } from './types'

export const steps: { id: Step; title: string; about: string }[] = [
  { id: 'learn', title: 'Learn', about: 'See and hear each one' },
  { id: 'match', title: 'Match', about: 'Pair it with its meaning' },
  { id: 'listen', title: 'Listen', about: 'Understand it by ear' },
  { id: 'speak', title: 'Speak', about: 'Say it aloud' },
  { id: 'test', title: 'Test', about: 'Pass to open the next unit' },
]

export function nextStep(unit: PathUnit): Step | null {
  return steps.find((step) => !unit.steps[step.id])?.id ?? null
}

export const stepTitle = (id: Step) => steps.find((step) => step.id === id)!.title
