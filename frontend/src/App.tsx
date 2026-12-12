import { supabase } from './supabase'
import TopicPractice from './TopicPractice'
import { topicPracticeItems } from './topicPracticeItems'
import ProgressTimeline from './ProgressTimeline'
import LandingPage from './LandingPage'
import SplitText from './components/SplitText'
import { lazy, Suspense, useEffect, useRef, useState, type FormEvent, type ReactNode } from 'react'
import { Activity, ArrowRight, BarChart3, BookOpenCheck, BriefcaseBusiness, Check, CheckCircle2, ChevronLeft, ChevronRight, CircleHelp, ClipboardCheck, FileChartColumn, Home, LogOut, Menu, Plus, ShieldCheck, Target, UserRound, X } from 'lucide-react'
import { api, ApiError, type AssessmentKind, type AssessmentResult, type CompanyInsights, type ModelMetrics, type PlanAction, type Prediction, type Profile, type Question, type SupportInsights, type User } from './api'

const CalibrationPlot = lazy(() => import('./CalibrationPlot'))
const WorkbookChart = lazy(() => import('./WorkbookChart'))

type Page = 'home' | 'plan' | 'predictor' | 'assessments' | 'skills' | 'companies' | 'support' | 'model'
const navItems: { id: Page; label: string; icon: typeof Home }[] = [
  { id: 'home', label: 'Home', icon: Home }, { id: 'plan', label: 'My preparation', icon: Target },
  { id: 'predictor', label: 'Placement estimate', icon: Activity }, { id: 'assessments', label: 'Assessments', icon: ClipboardCheck },
  { id: 'skills', label: 'Skills & resources', icon: BookOpenCheck }, { id: 'companies', label: 'Company insights', icon: BriefcaseBusiness },
  { id: 'support', label: 'Cohort support', icon: ShieldCheck }, { id: 'model', label: 'Model information', icon: FileChartColumn },
]
const defaultProfile: Profile = { department: '', gender: 'Female', degree: 'B.Tech', cgpa: 7.5, tenth: 80, twelfth: 78, backlogs: 0, internships: 1, projects: 2, certifications: 2, aptitude: 70, communication: 70, technical: 70, soft_skills: 7, skills: ['Python', 'SQL'] }

function message(error: unknown) { return error instanceof Error ? error.message : 'Something went wrong.' }
function useLoad<T>(loader: () => Promise<T>, deps: unknown[] = []) {
  const [data, setData] = useState<T | null>(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)
  useEffect(() => { let active = true; setLoading(true); loader().then(v => { if (active) { setData(v); setError('') } }).catch(e => { if (active) setError(message(e)) }).finally(() => { if (active) setLoading(false) }); return () => { active = false } }, deps)
  return { data, error, loading, setData, setError }
}

export default function App() {
  const [token, setToken] = useState(() => (!supabase && localStorage.getItem('placify_token')) || '')
  const [user, setUser] = useState<User | null>(null)
  const [ready, setReady] = useState(false)
  const [page, setPage] = useState<Page>('home')
  const [assessmentKind, setAssessmentKind] = useState<AssessmentKind>('technical')
  const [authError, setAuthError] = useState('')
  const [authRetry, setAuthRetry] = useState(0)
  const [mobileNav, setMobileNav] = useState(false)
  const menuButton = useRef<HTMLButtonElement>(null)
  const closeButton = useRef<HTMLButtonElement>(null)

  useEffect(() => {
    if (mobileNav) closeButton.current?.focus()
  }, [mobileNav])

  function closeNavigation() {
    setMobileNav(false)
    menuButton.current?.focus()
  }
  useEffect(() => {
    if (!supabase) return
    const { data } = supabase.auth.onAuthStateChange((_event, session) => {
      setToken(session?.access_token ?? '')
      if (!session) setUser(null)
    })
    return () => data.subscription.unsubscribe()
  }, [])
  useEffect(() => {
    if (!token) { setReady(true); return }
    let active = true
    api.me(token)
      .then(account => { if (active) { setUser(account); setAuthError('') } })
      .catch(error => {
        if (!active) return
        if (!(error instanceof ApiError) || error.status !== 401) {
          setAuthError(message(error))
          return
        }
        setAuthError('')
        if (!supabase) localStorage.removeItem('placify_token')
        setUser(null)
        setToken('')
      })
      .finally(() => { if (active) setReady(true) })
    return () => { active = false }
  }, [token, authRetry])
  function onAuth(nextToken: string, nextUser: User) { localStorage.setItem('placify_token', nextToken); setToken(nextToken); setUser(nextUser) }
  function openAssessment(kind: AssessmentKind) {
    setAssessmentKind(kind)
    setPage('assessments')
  }
  async function signOut() {
    if (supabase) {
      const { error } = await supabase.auth.signOut()
      if (error) return
    }
    localStorage.removeItem('placify_token')
    setToken('')
    setUser(null)
    setMobileNav(false)
    setPage('home')
  }
  if (!ready) return <div className="boot"><span className="brand-mark">P</span><span>Loading Placify</span></div>
  if (token && authError && !user) return <div className="boot"><ErrorState text={authError} retry={() => setAuthRetry(value => value + 1)}/></div>
  if (!token || !user) return <PublicPages onAuth={onAuth} />
  return <div className="app-shell">
    <aside id="student-navigation" onKeyDown={event => { if (mobileNav && event.key === 'Escape') closeNavigation() }} className={`sidebar ${mobileNav ? 'sidebar-open' : ''}`}>
      <div className="brand"><span className="brand-mark">P</span><span className="brand-name">placify<span>placement preparation</span></span><button className="icon-button mobile-close" ref={closeButton} aria-label="Close navigation" onClick={closeNavigation}><X size={18}/></button></div>
      <div className="nav-label">Student workspace</div>
      <nav aria-label="Student workspace">{navItems.map(item => { const Icon = item.icon; return <button key={item.id} aria-current={page === item.id ? 'page' : undefined} onClick={() => { setPage(item.id); if (mobileNav) closeNavigation() }} className={`nav-item ${page === item.id ? 'active' : ''}`}><Icon size={18}/><span>{item.label}</span>{item.id === 'plan' && <ChevronRight className="nav-chevron" size={15}/>}</button> })}</nav>
      <div className="sidebar-bottom"><div className="user-row"><div className="avatar">{user.name.slice(0,1).toUpperCase()}</div><div className="user-meta"><strong>{user.name}</strong><span>Student account</span></div><button className="icon-button" onClick={signOut} title="Sign out" aria-label="Sign out"><LogOut size={17}/></button></div></div>
    </aside>
    {mobileNav && <button className="nav-scrim" onClick={closeNavigation} tabIndex={-1} aria-label="Close navigation"/>}
    <main className="main-area"><header className="topbar"><button className="icon-button menu-button" ref={menuButton} aria-label="Open navigation" aria-expanded={mobileNav} aria-controls="student-navigation" onClick={() => setMobileNav(true)}><Menu size={20}/></button><div className="breadcrumbs">BMSIT <span>/</span> {navItems.find(i => i.id === page)?.label}</div><div className="topbar-right"><span className="prototype-pill"><span/>Academic prototype</span><div className="avatar avatar-small">{user.name.slice(0,1).toUpperCase()}</div></div></header>
      <div className="page-content"><Suspense fallback={<p role="status">Loading this page…</p>}>{page === 'home' && <HomePage token={token} userId={user.id} navigate={setPage} openAssessment={openAssessment}/ >}{page === 'plan' && <PlanPage token={token}/ >}{page === 'predictor' && <PredictorPage openAssessments={() => setPage('assessments')} token={token}/ >}{page === 'assessments' && <AssessmentsPage token={token} userId={user.id} initialKind={assessmentKind} openPlan={() => setPage('plan')} openPredictor={() => setPage('predictor')}/ >}{page === 'skills' && <SkillsPage/>}{page === 'companies' && <CompaniesPage/>}{page === 'support' && <SupportPage/>}{page === 'model' && <ModelPage/>}</Suspense></div>
    </main>
  </div>
}

