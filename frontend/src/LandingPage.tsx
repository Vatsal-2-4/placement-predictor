import { useState } from 'react'
import SplitText from './components/SplitText'
import './landing.css'

const steps = [
  { title: 'Assess your skills', detail: 'Take the technical and communication assessments and review the questions you missed.' },
  { title: 'Explore an estimate', detail: 'Add your CGPA, projects, internships, and academic profile. Your latest assessment scores are included automatically.' },
  { title: 'Plan your practice', detail: 'Save the recommended activities and track your progress in your placement workbook.' },
]

export default function LandingPage() {
  const [step, setStep] = useState(0)
  return (
    <main className="landing">
      <header className="landing-nav">
        <div className="brand"><span className="brand-mark">P</span><span className="brand-name">placify</span></div>
        <a href="#sign-in" className="button quiet">Sign in</a>
      </header>
      <section className="landing-hero">
        <div>
          <SplitText tag="h1" textAlign="left" text="Prepare for your next placement." trigger="load" splitType="words" delay={85} duration={0.65} />
          <p>Assess your skills, see what shapes your placement estimate, and make a plan for what to practise next.</p>
          <a href="#register" className="button primary">Create an account</a>
        </div>
        <section className="landing-preview" aria-label="Explore the student workflow">
          <div className="landing-choices" role="group" aria-label="Preparation steps">
            {steps.map(({ title }, index) => <button key={title} type="button" aria-pressed={step === index} onClick={() => setStep(index)}>{title}</button>)}
          </div>
          <div className="landing-step" key={step} aria-live="polite">
            <h2>{steps[step].title}</h2>
            <p>{steps[step].detail}</p>
          </div>
        </section>
      </section>
      <footer>Placify · Academic prototype</footer>
    </main>
  )
}
