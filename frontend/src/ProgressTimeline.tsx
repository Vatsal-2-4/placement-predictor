import { useState } from 'react'
import { progressEvents } from './progressEvents'
import type { Attempt, PlanAction } from './api'

const dateLabel = new Intl.DateTimeFormat(undefined, { dateStyle: 'medium' })

export default function ProgressTimeline({ attempts, actions }: { attempts: Attempt[]; actions: PlanAction[] }) {
  const [topic, setTopic] = useState('')
  const topics = [...new Set([
    ...attempts.flatMap(attempt => Object.keys(attempt.topic_scores)),
    ...actions.flatMap(action => action.topic ? [action.topic] : []),
  ])].sort((a, b) => a.localeCompare(b))
  const selected = topics.includes(topic) ? topic : ''
  const events = progressEvents(attempts, actions, selected)

  return <>
    <div className="panel-heading flex-wrap">
      <div>
        <h3>Progress by topic</h3>
        <p>Recent assessments and completed practice. Difficulty can change between attempts.</p>
      </div>
      {topics.length > 0 && <label className="compact-select">Topic
        <select value={selected} onChange={event => setTopic(event.target.value)}>
          <option value="">All topics</option>
          {topics.map(name => <option key={name}>{name}</option>)}
        </select>
      </label>}
    </div>
    {events.length ? <ol className="m-0 list-none border-l border-[var(--border)] pl-4">
      {events.map(event => {
        const date = event.date ? <time dateTime={event.date}>{dateLabel.format(new Date(event.date))}</time> : 'Completion date unavailable'
        if (event.type === 'practice') {
          const { action } = event
          return <li key={`task-${action.id}`} className="border-b border-[var(--border)] py-3 text-sm">
            <strong>Practice completed{action.topic && ` · ${action.topic}`}</strong>
            <p className="m-0">{action.text}</p>
            <small className="muted">{date}</small>
          </li>
        }
        const { attempt } = event
        const scores = Object.entries(attempt.topic_scores)
          .filter(([name]) => !selected || name === selected)
          .sort(([, a], [, b]) => a.score / a.total - b.score / b.total)
        const linked = actions.filter(action => action.attempt_id === attempt.id && (!selected || action.topic === selected))
        return <li key={`attempt-${attempt.id}`} className="border-b border-[var(--border)] py-3 text-sm">
          <div className="flex flex-wrap justify-between gap-2">
            <strong>{attempt.kind === 'technical' ? 'Technical assessment' : 'Communication assessment'}</strong>
            <strong>{attempt.percent}%</strong>
          </div>
          <small className="muted">{date} · {attempt.difficulty ? `Difficulty: ${attempt.difficulty}` : 'Difficulty unavailable'}</small>
          {scores.length > 0 && <details className="mt-2" open={Boolean(selected)}>
            <summary>Topic scores · lowest first</summary>
            <dl className="mt-2 grid gap-1">
              {scores.map(([name, score]) => <div className="flex justify-between gap-2" key={name}>
                <dt>{name}</dt><dd>{score.score}/{score.total} correct</dd>
              </div>)}
            </dl>
          </details>}
          {linked.length > 0 && <ul className="mt-2 list-none p-0 text-xs">
            {linked.map(action => <li key={action.id}>{action.topic} practice · {action.completed ? 'Completed' : 'In plan'}</li>)}
          </ul>}
        </li>
      })}
    </ol> : <p className="muted">No assessments or completed tasks to show yet.</p>}
  </>
}
