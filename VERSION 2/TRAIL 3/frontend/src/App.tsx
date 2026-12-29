import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { AppShell } from './components/AppShell'
import { StudentProvider } from './hooks/StudentProvider'
import { AccentExplorerPage } from './pages/AccentExplorerPage'
import { ConversationPage } from './pages/ConversationPage'
import { DashboardPage } from './pages/DashboardPage'
import { ListeningLabPage } from './pages/ListeningLabPage'
import { OnboardingPage } from './pages/OnboardingPage'
import { LandingPage } from './pages/LandingPage'
import { PronunciationPage } from './pages/PronunciationPage'
import { ProgressPage } from './pages/ProgressPage'

function App() {
  return (
    <BrowserRouter>
      <StudentProvider>
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/onboarding" element={<OnboardingPage />} />
          <Route element={<AppShell />}>
            <Route path="/dashboard" element={<DashboardPage />} />
            <Route path="/accents" element={<AccentExplorerPage />} />
            <Route path="/conversation" element={<ConversationPage />} />
            <Route path="/pronunciation" element={<PronunciationPage />} />
            <Route path="/listening" element={<ListeningLabPage />} />
            <Route path="/progress" element={<ProgressPage />} />
          </Route>
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </StudentProvider>
    </BrowserRouter>
  )
}

export default App
