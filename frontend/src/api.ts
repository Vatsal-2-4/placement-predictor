import type { CalibrationReport } from './CalibrationPlot'
const API_URL = import.meta.env.VITE_API_URL || (import.meta.env.DEV ? '/api' : 'http://localhost:8000/api')

export class ApiError extends Error {
  status: number
  constructor(message: string, status: number) {
    super(message)
    this.status = status
  }
}

export async function request<T>(path: string, token?: string, options: RequestInit = {}): Promise<T> {
  const headers = new Headers(options.headers)
  headers.set('Content-Type', 'application/json')
  if (token) headers.set('Authorization', `Bearer ${token}`)
  let response: Response
  try {
    response = await fetch(`${API_URL}${path}`, { ...options, headers })
  } catch {
    throw new ApiError('Cannot reach the Placify API. Check that the backend is running.', 0)
  }
  const body = await response.json().catch(() => ({}))
  if (!response.ok) {
    const detail = body.detail
    throw new ApiError(typeof detail === 'string' ? detail : 'Something went wrong. Please try again.', response.status)
  }
  return body as T
}

export const api = {
  login: (email: string, password: string) => request<AuthResponse>('/auth/login', undefined, { method: 'POST', body: JSON.stringify({ email, password }) }),
  register: (name: string, email: string, password: string) => request<AuthResponse>('/auth/register', undefined, { method: 'POST', body: JSON.stringify({ name, email, password }) }),
  me: (token: string) => request<User>('/auth/me', token),
  meta: () => request<Meta>('/meta'),
  overview: () => request<Overview>('/overview'),
  progress: (token: string) => request<Progress>('/progress', token),
  saveProfile: (token: string, profile: Profile) => request<{ profile: Profile }>('/profile', token, { method: 'PUT', body: JSON.stringify(profile) }),
  predict: (token: string, profile: Profile) => request<Prediction>('/predict', token, { method: 'POST', body: JSON.stringify(profile) }),
  assessment: (token: string, kind: AssessmentKind) => request<{ kind: AssessmentKind; level: AssessmentLevel; questions: Question[] }>(`/assessments/${kind}`, token),
  submitAssessment: (token: string, kind: AssessmentKind, question_ids: number[], answers: number[], submission_id: string) => request<AssessmentResult>(`/assessments/${kind}/submit`, token, { method: 'POST', body: JSON.stringify({ question_ids, answers, submission_id }) }),
  skillInsights: (department: string) => request<SkillInsights>(`/insights/skills${department ? `?department=${encodeURIComponent(department)}` : ''}`),
  companies: () => request<CompanyInsights>('/insights/companies'),
  support: (threshold: number) => request<SupportInsights>(`/insights/support?threshold=${threshold}`),
  metrics: () => request<ModelMetrics>('/model-metrics'),
  addAction: (token: string, text: string, source?: { attempt_id: number; topic: string }) => request<PlanAction>('/plan/actions', token, { method: 'POST', body: JSON.stringify({ text, ...source }) }),
  updateAction: (token: string, id: number, completed: boolean) => request<PlanAction>(`/plan/actions/${id}`, token, { method: 'PATCH', body: JSON.stringify({ completed }) }),
}

export interface User { id: number; email: string; name: string }
export interface AuthResponse { token: string; user: User }
export interface Meta { departments: string[]; branches: string[]; genders: string[]; degrees: string[]; skills: string[]; notice: string }
export interface Overview { records: number; placement_rate: number; average_package: number; highest_package: number; departments: { department: string; rate: number }[]; years: { year: number; rate: number }[]; synthetic: boolean }
export interface Profile { department: string; gender: string; degree: string; cgpa: number; tenth: number; twelfth: number; backlogs: number; internships: number; projects: number; certifications: number; aptitude: number; communication: number; technical: number; soft_skills: number; skills: string[] }
export interface Prediction { provenance: { placement_model: string; placement_dataset: string; placement_version: string; salary_model: string; salary_dataset: string; salary_version: string }; factors: { feature: string; contribution: number }[]; probability: number; salary_lpa: number; readiness: string; actions: string[]; notice: string }
export type AssessmentKind = 'technical' | 'communication'
export type AssessmentLevel = 'foundation' | 'developing' | 'advanced'
export interface Question { id: number; topic: string; question: string; options: string[]; difficulty: AssessmentLevel }
export interface AssessmentResult { id: number; kind: AssessmentKind; score: number; total: number; percent: number; topic_scores: Record<string, { score: number; total: number }>; review: { id: number; topic: string; question: string; selected: number; correct: number; is_correct: boolean; explanation?: string }[] }
export interface Attempt { difficulty?: string | null; id: number; kind: AssessmentKind; score: number; total: number; percent: number; topic_scores: Record<string, { score: number; total: number }>; created_at: string }
export interface PlanAction { topic?: string | null; attempt_id?: number | null; completed_at?: string | null; id: number; text: string; completed: boolean }
export interface Progress { assessment_scores: Record<AssessmentKind, number | null>; profile: Profile | null; attempts: Attempt[]; actions: PlanAction[] }
export interface SkillInsights { department: string; skills: { skill: string; coverage: number }[]; synthetic: boolean }
export interface CompanyInsights { companies: { company: string; hires: number; average_package: number; highest_package: number }[]; synthetic: boolean }
export interface SupportInsights { threshold: number; records: number; share: number; notice: string }
export interface ModelComparison {
  roc_auc: number
  calibration: CalibrationReport
  false_positives: number
  false_negatives: number
  error_rate: number
}

export interface ModelMetrics { model_comparison?: Record<string, ModelComparison>; calibration?: CalibrationReport; placement_model?: string; validation_roc_auc?: Record<string, number>; dataset_type: string; records: number; accuracy: number; balanced_accuracy: number; precision: number; recall: number; f1: number; roc_auc: number; confusion_matrix: number[][]; salary_mae_lpa: number; salary_r2: number }
