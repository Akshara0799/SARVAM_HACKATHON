import { ArrowRight, AudioLines, Globe2, Mic2, MessageCircle, Sparkles } from 'lucide-react'
import { Link } from 'react-router-dom'
import { Brand } from '../components/Brand'

export function LandingPage() {
  return (
    <div className="landing">
      <nav className="landing-nav">
        <Brand />
        <div className="landing-links"><a href="#features">Features</a><a href="#accents">Accents</a><Link className="btn btn-small" to="/onboarding">Start learning <ArrowRight size={14} /></Link></div>
      </nav>
      <section className="hero">
        <div className="hero-copy">
          <span className="hero-badge"><Sparkles size={13} /> AI-POWERED ENGLISH PRACTICE</span>
          <h1>Speak naturally.<br /><span>Understand globally.</span></h1>
          <p>Build confidence through real conversation, accent familiarity, listening practice and pronunciation comparison.</p>
          <div className="hero-actions"><Link className="btn" to="/onboarding">Start learning <ArrowRight size={15} /></Link><Link className="hero-note" to="/accents"><Globe2 size={15} /> Explore accents</Link></div>
        </div>
        <div className="hero-visual" aria-label="AI voice conversation preview">
          <div className="roadmap-preview card">
            <div className="preview-head"><strong>Today's speaking session</strong><span className="preview-chip">10 MIN</span></div>
            <div className="voice-preview"><span className="voice-orb"><Mic2 size={28} /></span><div className="waveform">{[18,32,24,46,28,52,34,44,20,38].map((height, index) => <span key={index} style={{ height }} />)}</div></div>
            <div className="preview-message"><span>A</span><p>Let's practise introducing yourself at a job interview.</p></div>
            <div className="preview-progress"><span /></div>
          </div>
          <div className="floating-note card"><span className="note-icon"><AudioLines size={18} /></span><span><strong>Hear, speak, improve</strong><small>Turn-based voice practice</small></span></div>
        </div>
      </section>
      <section className="landing-section" id="features">
        <div className="landing-section-heading"><p className="eyebrow">ONE PLACE TO GROW</p><h2>Practice the skills that matter</h2></div>
        <div className="grid-3">
          <article className="feature-card card"><span className="feature-icon"><MessageCircle /></span><h3>AI conversations</h3><p>Practise interviews, travel, restaurants and everyday conversation with a partner who remembers what you said and corrects mistakes.</p></article>
          <article className="feature-card card"><span className="feature-icon"><Globe2 /></span><h3>Accent explorer</h3><p>Learn the characteristics and regional variation of major English accents without treating regions as monolithic.</p></article>
          <article className="feature-card card"><span className="feature-icon"><Mic2 /></span><h3>Pronunciation review</h3><p>Record yourself and see which words were understood, and which to say again.</p></article>
        </div>
      </section>
      <section className="landing-section soft" id="accents"><div className="section-inner"><div className="landing-section-heading"><p className="eyebrow">ACCENT FAMILIES</p><h2>Understand more than one way to speak English</h2></div><div className="language-list"><span className="language-tag">British English</span><span className="language-tag">American English</span><span className="language-tag">Australian English</span><span className="language-tag">Canadian English</span><span className="language-tag">Indian English</span></div></div></section>
      <section className="landing-section"><div className="journey-card card"><div className="journey-copy"><p className="eyebrow">HOW IT WORKS</p><h3>Listen. Speak. Review. Repeat.</h3><p>Choose a scenario, record your response, get a reply and corrections, listen back, and keep improving.</p><Link className="btn btn-small" to="/onboarding">Build my practice plan <ArrowRight size={14} /></Link></div><div className="journey-list"><div className="journey-line"><span>01</span>Choose a goal</div><div className="journey-line"><span>02</span>Record a response</div><div className="journey-line"><span>03</span>Review and compare</div><div className="journey-line"><span>04</span>Track your progress</div></div></div></section>
      <footer className="landing-footer">AccentVerse · Speak naturally. Understand globally.</footer>
    </div>
  )
}
