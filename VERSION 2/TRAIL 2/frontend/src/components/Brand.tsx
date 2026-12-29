import { GraduationCap } from 'lucide-react'

export function Brand() {
  return (
    <a className="brand" href="/" aria-label="SkillSprint AI home">
      <span className="brand-mark"><GraduationCap size={21} /></span>
      <span><span className="brand-name">SkillSprint</span><span className="brand-sub">AI learning studio</span></span>
    </a>
  )
}
