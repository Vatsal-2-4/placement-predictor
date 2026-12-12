import type { Attempt, PlanAction } from './api'

export function progressEvents(attempts: Attempt[], actions: PlanAction[], topic = '') {
  const completed = actions.filter(action => action.completed)
  const selected = topic
  return [
    ...attempts.filter(attempt => !selected || selected in attempt.topic_scores).map(attempt => ({
      type: 'assessment' as const, date: attempt.created_at, attempt,
    })),
    ...completed.filter(action => !selected || action.topic === selected).map(action => ({
      type: 'practice' as const, date: action.completed_at ?? '', action,
    })),
  ].sort((a, b) => (b.date ? Date.parse(b.date) : 0) - (a.date ? Date.parse(a.date) : 0))

}
