import { useState } from 'react'
import { Activity, ArrowDownRight, ArrowRight, BookOpenCheck, CheckCircle2, ClipboardCheck, LayoutDashboard } from 'lucide-react'
import './landing.css'

const views = [
  { title: 'Assessments', icon: ClipboardCheck, heading: 'Your assessment overview', metrics: [{ label: 'Technical skills', value: '82%' }, { label: 'Communication', value: '76%' }], chartTitle: 'Practice by topic', bars: [{ name: 'Coding', value: 82 }, { name: 'Reasoning', value: 68 }, { name: 'Communication', value: 76 }], next: 'Review missed questions before starting another practice assessment.' },
  { title: 'Placement estimate', icon: Activity, heading: 'What shapes your estimate', metrics: [{ label: 'Sample CGPA', value: '8.2' }, { label: 'Projects', value: '3' }], chartTitle: 'Sample assessment inputs', bars: [{ name: 'Technical', value: 82 }, { name: 'Communication', value: 76 }, { name: 'Aptitude', value: 72 }], next: 'Add your academic profile and use your saved assessment scores to generate an estimate.' },
  { title: 'Preparation plan', icon: BookOpenCheck, heading: 'Your preparation plan', metrics: [{ label: 'Practice tasks', value: '5' }, { label: 'Tasks completed', value: '3' }], chartTitle: 'Practice progress', bars: [{ name: 'Coding', value: 80 }, { name: 'Interview', value: 60 }, { name: 'Aptitude', value: 40 }], next: 'Set aside time to practise interview responses using specific examples.' },
]

export default function LandingPage() {
  const [selected, setSelected] = useState(0)
  const view = views[selected]

  return (
    <main className="landing">
      <header className="landing-nav">
        <a className="landing-logo" href="#" aria-label="Placify home">
          <span className="brand-mark">P</span>
          <span className="landing-wordmark">placify</span>
          <span className="landing-school">BMSIT · student workbook</span>
        </a>
        <nav aria-label="Main navigation">
          <a href="#workspace-preview">The workbook</a>
          <a href="#sign-in">Sign in</a>
          <a className="landing-nav-cta" href="#register">Get started <ArrowRight size={15} /></a>
        </nav>
      </header>

      <div className="landing-showcase">
        <section className="landing-hero">
          <p className="landing-kicker"><span /> Placement preparation, with a plan</p>
          <h1>Practice for the <span>next step.</span></h1>
          <p className="landing-intro">Build confidence for placements through technical practice, communication assessments, and a clear plan for what to work on next.</p>
          <div className="landing-actions">
            <a className="landing-primary" href="#register">Open your workbook <ArrowRight size={17} /></a>
            <a className="landing-secondary" href="#workspace-preview">See how it works <ArrowDownRight size={17} /></a>
          </div>
        </section>

        <section className="landing-preview" id="workspace-preview" aria-label="Interactive workbook preview">
          <aside className="landing-preview-nav">
            <div className="landing-workbook"><LayoutDashboard size={18} /> Your workbook</div>
            <div role="group" aria-label="Preview sections">
              {views.map(({ title, icon: Icon }, index) => (
                <button key={title} type="button" aria-pressed={selected === index} onClick={() => setSelected(index)}>
                  <Icon size={16} /><span>{title}</span><ArrowRight size={14} className="landing-tab-arrow" />
                </button>
              ))}
            </div>
            <div className="landing-preview-note"><span /> Student workspace</div>
          </aside>
          <div className="landing-preview-panel" aria-live="polite">
            <div className="landing-preview-heading">
              <div><span>Workspace preview</span><h2>{view.heading}</h2></div>
              <span className="landing-sample-label">Sample view</span>
            </div>
            <div className="landing-preview-content" key={selected}>
              <div className="landing-metrics">
                {view.metrics.map(metric => <div className="landing-metric" key={metric.label}><span>{metric.label}</span><strong>{metric.value}</strong></div>)}
              </div>
              <div className="landing-next"><span className="landing-next-mark"><CheckCircle2 size={17} /></span><div><span className="landing-card-label">Next step</span><h3>Keep your practice moving</h3><p>{view.next}</p></div></div>
              <div className="landing-sample-chart">
                <div className="landing-chart-heading"><div><span className="landing-card-label">Your progress</span><h3>{view.chartTitle}</h3></div><span className="landing-chart-period">Recent</span></div>
                {view.bars.map((bar, index) => <div className="landing-bar" key={bar.name}><span>{bar.name}</span><div className="landing-track"><span className={index === 0 ? 'highlight' : ''} style={{ width: `${bar.value}%` }} /></div><strong>{bar.value}%</strong></div>)}
              </div>
            </div>
            <p className="landing-preview-footnote">Illustrative preview · your account shows your saved progress</p>
          </div>
        </section>
      </div>

      <footer className="landing-footer"><span>Placify</span><span>Practice with direction</span><a href="#register">Start preparing <ArrowRight size={14} /></a></footer>
    </main>
  )
}
