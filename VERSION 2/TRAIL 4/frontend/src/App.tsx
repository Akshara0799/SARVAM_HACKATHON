import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { AppShell } from './components/AppShell'
import { LearnerProvider } from './hooks/LearnerProvider'
import { ConversationPage } from './pages/ConversationPage'
import { CheckpointPage } from './pages/CheckpointPage'
import { CreateLessonPage } from './pages/CreateLessonPage'
import { DashboardPage } from './pages/DashboardPage'
import { ExercisePage } from './pages/ExercisePage'
import { LandingPage } from './pages/LandingPage'
import { OnboardingPage } from './pages/OnboardingPage'
import { PathPage } from './pages/PathPage'
import { ProgressPage } from './pages/ProgressPage'
import { ReviewPage } from './pages/ReviewPage'
import { SpeakingPage } from './pages/SpeakingPage'
import { StepPage } from './pages/StepPage'
import { UnitPage } from './pages/UnitPage'

export default function App() {
  return (
    <BrowserRouter>
      <LearnerProvider>
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/onboarding" element={<OnboardingPage />} />
          <Route element={<AppShell />}>
            <Route path="/dashboard" element={<DashboardPage />} />
            <Route path="/path" element={<PathPage />} />
            <Route path="/path/:unitId" element={<UnitPage />} />
            <Route path="/path/:unitId/:step" element={<StepPage />} />
            <Route path="/checkpoint/:levelId" element={<CheckpointPage />} />
            <Route path="/review" element={<ReviewPage />} />
            <Route path="/create" element={<CreateLessonPage />} />
            <Route path="/learn" element={<Navigate to="/path" replace />} />
            <Route path="/conversation" element={<ConversationPage />} />
            <Route path="/speaking" element={<SpeakingPage />} />
            <Route path="/listening" element={<ExercisePage key="listening" kind="listening" />} />
            <Route path="/quiz" element={<ExercisePage key="quiz" kind="quiz" />} />
            <Route path="/progress" element={<ProgressPage />} />
          </Route>
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </LearnerProvider>
    </BrowserRouter>
  )
}