function PublicPages({ onAuth }: { onAuth: (token: string, user: User) => void }) {
  const [route, setRoute] = useState(window.location.hash)
  useEffect(() => {
    const updateRoute = () => setRoute(window.location.hash)
    window.addEventListener('hashchange', updateRoute)
    return () => window.removeEventListener('hashchange', updateRoute)
  }, [])
  if (route !== '#sign-in' && route !== '#register') return <LandingPage />
  return <AuthScreen key={route} onAuth={onAuth} initialMode={route === '#sign-in' ? 'login' : 'register'} />
}

function AuthScreen({ onAuth, initialMode }: { onAuth: (token: string, user: User) => void; initialMode: 'login' | 'register' }) {
  const [mode, setMode] = useState<'login' | 'register'>(initialMode)
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [confirmation, setConfirmation] = useState('')
  async function submit(e: FormEvent) { e.preventDefault(); setBusy(true); setError(''); try {
    if (supabase) {
      setConfirmation('')
      const result = mode === 'register'
        ? await supabase.auth.signUp({ email, password, options: { data: { name } } })
        : await supabase.auth.signInWithPassword({ email, password })
      if (result.error) throw result.error
      if (!result.data.session) setConfirmation('Check your email to confirm your account, then sign in.')
      return
    }
    const result = mode === 'register' ? await api.register(name, email, password) : await api.login(email, password); onAuth(result.token, result.user) } catch (err) { setError(message(err)) } finally { setBusy(false) } }
  return <main className="auth-page"><a className="landing-back" href="#">← Back to Placify</a><div className="auth-left"><div className="brand"><span className="brand-mark">P</span><span className="brand-name">placify<span>placement preparation</span></span></div><div className="auth-copy"><div className="overline">BMSIT · Student workspace</div><SplitText text="Your placement workbook" className="auth-hero-title" tag="h1" textAlign="left" splitType="chars" delay={35} duration={0.8} trigger="load" effect="rise"/><p>Assess what you know, see what to practise, and keep your preparation moving.</p><div className="auth-points"><span><CheckCircle2 size={17}/> Practice assessments</span><span><CheckCircle2 size={17}/> Personal progress plan</span><span><CheckCircle2 size={17}/> Clear, honest estimates</span></div></div><div className="auth-foot">Academic prototype</div></div><div className="auth-right"><form className="auth-card" onSubmit={submit}><div className="eyebrow">{mode === 'register' ? 'Create account' : 'Sign in'}</div><h2>{mode === 'register' ? 'Create your account' : 'Sign in to Placify'}</h2><p className="muted">Your preparation progress is saved to your account.</p>{mode === 'register' && <label>Full name<input value={name} onChange={e => setName(e.target.value)} placeholder="e.g. Asha Kumar" autoComplete="name" required minLength={2}/></label>}<label>Email address<input type="email" value={email} onChange={e => setEmail(e.target.value)} placeholder="you@example.com" autoComplete="email" required/></label><label>Password<input type="password" value={password} onChange={e => setPassword(e.target.value)} placeholder="At least 8 characters" autoComplete={mode === 'register' ? 'new-password' : 'current-password'} required minLength={8}/></label>{error && <div className="error-box" role="alert">{error}</div>}<p role="status">{confirmation}</p><button className="button primary auth-submit" disabled={busy}>{busy ? 'Please wait…' : mode === 'register' ? 'Create account' : 'Sign in'}<ArrowRight size={17}/></button><p className="auth-switch">{mode === 'register' ? 'Already have an account?' : 'New to Placify?'} <button type="button" onClick={() => { setMode(mode === 'register' ? 'login' : 'register'); setError('') }}>{mode === 'register' ? 'Sign in' : 'Create account'}</button></p><div className="auth-disclaimer"><ShieldCheck size={16}/><span>Use an email you can access if confirmation is enabled. Use sample values for your placement profile.</span></div></form></div></main>
}

function PageTitle({ eyebrow, title, description, action }: { eyebrow?: string; title: string; description?: string; action?: ReactNode }) { return <div className="page-title-row"><div>{eyebrow && <div className="eyebrow">{eyebrow}</div>}<h1>{title}</h1>{description && <p>{description}</p>}</div>{action}</div> }
function ErrorState({ text, retry }: { text: string; retry?: () => void }) { return <div className="error-state"><CircleHelp size={22}/><div><strong>Could not load this section</strong><p>{text}</p>{retry && <button className="text-button" onClick={retry}>Try again</button>}</div></div> }
function MetricCard({ label, value, helper, icon: Icon }: { label: string; value: string; helper?: string; icon: typeof Activity }) { return <div className="metric-card"><div className="metric-top"><span>{label}</span><span className="metric-icon"><Icon size={17}/></span></div><strong>{value}</strong>{helper && <small>{helper}</small>}</div> }


