import assert from 'node:assert/strict'
import test from 'node:test'
import { topicPracticeItems } from '../src/topicPracticeItems.ts'
import { progressEvents } from '../src/progressEvents.ts'

test('topic practice starts with missed questions and caps the round at three', () => {
  const review = [
    { id: 1, topic: 'Python', is_correct: true },
    { id: 2, topic: 'SQL', is_correct: false },
    { id: 3, topic: 'Python', is_correct: false },
    { id: 4, topic: 'Python', is_correct: false },
    { id: 5, topic: 'Python', is_correct: true },
    { id: 6, topic: 'Python', is_correct: false },
  ]
  const questions = [1, 2, 3, 4, 5].map(id => ({ id, options: ['A', 'B'] }))
  assert.deepEqual(topicPracticeItems(review, questions, 'Python').map(item => item.id), [3, 4, 1])
  assert.deepEqual(topicPracticeItems(review, questions, 'Networks'), [])
  assert.deepEqual(review.map(item => item.id), [1, 2, 3, 4, 5, 6])
})

test('timeline filters by topic, sorts by time, and preserves undated legacy completions', () => {
  const attempts = [{ id: 8, difficulty: 'foundation', created_at: '2026-01-01', topic_scores: { Python: { score: 0, total: 1 } } }]
  const actions = [
    { id: 1, topic: 'Python', attempt_id: 8, completed: true, completed_at: '2026-01-02' },
    { id: 2, topic: 'SQL', completed: true, completed_at: '2026-01-03' },
    { id: 3, completed: true },
    { id: 4, topic: 'Python', completed: false },
  ]
  const filtered = progressEvents(attempts, actions, 'Python')
  assert.deepEqual(filtered.map(event => event.type), ['practice', 'assessment'])
  assert.equal(filtered[0].action.attempt_id, filtered[1].attempt.id)
  assert.equal(filtered[1].attempt.difficulty, 'foundation')
  assert.deepEqual(progressEvents(attempts, actions).map(event => event.date), ['2026-01-03', '2026-01-02', '2026-01-01', ''])
})
