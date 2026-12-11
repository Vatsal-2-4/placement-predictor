import { useState } from 'react'
import { Activity, ArrowDown, ArrowRight, BookOpenCheck, CheckCircle2, ClipboardCheck, LayoutDashboard, Pause, Play } from 'lucide-react'
import SplitText from './components/SplitText'
import './landing.css'

const views = [
  { title: 'Assessments', icon: ClipboardCheck, heading: 'Your assessment overview', metrics: [{ label: 'Technical skills', value: '82%' }, { label: 'Communication', value: '76%' }], chartTitle: 'Practice by topic', bars: [{ name: 'Coding', value: 82 }, { name: 'Reasoning', value: 68 }, { name: 'Communication', value: 76 }], next: 'Review missed questions before starting another practice assessment.' },
  { title: 'Placement estimate', icon: Activity, heading: 'What shapes your estimate', metrics: [{ label: 'Sample CGPA', value: '8.2' }, { label: 'Projects', value: '3' }], chartTitle: 'Sample assessment inputs', bars: [{ name: 'Technical', value: 82 }, { name: 'Communication', value: 76 }, { name: 'Aptitude', value: 72 }], next: 'Add your academic profile and use your saved assessment scores to generate an estimate.' },
  { title: 'Preparation plan', icon: BookOpenCheck, heading: 'Your preparation plan', metrics: [{ label: 'Practice tasks', value: '5' }, { label: 'Tasks completed', value: '3' }], chartTitle: 'Practice progress', bars: [{ name: 'Coding', value: 80 }, { name: 'Interview', value: 60 }, { name: 'Aptitude', value: 40 }], next: 'Set aside time to practise interview responses using specific examples.' },
]

const tickerItems = ['Technical assessments', 'Communication practice', 'Placement estimates', 'Preparation plans']

export default function LandingPage() {
  const [selected, setSelected] = useState(0)
  const [tickerPaused, setTickerPaused] = useState(false)
  const view = views[selected]

  return (
    <main className="landing">
      <header className="landing-nav">
        <a className="brand landing-logo" href="#"><span className="brand-mark">P</span><span className="brand-name">placify<span>placement preparation</span></span></a>
        <nav aria-label="Landing page">
          <a href="#workspace-preview">Workspace preview</a>
          <a href="#sign-in">Sign in</a>
        </nav>
        <a className="button primary landing-cta" href="#register">Get started <ArrowRight size={15}/></a>
      </header>

      <section className="landing-hero">
        <SplitText tag="h1" text="Prepare for your next placement" textAlign="left" trigger="load" splitType="words" delay={75} duration={0.65} />
        <p>Take technical and communication assessments, see what shapes your placement estimate, and build a practice plan.</p>
        <div className="landing-actions">
          <a className="button primary landing-cta" href="#register">Create an account <ArrowRight size={17}/></a>
          <a className="button quiet landing-cta" href="#workspace-preview">Explore the workspace <ArrowDown size={17}/></a>
        </div>
        <div className="landing-ticker" data-paused={tickerPaused}>
          <div className="landing-ticker-window">
            <div className="landing-ticker-track">
              {[0, 1].map(copy => (
                <ul key={copy} className="landing-ticker-list" aria-hidden={copy === 1 ? true : undefined}>
                  {tickerItems.map(item => <li key={item}>{item}</li>)}
                </ul>
              ))}
            </div>
          </div>
          <button type="button" className="landing-ticker-control"
            aria-label={tickerPaused ? 'Play moving text' : 'Pause moving text'}
            onClick={() => setTickerPaused(paused => !paused)}>
            {tickerPaused ? <Play size={15} aria-hidden="true"/> : <Pause size={15} aria-hidden="true"/>}
          </button>
        </div>
      </section>

      <section className="landing-preview" id="workspace-preview" aria-label="Interactive workspace preview">
        <aside className="landing-preview-nav">
          <div className="landing-workbook"><LayoutDashboard size={20}/> Student workbook</div>
          <div role="group" aria-label="Preview views">
            {views.map(({ title, icon: Icon }, index) => (
              <button key={title} type="button" aria-pressed={selected === index} onClick={() => setSelected(index)}>
                <Icon size={17}/><span>{title}</span>
              </button>
            ))}
          </div>
        </aside>
        <div className="landing-preview-panel" aria-live="polite">
          <div className="landing-preview-heading"><h2>{view.heading}</h2><span>Sample data</span></div>
          <div className="landing-preview-content" key={selected}>
            <div className="landing-metrics">
              {view.metrics.map(metric => <div className="landing-metric metric-card" key={metric.label}><span>{metric.label}</span><strong>{metric.value}</strong></div>)}
            </div>
            <div className="landing-next panel"><CheckCircle2 size={20}/><h3>Suggested next step</h3><p>{view.next}</p></div>
            <div className="landing-sample-chart panel">
              <h3>{view.chartTitle}</h3>
              {view.bars.map(bar => <div className="landing-bar" key={bar.name}><span>{bar.name}</span><div className="landing-track"><span style={{ width: `${bar.value}%` }}/></div><strong>{bar.value}%</strong></div>)}
            </div>
          </div>
        </div>
      </section>
      <footer>Placify · Academic prototype</footer>
    </main>
  )
}