const assessmentNames: Record<AssessmentKind, string> = {
  technical: 'technical assessment',
  communication: 'communication assessment',
}

function assessmentDraftKey(userId: number, kind: AssessmentKind) {
  return `placify:assessment:v2:${userId}:${kind}`
}

function readAssessmentDraft(userId: number, kind: AssessmentKind) {
  try {
    const draft = JSON.parse(localStorage.getItem(assessmentDraftKey(userId, kind)) ?? '{}')
    return draft?.answers as Record<number, number> | undefined
  } catch {
    return undefined
  }
}

function HomePage({ token, userId, navigate, openAssessment }: {
  token: string
  userId: number
  navigate: (page: Page) => void
  openAssessment: (kind: AssessmentKind) => void
}) {
  const overview = useLoad(() => api.overview())
  const [progressRetry, retryProgress] = useState(0)
  const progress = useLoad(() => api.progress(token), [token, progressRetry])
  const lastAttempt = progress.data?.attempts[0]
  const nextAction = progress.data?.actions.find(action => !action.completed)
  const kinds: AssessmentKind[] = ['technical', 'communication']
  const draftKind = kinds.find(kind => Object.keys(readAssessmentDraft(userId, kind) ?? {}).length > 0)
  const scores = progress.data?.assessment_scores
  const remainingKind = kinds.find(kind => scores?.[kind] == null) ?? 'technical'

  let next = {
    title: lastAttempt ? `Take the ${assessmentNames[remainingKind]}` : 'Start a practice assessment',
    description: lastAttempt ? 'Complete both assessments to unlock your placement estimate.' : 'Start with technical skills or choose communication practice.',
    label: 'Open assessment',
    run: () => openAssessment(remainingKind),
  }

  if (nextAction) {
    next = { title: 'Continue your preparation plan', description: nextAction.text, label: 'Open my plan', run: () => navigate('plan') }
  }
  if (scores?.technical != null && scores.communication != null) {
    next = { title: 'Your placement estimate is ready to explore', description: 'Use your completed assessments and academic profile to generate an estimate.', label: 'Open placement estimate', run: () => navigate('predictor') }
  }
  if (draftKind) {
    next = { title: `Resume your ${assessmentNames[draftKind]}`, description: 'Pick up with the answers you saved in this browser.', label: 'Resume assessment', run: () => openAssessment(draftKind) }
  }
  const pending = progress.data?.actions.filter(a => !a.completed).length || 0
  return <><PageTitle eyebrow="" title="Your placement workbook" description="A clear place to practise, track progress, and decide what to work on next."/>
    <section className="workbook-task grid gap-4 border-y py-6 sm:grid-cols-[1fr_auto] sm:items-center">
      {progress.loading && !draftKind ? <p role="status">Loading your next step…</p> :
        progress.error && !draftKind ? <ErrorState text={progress.error} retry={() => retryProgress(value => value + 1)} /> :
        <>
          <div>
            <h2>{next.title}</h2>
            <p className="m-0 text-sm text-stone-600">{next.description}</p>
          </div>
          <button className="button primary" onClick={next.run}>{next.label} <ArrowRight size={16}/></button>
        </>}
    </section>
    <div className="panel progress-panel"><div className="panel-heading"><div><h3>Your recent progress</h3><p>Saved to your account</p></div><ClipboardCheck size={18} className="subtle-icon"/></div>{progress.error ? <p className="muted">{progress.error}</p> : <div className="progress-summary"><div className="progress-stat"><span>Assessments completed</span><strong>{progress.data?.attempts.length || 0}</strong></div><div className="progress-stat"><span>Actions to work on</span><strong>{pending}</strong></div>{lastAttempt ? <div className="last-result"><span className="result-dot"/><div><b>{lastAttempt.kind === 'technical' ? 'Technical assessment' : 'Communication assessment'}</b><small>Latest score · {lastAttempt.percent}%</small></div></div> : <div className="empty-inline">Your first practice result will appear here.</div>}<button className="text-button" onClick={() => navigate('plan')}>View progress <ArrowRight size={15}/></button></div>}</div>
    {overview.error ? <ErrorState text={overview.error}/> : overview.data && <><div className="section-heading"><div><h2>Placement snapshot</h2><p>Illustrative summaries from 1,600 generated student records.</p></div><button className="text-button" onClick={() => navigate('model')}>About the data <ArrowRight size={15}/></button></div><div className="metrics-grid"><MetricCard label="Sample records" value={overview.data.records.toLocaleString()} helper="sample cohort" icon={UserRound}/><MetricCard label="Sample placement rate" value={`${overview.data.placement_rate}%`} helper="Illustrative only" icon={BarChart3}/><MetricCard label="Average sample package" value={`${overview.data.average_package.toFixed(2)} LPA`} helper="Sample packages" icon={BriefcaseBusiness}/></div><div><div className="panel chart-panel"><div className="panel-heading"><div><h3>Placement rate by department</h3><p>Sample record · share marked placed</p></div></div><WorkbookChart rows={overview.data.departments} labelKey="department" valueKey="rate"/></div><section className="panel mt-4"><h3>Placement rate by year</h3><p className="text-sm text-stone-600">sample cohort</p><WorkbookChart rows={overview.data.years} labelKey="year" valueKey="rate" valueLabel="Placement rate" trend/></section></div></>}
    <div className="section-heading section-spaced"><div><h2>Choose a next step</h2><p>Short, focused actions to move your preparation forward.</p></div></div><div className="action-grid"><button className="action-card" onClick={() => navigate('assessments')}><span className="action-icon"><ClipboardCheck size={18}/></span><div><strong>Practise your skills</strong><p>Check technical topics or interview scenarios.</p></div><ArrowRight size={17}/></button><button className="action-card" onClick={() => navigate('predictor')}><span className="action-icon"><Activity size={18}/></span><div><strong>Explore an estimate</strong><p>See an illustrative model output with context.</p></div><ArrowRight size={17}/></button><button className="action-card" onClick={() => navigate('skills')}><span className="action-icon"><BookOpenCheck size={18}/></span><div><strong>Explore skill coverage</strong><p>Review sample cohort skill summaries.</p></div><ArrowRight size={17}/></button></div>
  </>
}

