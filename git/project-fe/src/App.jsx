import { useCallback, useEffect, useState } from 'react'

const API = import.meta.env.VITE_API_URL ?? 'http://localhost:47102'

// ADR-007 law 3: one page, three states. FR-006 is the message, FR-007 the error.
export default function App() {
  const [state, setState] = useState({ status: 'loading' })

  const load = useCallback(async () => {
    setState({ status: 'loading' })
    try {
      const response = await fetch(`${API}/api/hello`)
      const body = await response.json()
      if (!response.ok) throw new Error(body.error ?? `HTTP ${response.status}`)
      setState({ status: 'ready', message: body.message })
    } catch {
      setState({ status: 'error' })
    }
  }, [])

  useEffect(() => { load() }, [load])

  return (
    <div className="lg-hero page">
      <main className="lg-card greeting" aria-busy={state.status === 'loading'}>
        <span className="lg-eyebrow">Release 0 · Hello World</span>
        {state.status === 'loading' && <p role="status">Loading the greeting…</p>}
        {state.status === 'ready' && <h1>{state.message}</h1>}
        {state.status === 'error' && (
          <div role="alert">
            <h1>We couldn’t load the greeting.</h1>
            <p>The API or its database isn’t answering right now.</p>
            <button className="lg-btn lg-btn--solid" onClick={load}>Try again</button>
          </div>
        )}
        <p className="path">database → API → this page</p>
      </main>
      <ThemeToggle />
    </div>
  )
}

// Light and dark are the kit's own. The page follows the reader's system until they choose.
function ThemeToggle() {
  const [theme, setTheme] = useState(() =>
    window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light')
  const next = theme === 'dark' ? 'light' : 'dark'
  const choose = () => {
    document.documentElement.dataset.theme = next
    setTheme(next)
  }
  return (
    <button className="lg-btn lg-btn--ghost lg-btn--sm toggle" onClick={choose}>
      Switch to the {next} theme
    </button>
  )
}
