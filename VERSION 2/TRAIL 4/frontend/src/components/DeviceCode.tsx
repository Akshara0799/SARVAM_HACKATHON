import { useState, type FormEvent } from 'react'
import { api, errorText } from '../services/api'
import type { Learner } from '../types'

/** Shows the learner's private code on request. */
export function ShowDeviceCode({ learnerId }: { learnerId: number }) {
  const [code, setCode] = useState('')
  const [error, setError] = useState('')
  const [copied, setCopied] = useState(false)

  async function show() {
    setError('')
    try {
      setCode((await api.learnerCode(learnerId)).code)
    } catch (cause) {
      setError(errorText(cause))
    }
  }

  async function copy() {
    try {
      await navigator.clipboard.writeText(code)
      setCopied(true)
    } catch {
      setError('Copying did not work. Select the code and copy it yourself.')
    }
  }

  return (
    <section className="card chart-card recent-card">
      <h2>Continue on another device</h2>
      <p className="muted">Open LinguaVerse there, choose “I have a code” and enter this code. Anyone with it can open your progress, so keep it private.</p>
      {code
        ? <p className="device-code"><code>{code}</code> <button type="button" className="btn btn-secondary btn-small" onClick={() => void copy()}>{copied ? 'Copied' : 'Copy'}</button></p>
        : <button type="button" className="btn btn-secondary btn-small" onClick={() => void show()}>Show my code</button>}
      {error && <p className="error-text" role="alert">{error}</p>}
    </section>
  )
}

export function EnterDeviceCode({ onOpen }: { onOpen: (learner: Learner) => void }) {
  const [open, setOpen] = useState(false)
  const [code, setCode] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  async function submit(event: FormEvent) {
    event.preventDefault()
    setBusy(true)
    setError('')
    try {
      onOpen(await api.openWithCode(code))
    } catch (cause) {
      setError(errorText(cause))
      setBusy(false)
    }
  }

  if (!open) return <button type="button" className="inline-link code-link" onClick={() => setOpen(true)}>I have a code from another device</button>
  return (
    <form className="code-form" onSubmit={submit}>
      <div className="field"><label htmlFor="code">Your code</label><input id="code" value={code} onChange={(event) => setCode(event.target.value)} placeholder="ABCD-EFGH-JKMN" autoComplete="off" maxLength={40} required /></div>
      <button className="btn btn-secondary btn-small" disabled={busy || !code.trim()}>{busy ? 'Opening…' : 'Open my progress'}</button>
      {error && <p className="error-text" role="alert">{error}</p>}
    </form>
  )
}