function PlanPage({ token }: { token: string }) {
  const progress = useLoad(() => api.progress(token), [token])
  const [text, setText] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  async function add(e: FormEvent) { e.preventDefault(); if (!text.trim()) return; setBusy(true); setError(''); try { await api.addAction(token, text.trim()); setText(''); progress.setData(await api.progress(token)) } catch (e) { setError(message(e)) } finally { setBusy(false) } }
  async function toggle(action: PlanAction) { try { await api.updateAction(token, action.id, !action.completed); progress.setData(await api.progress(token)) } catch (e) { setError(message(e)) } }
  return <><PageTitle eyebrow="MY PREPARATION" title="My preparation plan" description="Choose small actions you can complete and return to."/><div className="plan-layout"><section className="panel plan-main"><div className="panel-heading"><div><h3>Your next actions</h3><p>Progress is saved to your account.</p></div><Target size={19} className="subtle-icon"/></div>{progress.error ? <ErrorState text={progress.error}/> : progress.loading ? <p className="muted">Loading your plan…</p> : progress.data?.actions.length ? <div className="action-list">{progress.data.actions.map(action => <label className={`plan-action ${action.completed ? 'completed' : ''}`} key={action.id}><input type="checkbox" checked={action.completed} onChange={() => toggle(action)}/><span>{action.text}</span>{action.completed && <CheckCircle2 size={17}/>}</label>)}</div> : <div className="empty-state"><div className="empty-icon"><Target/></div><strong>Your plan starts with one action</strong><p>Add a specific practice goal or save a suggestion from your estimate.</p></div>}<form className="add-action-form" onSubmit={add}><input value={text} onChange={e => setText(e.target.value)} placeholder="Add an action you want to work on" maxLength={300}/><button className="button primary" disabled={busy || !text.trim()}><Plus size={17}/> Add action</button></form>{error && <p className="form-error">{error}</p>}</section><section className="panel history-panel" aria-busy={progress.loading}>
      {progress.loading ? <p role="status">Loading your timeline...</p> :
        progress.data && <ProgressTimeline attempts={progress.data.attempts} actions={progress.data.actions} />}
    </section></div></>
}

