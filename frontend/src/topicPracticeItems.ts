import type { AssessmentResult, Question } from './api'

export type PracticeItem = AssessmentResult['review'][number] & { options: string[] }

export function topicPracticeItems(review: AssessmentResult['review'], questions: Question[], topic: string): PracticeItem[] {
  return review
    .filter(item => item.topic === topic)
    .sort((a, b) => Number(a.is_correct) - Number(b.is_correct))
    .flatMap(item => {
      const question = questions.find(question => question.id === item.id)
      return question ? [{ ...item, options: question.options }] : []
    })
    .slice(0, 3)
}
