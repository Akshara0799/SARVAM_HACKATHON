import { ArrowRight, AudioLines, BookOpen, Check, Globe2, Mic2, Sparkles, Target, Trophy, WandSparkles } from 'lucide-react'
import { Link } from 'react-router-dom'
import { Brand } from '../components/Brand'

const languages = ['English', 'हिंदी', 'தமிழ்', 'తెలుగు', 'ಕನ್ನಡ', 'മലയാളം', 'বাংলা', 'मराठी', 'ગુજરાતી', 'ਪੰਜਾਬੀ', 'ଓଡ଼ିଆ']

export function LandingPage() {
  return (
    <div className="landing">
      <nav className="landing-nav">
        <Brand />
        <div className="landing-links">
          <a href="#features">Features</a><a href="#how-it-works">How it works</a><a href="#languages">Languages</a>
          <Link className="btn btn-small" to="/onboarding">Start learning <ArrowRight size={14} /></Link>
        </div>
      </nav>

      <section className="hero">
        <div className="hero-copy">
          <span className="hero-badge"><Sparkles size={13} /> YOUR PERSONAL AI LEARNING PARTNER</span>
          <h1>Learn anything.<br /><span>Speak any language.</span><br />Grow every day.</h1>
          <p>Build a skill that moves you forward. Get a learning path made for you, practice with an AI tutor, and learn in the language that feels like home.</p>
          <div className="hero-actions">
            <Link className="btn" to="/onboarding">Create my learning path <ArrowRight size={15} /></Link>
            <span className="hero-note"><Check size={14} /> Free to start · No sign-up friction</span>
          </div>
        </div>
        <div className="hero-visual" aria-label="A preview of your personalized learning path">
          <div className="roadmap-preview card">
            <div className="preview-head"><strong>Your path to Python</strong><span className="preview-chip">BEGINNER</span></div>
            <div className="preview-progress"><span /></div>
            <div className="preview-module"><span className="step-dot done"><Check size={13} /></span><span><strong>Python foundations</strong><small>4 bite-sized lessons · 45 min</small></span></div>
            <div className="preview-module"><span className="step-dot">02</span><span><strong>Make your first program</strong><small>3 lessons · Build as you learn</small></span></div>
            <div className="preview-module"><span className="step-dot">03</span><span><strong>Bring your ideas to life</strong><small>5 lessons · A project to share</small></span></div>
            <div className="preview-module"><span className="step-dot">04</span><span><strong>Ready for the real world</strong><small>Practice · Review · Grow</small></span></div>
          </div>
          <div className="floating-note card"><span className="note-icon"><AudioLines size={18} /></span><span><strong>Learn in your language</strong><small>Listen, speak, and understand</small></span></div>
        </div>
      </section>

      <section className="landing-section" id="features">
        <div className="landing-section-heading"><p className="eyebrow">MADE FOR THE WAY YOU LEARN</p><h2>Small steps. Real skills.</h2><p>Everything you need to turn a goal into a habit—and a habit into something you can do.</p></div>
        <div className="grid-3">
          <article className="feature-card card"><span className="feature-icon"><Target size={19} /></span><h3>A path that fits you</h3><p>Get a focused roadmap shaped around your goal, experience, and the time you have each day.</p></article>
          <article className="feature-card card"><span className="feature-icon"><Mic2 size={19} /></span><h3>Learn by talking</h3><p>Ask questions by voice or text. Your tutor meets you where you are and explains things clearly.</p></article>
          <article className="feature-card card"><span className="feature-icon"><Trophy size={19} /></span><h3>See how far you’ve come</h3><p>Practice with quick quizzes, get useful feedback, and celebrate the progress you make.</p></article>
        </div>
      </section>

      <section className="landing-section soft" id="how-it-works">
        <div className="section-inner">
          <div className="landing-section-heading"><p className="eyebrow">A SIMPLE WAY TO GET GOING</p><h2>Your next skill starts here</h2><p>No complicated setup. Just pick a goal and take the first step.</p></div>
          <div className="how-grid">
            <div className="how-step"><span>01</span><strong>Tell us what you want to learn</strong><p>Choose a skill, your level, preferred language, and a daily learning rhythm.</p></div>
            <div className="how-step"><span>02</span><strong>Follow your personal roadmap</strong><p>Move through short, practical lessons that build on each other.</p></div>
            <div className="how-step"><span>03</span><strong>Practice, ask, and improve</strong><p>Talk through questions with your tutor, take a quiz, and track your progress.</p></div>
          </div>
        </div>
      </section>

      <section className="landing-section" id="languages">
        <div className="landing-section-heading"><p className="eyebrow">LEARN IN THE LANGUAGE YOU LOVE</p><h2>Your language belongs in the classroom</h2><p>Explore lessons, conversations, and voice support across Indian languages.</p></div>
        <div className="language-list">{languages.map((language) => <span className="language-tag" key={language}>{language}</span>)}</div>
      </section>

      <section className="landing-section">
        <div className="journey-card card">
          <div className="journey-copy"><p className="eyebrow">A SAMPLE LEARNING JOURNEY</p><h3>From “I’m curious” to “I built it.”</h3><p>Imagine starting Python as a beginner. Your path begins with simple ideas, gives you a place to ask every question, and ends with a project you can call your own.</p><Link className="btn btn-small" to="/onboarding">Build my roadmap <ArrowRight size={14} /></Link></div>
          <div className="journey-list">
            <div className="journey-line"><span className="step-dot done"><Check size={13} /></span>Understand the building blocks</div>
            <div className="journey-line"><span className="step-dot done"><BookOpen size={13} /></span>Practice with your AI tutor</div>
            <div className="journey-line"><span className="step-dot"><WandSparkles size={13} /></span>Create a tiny project of your own</div>
            <div className="journey-line"><span className="step-dot"><Globe2 size={13} /></span>Share what you’ve learned</div>
          </div>
        </div>
      </section>
      <footer className="landing-footer">SkillSprint AI · Learn something new, one small step at a time.</footer>
    </div>
  )
}