function PredictorPage({ token, openAssessments }: { token: string; openAssessments: () => void }) {
  const meta = useLoad(() => api.meta())
  const progress = useLoad(() => api.progress(token), [token])
  const [profile, setProfile] = useState<Profile>(defaultProfile)
  const [result, setResult] = useState<Prediction | null>(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  useEffect(() => { if (meta.data?.branches.length) setProfile(p => ({ ...p, department: meta.data!.branches.includes(p.department) ? p.department : meta.data!.branches[0], gender: meta.data!.genders.includes(p.gender) ? p.gender : meta.data!.genders[0], degree: meta.data!.degrees.includes(p.degree) ? p.degree : meta.data!.degrees[0] })) }, [meta.data])
  useEffect(() => { if (progress.data?.profile) setProfile(p => { const saved = progress.data!.profile!; return { ...p, ...saved, department: meta.data?.branches.includes(saved.department) ? saved.department : p.department, gender: meta.data?.genders.includes(saved.gender) ? saved.gender : p.gender, degree: meta.data?.degrees.includes(saved.degree) ? saved.degree : p.degree, soft_skills: saved.soft_skills ?? p.soft_skills } }) }, [progress.data, meta.data])
  const set = <K extends keyof Profile>(key: K, value: Profile[K]) => setProfile(p => ({ ...p, [key]: value }))
  const scores = progress.data?.assessment_scores
  const readyToPredict = scores?.technical != null && scores.communication != null
  async function submit(e: FormEvent) {
    e.preventDefault()
    if (!readyToPredict) return
    const assessedProfile = { ...profile, technical: scores.technical!, communication: scores.communication! }
    setBusy(true)
    setResult(null)
    setError('')
    try { await api.saveProfile(token, assessedProfile); setResult(await api.predict(token, assessedProfile)) } catch (e) { setError(message(e)) } finally { setBusy(false) } }
  async function saveAction(text: string) { try { await api.addAction(token, text); setError('Added to your preparation plan.') } catch (e) { setError(message(e)) } }
  const fields: { key: 'cgpa' | 'tenth' | 'twelfth' | 'backlogs' | 'internships' | 'projects' | 'certifications' | 'aptitude' | 'communication' | 'technical' | 'soft_skills'; label: string; min: number; max: number; step?: number; suffix?: string }[] = [
    { key: 'cgpa', label: 'CGPA', min: 4.5, max: 9.8, step: .05 }, { key: 'tenth', label: '10th percentage', min: 45, max: 100, suffix: '%' }, { key: 'twelfth', label: '12th percentage', min: 45, max: 100, suffix: '%' }, { key: 'backlogs', label: 'Active backlogs', min: 0, max: 3 }, { key: 'internships', label: 'Internships', min: 0, max: 3 }, { key: 'projects', label: 'Projects', min: 1, max: 6 }, { key: 'certifications', label: 'Certifications', min: 0, max: 10 }, { key: 'aptitude', label: 'Aptitude score', min: 35, max: 100, suffix: '%' }, { key: 'communication', label: 'Communication practice score', min: 0, max: 100, suffix: '%' }, { key: 'technical', label: 'Coding skills practice score', min: 0, max: 100, suffix: '%' }, { key: 'soft_skills', label: 'Soft skills rating', min: 1, max: 10, suffix: '/10' },
  ]
  return <><PageTitle eyebrow="OPTIONAL · MODEL DEMONSTRATION" title="Explore a placement estimate" description="Adjust a sample profile to see what the demonstration model returns."/><form className="predictor-layout" onSubmit={submit}><div className="panel predictor-form"><div className="panel-heading"><div><h3>Profile details</h3><p>Values are saved to your account so you can return to them.</p></div><UserRound size={18} className="subtle-icon"/></div>{meta.error && <ErrorState text={meta.error}/>}<div className="form-grid"><label className="field-label">Gender<select value={profile.gender} onChange={e => set('gender', e.target.value)} required>{meta.data?.genders.map(value => <option key={value} value={value}>{value}</option>)}</select></label><label className="field-label">Degree<select value={profile.degree} onChange={e => set('degree', e.target.value)} required>{meta.data?.degrees.map(value => <option key={value} value={value}>{value}</option>)}</select></label><label className="field-label">Branch<select value={profile.department} onChange={e => set('department', e.target.value)} required>{meta.data?.branches.map(value => <option key={value} value={value}>{value}</option>)}</select></label></div><p className="muted small-copy">The classifier uses gender, degree, branch, CGPA, internships, projects, backlogs, aptitude, coding, communication, and soft skills. 10th/12th marks, certifications, and the skill checklist do not affect its placement score.</p><div className="form-grid">{fields.filter(f => f.key !== 'communication' && f.key !== 'technical').map(f => <label className="field-label" key={f.key}>{f.label}<span className="input-suffix"><input type="number" min={f.min} max={f.max} step={f.step || 1} value={profile[f.key]} onChange={e => set(f.key, Number(e.target.value))}/>{f.suffix && <small>{f.suffix}</small>}</span></label>)}</div><div className="assessment-inputs">
    <strong>Latest assessment scores</strong>
    <p>Technical: {scores?.technical == null ? 'Pending' : `${scores.technical}%`} · Communication: {scores?.communication == null ? 'Pending' : `${scores.communication}%`}</p>
    {!readyToPredict && <button type="button" className="text-button" onClick={openAssessments}>Open assessments <ArrowRight size={16}/></button>}
    {progress.error && <p role="alert">{progress.error}</p>}
  </div><fieldset className="skills-field"><legend>Skills you can demonstrate</legend><p>Select skills you have used in a project or practice.</p><div className="skill-options">{meta.data?.skills.map(skill => <label key={skill} className={`skill-option ${profile.skills.includes(skill) ? 'selected' : ''}`}><input type="checkbox" checked={profile.skills.includes(skill)} onChange={() => set('skills', profile.skills.includes(skill) ? profile.skills.filter(s => s !== skill) : [...profile.skills, skill])}/>{skill}</label>)}</div></fieldset>{error && <p className={error.startsWith('Added') ? 'success-message' : 'form-error'}>{error}</p>}<button className="button primary wide-button" disabled={busy || !profile.department || !readyToPredict}>{busy ? 'Generating estimate…' : 'Generate estimate'}<ArrowRight size={17}/></button></div><aside className="panel estimate-panel"><div className="panel-heading"><div><h3>Model estimate</h3><p>Displayed with its limitations.</p></div><Activity size={18} className="subtle-icon"/></div>{result ? <><div className="estimate-value"><span>Estimated placement probability</span><strong>{result.probability}<small>%</small></strong><div className="meter"><span style={{ width: `${result.probability}%` }}/></div><span className="readiness-label">{result.readiness}</span></div><div className="salary-result"><span>Sample package estimate</span><strong>{result.salary_lpa.toFixed(2)} <small>LPA</small></strong></div><details className="my-3 text-sm"><summary>Model and dataset</summary><p>{result.provenance.placement_model} · {result.provenance.placement_dataset} · {result.provenance.placement_version.slice(0, 12)}</p><p>{result.provenance.salary_model} · Sample salary records · {result.provenance.salary_version.slice(0, 12)}</p></details><section className="my-4 border-y border-stone-200 py-4"><h4>What shaped this estimate</h4><p className="text-xs text-stone-600">These factors pushed the model score up or down compared with its baseline. The values are SHAP contributions in log-odds.</p><ul className="m-0 grid list-none gap-2 p-0 text-sm">{result.factors.map(factor => <li className="flex justify-between gap-3" key={factor.feature}><span className="capitalize">{factor.feature}</span><strong>{factor.contribution > 0 ? 'Raised' : factor.contribution < 0 ? 'Lowered' : 'No change'} · {Math.abs(factor.contribution).toFixed(3)}</strong></li>)}</ul></section><div className="suggestions"><h4>Possible next steps</h4>{result.actions.map((action, i) => <div className="suggestion" key={action}><span>{i + 1}</span><p>{action}</p><button type="button" title="Add to preparation plan" aria-label={`Add ${action} to plan`} onClick={() => saveAction(action)}><Plus size={15}/></button></div>)}</div></> : <div className="empty-state estimate-empty"><strong>Your estimate will appear here</strong><p>This is a demo estimate. Use it as a practice prompt, not as a decision about your future.</p></div>}</aside></form></>
}

function AssessmentsPage({ token, userId, initialKind, openPlan, openPredictor }: { token: string; userId: number; initialKind: AssessmentKind; openPlan: () => void; openPredictor: () => void }) {
  const [kind, setKind] = useState<AssessmentKind>(initialKind)
  const [questions, setQuestions] = useState<Question[]>([])
  const [level, setLevel] = useState('')
  const [refresh, setRefresh] = useState(0)
  const [answers, setAnswers] = useState<Record<number, number>>({})
  const [current, setCurrent] = useState(0)
  const [result, setResult] = useState<AssessmentResult | null>(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [submissionError, setSubmissionError] = useState<{ detail: string; draftSaved: boolean } | null>(null)
  const [loading, setLoading] = useState(false)
  const draftKey = assessmentDraftKey(userId, kind)
  const [practiceTopic, setPracticeTopic] = useState('')
  const practiceTrigger = useRef<HTMLButtonElement | null>(null)
  const [saved, setSaved] = useState<string[]>([])
  const [saving, setSaving] = useState(false)
  useEffect(() => {
    let active = true
    setLoading(true)
    setQuestions([])
    setLevel('')
    api.assessment(token, kind).then(r => {
      if (active) {
        setQuestions(r.questions)
        setLevel(r.level)
      }
    }).catch(e => { if (active) setError(message(e)) })
      .finally(() => { if (active) setLoading(false) })
    return () => { active = false }
  }, [token, kind, refresh])
  useEffect(() => {
    setResult(null)
    setPracticeTopic('')
    setSaved([])
    setSubmissionError(null)
    setError('')
    setCurrent(0)
    setAnswers(readAssessmentDraft(userId, kind) ?? {})
  }, [userId, kind])
  const question = questions[current]

  function choose(id: number, option: number) {
    const next = { ...answers, [id]: option }
    setAnswers(next)
    setSubmissionError(null)
    try {
      localStorage.setItem(draftKey, JSON.stringify({ answers: next }))
      setError('')
    } catch {
      setError('This browser could not save your draft. Keep this page open to keep your answers.')
    }
  }

  async function submit() {
    if (busy || !questions.length) return
    const values = questions.map(q => answers[q.id])
    if (values.some(value => value === undefined)) {
      setError(`Answer all ${questions.length} questions before submitting.`)
      return
    }
    setBusy(true)
    setError('')
    setSubmissionError(null)
    let draftSaved = false
    try {
      const draft = JSON.parse(localStorage.getItem(draftKey) ?? '{}')
      const key = draft.submissionId ?? crypto.randomUUID()
      localStorage.setItem(draftKey, JSON.stringify({ answers, submissionId: key }))
      draftSaved = true
      const scored = await api.submitAssessment(token, kind, questions.map(q => q.id), values, key)
      setPracticeTopic('')
      setResult(scored)
      try {
        localStorage.removeItem(draftKey)
      } catch {
        // A browser storage failure does not undo the saved result.
      }
    } catch (e) {
      setSubmissionError({
        detail: draftSaved ? message(e) : 'The browser could not save your draft for a safe retry.',
        draftSaved,
      })
    } finally {
      setBusy(false)
    }
  }

  async function savePractice(task: string, topic: string) {
    if (!result || saving || saved.includes(task)) return
    setSaving(true)
    setError('')
    try {
      await api.addAction(token, task, { attempt_id: result.id, topic })
      setSaved(previous => [...previous, task])
    } catch (e) {
      setError(message(e))
    } finally {
      setSaving(false)
    }
  }

  const rankedTopics = Object.entries(result?.topic_scores ?? {})
    .sort(([, a], [, b]) => a.score / a.total - b.score / b.total || (b.total - b.score) - (a.total - a.score))
  const practice = rankedTopics
    .filter(([, score]) => score.score < score.total)
    .slice(0, 3)
    .map(([topic, score]) => ({
      topic,
      score,
      example: result?.review.find(item => item.topic === topic && !item.is_correct),
    }))
  const practiceItems = result && practiceTopic ? topicPracticeItems(result.review, questions, practiceTopic) : []
  const recoveryNotice = submissionError && (
    <section className="panel mb-4">
      <div role="alert">
        <h3>Couldn’t submit your assessment</h3>
        <p className="muted small-copy">{submissionError.detail}</p>
        <p className="small-copy">{submissionError.draftSaved
          ? 'Your answers are saved in this browser. You can retry without re-entering them.'
          : 'Your answers are still on this page. Keep it open and check that browser storage is available before retrying.'}</p>
      </div>
      <button type="button" className="button primary" disabled={busy} onClick={submit}>Retry submission</button>
    </section>
  )
  const answered = questions.filter(q => answers[q.id] !== undefined).length
  const scoreColor = result && result.percent >= 80 ? 'good' : result && result.percent >= 60 ? 'mid' : 'needs'
  return <><PageTitle eyebrow="PRACTICE & REVIEW" title="Assessments" description="Practice topics and workplace scenarios. Your results are saved to your account."/><div className="assessment-tabs"><button className={kind === 'technical' ? 'selected' : ''} disabled={busy || saving} onClick={() => setKind('technical')}><ClipboardCheck size={17}/> Technical skills <span>15 questions</span></button><button className={kind === 'communication' ? 'selected' : ''} disabled={busy || saving} onClick={() => setKind('communication')}><UserRound size={17}/> Communication <span>15 questions</span></button></div>{error && <div className="error-box inline-error" role="alert">{error}</div>}{recoveryNotice}{loading ? <div className="panel loading-panel">Loading assessment…</div> : result ? <div className="result-layout"><section className="panel result-summary"><div className={`score-circle ${scoreColor}`}><strong>{result.percent}<small>%</small></strong></div><div className="eyebrow">PRACTICE COMPLETE</div><h2>{result.score} of {result.total} correct</h2><p>Your result has been saved. Review each answer and use the topic breakdown to choose what to practise.</p><div className="topic-results">{rankedTopics.map(([topic, score]) => <div className="topic-result" key={topic}><span>{topic}</span><strong>{score.score}/{score.total}</strong></div>)}</div><button className="button primary" onClick={() => { localStorage.removeItem(draftKey); setResult(null); setAnswers({}); setCurrent(0); setRefresh(value => value + 1) }}>Try again <ArrowRight size={16}/></button></section><section className="panel review-panel"><div className="panel-heading"><div><h3>Answer review</h3><p>Correct answers are shown for practice.</p></div><CheckCircle2 size={18} className="subtle-icon"/></div>{practice.length > 0 && <section className="mb-4 border-y border-stone-200 py-4">
    {practiceTopic && practiceItems.length > 0 && <TopicPractice
      key={practiceTopic}
      topic={practiceTopic}
      items={practiceItems}
      onClose={() => { setPracticeTopic(''); practiceTrigger.current?.focus() }}
    />}
    <h4>Topics to practise first</h4>
    <p className="muted small-copy">These topics had the lowest share of correct answers in this attempt.</p>
    <ul className="grid list-none gap-3 p-0">
      {practice.map(({ topic, score, example }) => {
        const question = example?.question.trim()
        const prompt = question && question.length > 180 ? `${question.slice(0, 177)}…` : question
        const task = prompt
          ? `Practise ${topic}: rework “${prompt}” without notes, then explain your answer.`.slice(0, 300)
          : `Practise ${topic}: retry the missed questions and explain why each correct answer works.`.slice(0, 300)
        const isSaved = saved.includes(task)
        return <li key={topic} className="grid gap-2 rounded-lg bg-[var(--surface-subtle)] p-3">
          <div className="flex flex-wrap items-baseline justify-between gap-2">
            <strong>{topic}</strong>
            <span className="muted text-xs">{score.score} of {score.total} correct</span>
          </div>
          <p className="m-0 text-sm">{task}</p>
          <div className="flex flex-wrap gap-2">
            {example && questions.some(question => question.id === example.id) &&
              <button type="button" className="button primary" aria-label={`Practise this topic: ${topic}`} onClick={event => {
                practiceTrigger.current = event.currentTarget
                setPracticeTopic(topic)
              }}>Practise this topic</button>}
          <button className="button quiet justify-self-start" disabled={saving || isSaved} onClick={() => savePractice(task, topic)}>{isSaved ? 'Saved to plan' : 'Add to my plan'}</button>
          </div>
        </li>
      })}
    </ul>
    <p role="status">{saved.length > 0 && `${saved.length} practice actions saved`}</p>
    {saved.length > 0 && <button className="text-button" onClick={openPlan}>Open my preparation plan</button>}
  </section>}
  {practice.length === 0 && <p className="muted small-copy">You answered every topic correctly in this attempt.</p>}
  <button className="button quiet mb-4" onClick={openPredictor}>Open placement estimate <ArrowRight size={16}/></button>
  <div className="review-list" hidden={Boolean(practiceTopic)}>{result.review.map(item => <div className={`review-item ${item.is_correct ? 'correct' : 'incorrect'}`} key={item.id}><div className="review-status">{item.is_correct ? <Check size={15}/> : <X size={15}/>}</div><div><span className="topic-label">{item.topic}</span><p>{item.question}</p><small>{item.is_correct ? 'Correct' : `Your answer: ${questions.find(q => q.id === item.id)?.options[item.selected]}`} · Answer: {questions.find(q => q.id === item.id)?.options[item.correct]}</small>{item.explanation && <p className="mt-2 text-sm text-stone-600">{item.explanation}</p>}</div></div>)}</div></section></div> : question ? <div className="assessment-layout"><div className="panel question-panel"><div className="question-top"><div><span className="eyebrow">{kind === 'technical' ? 'TECHNICAL SKILLS' : 'WORKPLACE SCENARIOS'}</span><h2>{kind === 'technical' ? 'Technical assessment' : 'Communication assessment'}</h2></div><span className="question-count">{current + 1} <span>of</span> {questions.length}</span></div><div className="mb-5 flex flex-wrap items-center justify-between gap-2 text-xs text-stone-600"><span>Level adapts to your latest result</span><span className="rounded-full bg-emerald-50 px-2.5 py-1 font-semibold capitalize text-emerald-800">{level}</span></div><div className="progress-track"><span style={{ width: `${answered / questions.length * 100}%` }}/></div><div className="question-topic">{question.topic}</div><h3 className="question-text">{question.question}</h3><fieldset className="answer-options"><legend>Choose one answer</legend>{question.options.map((option, i) => <label className={`answer-option ${answers[question.id] === i ? 'chosen' : ''}`} key={option}><input type="radio" name={`q-${question.id}`} checked={answers[question.id] === i} onChange={() => choose(question.id, i)}/><span className="option-letter">{String.fromCharCode(65 + i)}</span><span>{option}</span>{answers[question.id] === i && <Check size={17}/>}</label>)}</fieldset><div className="question-controls"><button className="button quiet" onClick={() => setCurrent(c => Math.max(0, c - 1))} disabled={current === 0}><ChevronLeft size={17}/> Previous</button>{current < questions.length - 1 ? <button className="button primary" onClick={() => setCurrent(c => c + 1)}>Next question <ChevronRight size={17}/></button> : <button className="button primary" onClick={submit} disabled={busy}>{busy ? 'Saving result…' : 'Submit assessment'} <ArrowRight size={16}/></button>}</div></div><aside className="panel question-aside"><div className="panel-heading"><div><h3>Your progress</h3><p>Draft answers stay in this browser.</p></div><Activity size={18} className="subtle-icon"/></div><div className="progress-big"><strong>{answered}</strong><span>of {questions.length} answered</span></div><div className="question-grid">{questions.map((q, i) => <button className={`${answers[q.id] !== undefined ? 'answered' : ''} ${i === current ? 'current' : ''}`} key={q.id} onClick={() => setCurrent(i)} aria-label={`Go to question ${i + 1}`} title={`Question ${i + 1}: ${q.difficulty}`}>{i + 1}</button>)}</div><div className="question-legend"><span><i className="legend-current"/> Current</span><span><i className="legend-answered"/> Answered</span></div></aside></div> : <div className="panel loading-panel">No questions available.</div>}</>
}

function SkillsPage() {
  const meta = useLoad(() => api.meta())
  const [department, setDepartment] = useState('')
  const skills = useLoad(() => api.skillInsights(department), [department])
  return <><PageTitle eyebrow="SKILLS & RESOURCES" title="Explore skill coverage" description="Review the skills represented in the generated cohort and find a practice direction."/><div className="panel skills-panel"><div className="panel-heading"><div><h3>Cohort skill coverage</h3><p>Share of sample records with each skill marked.</p></div><label className="compact-select">Department<select value={department} onChange={e => setDepartment(e.target.value)}><option value="">All departments</option>{meta.data?.departments.map(d => <option key={d}>{d}</option>)}</select></label></div>{skills.error ? <ErrorState text={skills.error}/> : skills.data && <WorkbookChart rows={skills.data.skills} labelKey="skill" valueKey="coverage"/>}</div><div className="section-heading section-spaced"><div><h2>Suggested practice directions</h2><p>Examples to help you turn a skill into evidence.</p></div></div><div className="resource-grid">{[['Programming', 'Practise problem solving and build a small application.'], ['Data and SQL', 'Explore a dataset, write joins, and explain your analysis.'], ['Machine learning', 'Train and evaluate a small model with a documented experiment.'], ['Cloud and deployment', 'Deploy a project and document how it is structured.']].map(([title, copy]) => <article className="resource-card" key={title}><span className="resource-icon"><BookOpenCheck size={18}/></span><h3>{title}</h3><p>{copy}</p><span className="resource-label">Practice idea</span></article>)}</div></>
}

function CompaniesPage() {
  const data = useLoad<CompanyInsights>(() => api.companies())
  const [metric, setMetric] = useState<'hires' | 'average_package' | 'highest_package'>('hires')
  const labels = { hires: 'Sample hires', average_package: 'Average package', highest_package: 'Highest sample package' }
  return <><PageTitle eyebrow="COMPANY INSIGHTS" title="Explore sample hiring summaries" description="Company names and figures here come from generated example records."/><div className="panel table-panel"><div className="panel-heading"><div><h3>Illustrative company summary</h3><p>Aggregated from the sample data.</p></div><BriefcaseBusiness size={18} className="subtle-icon"/></div>{data.error ? <ErrorState text={data.error}/> : data.data && <>
    <section className="mb-4 border-b border-stone-200 pb-4">
      <label className="compact-select mb-3">Compare
        <select value={metric} onChange={event => setMetric(event.target.value as keyof typeof labels)}>
          {Object.entries(labels).map(([key, label]) => <option key={key} value={key}>{label}</option>)}
        </select>
      </label>
      <WorkbookChart rows={data.data.companies} labelKey="company" valueKey={metric} valueLabel={labels[metric]} unit={metric === 'hires' ? '' : ' LPA'}/>
    </section>
    <div className="table-wrap"><table><thead><tr><th>Company</th><th>Sample hires</th><th>Average package</th><th>Highest sample package</th></tr></thead><tbody>{data.data.companies.map(c => <tr key={c.company}><td><strong>{c.company}</strong><small>Sample record</small></td><td>{c.hires}</td><td>{c.average_package.toFixed(2)} LPA</td><td>{c.highest_package.toFixed(2)} LPA</td></tr>)}</tbody></table></div></>}</div></>
}

function SupportPage() {
  const [threshold, setThreshold] = useState(3)
  const data = useLoad<SupportInsights>(() => api.support(threshold), [threshold])
  return <><PageTitle eyebrow="COHORT SUPPORT" title="Support indicators" description="An aggregate demonstration of how simple rules can highlight areas for further review."/><div className="support-layout"><div className="panel support-control"><div className="panel-heading"><div><h3>Rule threshold</h3><p>Count of example support flags in a record.</p></div><ShieldCheck size={18} className="subtle-icon"/></div><label className="range-label">Minimum flags <strong>{threshold} of 7</strong><input type="range" min="1" max="7" value={threshold} onChange={e => setThreshold(Number(e.target.value))}/></label><p className="muted small-copy">The rule checks academic, practice, project, internship, and backlog indicators. It does not determine who should receive or lose an opportunity.</p></div>{data.data && <div className="panel support-result"><span className="eyebrow">Sample cohort summary</span><strong>{data.data.share}%</strong><span>of example records meet the selected threshold</span><div className="support-count">{data.data.records.toLocaleString()} sample records</div></div>}</div></>
}

function ModelPage() {
  const data = useLoad<ModelMetrics>(() => api.metrics())
  return <><PageTitle eyebrow="MODEL INFORMATION" title="Model information" description="Review the supplied placement classifier and the separate sample salary estimate."/>{data.error ? <ErrorState text={data.error}/> : data.data && <><div className="metrics-grid model-metrics"><MetricCard label="Training records" value={data.data.records.toLocaleString()} helper="Supplied training dataset" icon={UserRound}/><MetricCard label="Test accuracy" value={`${(data.data.accuracy * 100).toFixed(1)}%`} helper="Held-out test.csv" icon={BarChart3}/><MetricCard label="Test ROC–AUC" value={data.data.roc_auc.toFixed(3)} helper="Held-out test.csv" icon={Activity}/><MetricCard label="Sample salary MAE" value={`${data.data.salary_mae_lpa.toFixed(2)} LPA`} helper="Separate sample cohort" icon={BriefcaseBusiness}/></div><div className="model-info-grid"><div className="panel"><div className="panel-heading"><div><h3>How to read these numbers</h3><p>Metrics come from the supplied train and test files. The files do not identify student batches, so these results do not measure performance on a later batch.</p></div><CircleHelp size={18} className="subtle-icon"/></div><ul className="plain-list"><li><strong>Accuracy</strong> — share of correct classifications on the held-out test file.</li><li><strong>Balanced accuracy</strong> — average recall across placed and not-placed records.</li><li><strong>ROC–AUC</strong> — how well the model ranks records in the held-out dataset.</li><li><strong>Salary MAE</strong> — a separate salary model trained on the project’s sample cohort.</li></ul></div><div className="panel"><div className="panel-heading"><div><h3>Test confusion matrix</h3><p>Actual rows · predicted columns</p></div></div><div className="confusion-matrix"><div/><div className="cm-label">Not placed</div><div className="cm-label">Placed</div><div className="cm-label">Not placed</div><div className="cm-cell">{data.data.confusion_matrix[0][0]}</div><div className="cm-cell">{data.data.confusion_matrix[0][1]}</div><div className="cm-label">Placed</div><div className="cm-cell">{data.data.confusion_matrix[1][0]}</div><div className="cm-cell">{data.data.confusion_matrix[1][1]}</div></div></div></div>{data.data.validation_roc_auc && <section className="panel mt-4"><h3>Training holdout ROC–AUC</h3><p className="text-sm text-stone-600">Measured on a stratified 20% holdout from train.csv.</p><dl className="m-0 grid gap-2">{Object.entries(data.data.validation_roc_auc).map(([name, auc]) => <div className="flex justify-between" key={name}><dt>{name}</dt><dd className="m-0">{auc.toFixed(3)}</dd></div>)}</dl></section>}{data.data.model_comparison && <section className="panel mt-4">
      <h3>Placement model comparison</h3>
      <p className="small-copy muted">Both models use the same training and test files. Error counts use a 50% cutoff. Higher ROC–AUC and lower Brier scores are better.</p>
      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead><tr><th scope="col">Model</th><th scope="col">ROC–AUC</th><th scope="col">Brier score</th><th scope="col">False positives</th><th scope="col">False negatives</th><th scope="col">Error rate</th></tr></thead>
          <tbody>{Object.entries(data.data.model_comparison).map(([name, metric]) => (
            <tr key={name}>
              <th scope="row">{name}</th>
              <td>{metric.roc_auc.toFixed(3)}</td>
              <td>{metric.calibration.brier.toFixed(3)}</td>
              <td>{metric.false_positives}</td>
              <td>{metric.false_negatives}</td>
              <td>{(metric.error_rate * 100).toFixed(2)}%</td>
            </tr>
          ))}</tbody>
        </table>
      </div>
    </section>}{data.data.calibration && <CalibrationPlot report={data.data.calibration}/>}<p className="footnote">Placement classifier: XGBoost with engineered academic strength, experience, skill power, and risk features. The salary estimator remains a separate Ridge model trained on sample data. </p></>}</>
}
