import { ArrowRight, BookOpen, Mic2, MessageCircle, Volume2 } from 'lucide-react'
import { Link } from 'react-router-dom'
import { Brand } from '../components/Brand'
import { useLearnerContext } from '../hooks/learnerContext'

export function LandingPage() {
  const { learner, languages } = useLearnerContext()
  const start = learner ? '/dashboard' : '/onboarding'
  const startLabel = learner ? 'Continue learning' : 'Start learning'
  return (
    <div className="landing">
      <nav className="landing-nav">
        <Brand />
        <div className="landing-links"><a href="#features">Features</a><a href="#languages">Languages</a><Link className="btn btn-small" to={start}>{startLabel} <ArrowRight size={14} /></Link></div>
      </nav>
      <section className="hero">
        <div className="hero-copy">
          <h1>Learn a new language.<br /><span>Start by speaking it.</span></h1>
          <p>Pick a language of India, hear real phrases, say them aloud and hold a conversation with an AI partner who corrects you in the language you already speak.</p>
          <div className="hero-actions"><Link className="btn" to={start}>{startLabel} <ArrowRight size={15} /></Link></div>
        </div>
        <div className="hero-visual" aria-hidden="true">
          <div className="roadmap-preview card">
            <div className="preview-head"><strong>Learning Telugu</strong><span className="preview-chip">Food and drink</span></div>
            <div className="preview-phrase"><strong lang="te-IN">ఒక టీ ఇవ్వండి.</strong><em>oka tea ivvandi</em><span>One tea, please.</span></div>
            <div className="preview-phrase"><strong lang="te-IN">భోజనం చాలా బాగుంది.</strong><em>bhojanam chaalaa baagundi</em><span>The food is very good.</span></div>
          </div>
          <div className="floating-note card"><span className="note-icon"><Volume2 size={18} /></span><span><strong>Hear it, say it, use it</strong><small>With native-script and Latin spelling</small></span></div>
        </div>
      </section>
      <section className="landing-section" id="features">
        <div className="landing-section-heading"><h2>From first words to real conversations</h2></div>
        <div className="grid-3">
          <article className="feature-card card"><span className="feature-icon"><BookOpen /></span><h3>A clear path to follow</h3><p>Three levels of short units. Learn the words, match them, hear them, say them, then pass a test to open the next unit.</p></article>
          <article className="feature-card card"><span className="feature-icon"><Mic2 /></span><h3>Speaking practice</h3><p>Say a phrase and see which words were understood and which to try again.</p></article>
          <article className="feature-card card"><span className="feature-icon"><MessageCircle /></span><h3>AI conversation partner</h3><p>Order food, bargain or meet someone new. Your partner stays in the language you are learning and fixes your mistakes.</p></article>
        </div>
      </section>
      <section className="landing-section soft" id="languages"><div className="section-inner">
        <div className="landing-section-heading"><h2>Choose your language</h2><p>Learn any of them from any other.</p></div>
        <div className="language-list">{languages.map((language) => <span className="language-tag" key={language.code}><b lang={language.code}>{language.native}</b> {language.native !== language.name && language.name}</span>)}</div>
      </div></section>
      <footer className="landing-footer">LinguaVerse. Speech and AI by Sarvam.</footer>
    </div>
  )
}
