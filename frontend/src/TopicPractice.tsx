import { useEffect, useRef, useState } from 'react'
import type { PracticeItem } from './topicPracticeItems'

export default function TopicPractice({ topic, items, onClose }: {
  topic: string
  items: PracticeItem[]
  onClose: () => void
}) {
  const heading = useRef<HTMLHeadingElement>(null)
  const [index, setIndex] = useState(0)
  const [selected, setSelected] = useState<number | null>(null)
  const [checked, setChecked] = useState(false)
  const [correct, setCorrect] = useState(0)
  const item = items[index]

  useEffect(() => { heading.current?.focus() }, [index])

  return <section className="panel mb-4" aria-labelledby="topic-practice-title">
    <h3 id="topic-practice-title" tabIndex={-1} ref={heading}>Practise {topic}</h3>
    <p className="muted small-copy">Review questions from this attempt. Practice scores are separate from your saved assessment results.</p>
    {item ? <>
      <p className="small-copy">Question {index + 1} of {items.length}</p>
      <fieldset className="answer-options" disabled={checked}>
        <legend>{item.question}</legend>
        {item.options.map((option, optionIndex) => <label className="answer-option" key={optionIndex}>
          <input type="radio" name="topic-answer" checked={selected === optionIndex} onChange={() => setSelected(optionIndex)} />
          <span className="option-letter">{String.fromCharCode(65 + optionIndex)}</span>
          <span>{option}</span>
        </label>)}
      </fieldset>
      {checked && <div role="status" className="mt-3 text-sm">
        <strong>{selected === item.correct ? 'Correct' : `Correct answer: ${item.options[item.correct]}`}</strong>
        {item.explanation && <p>{item.explanation}</p>}
      </div>}
      <div className="question-controls">
        <button type="button" className="button quiet" onClick={onClose}>Back to results</button>
        {checked ? <button type="button" className="button primary" onClick={() => {
          setSelected(null)
          setChecked(false)
          setIndex(index + 1)
        }}>{index + 1 === items.length ? 'Finish practice' : 'Next practice question'}</button> :
          <button type="button" className="button primary" disabled={selected === null} onClick={() => {
            setChecked(true)
            if (selected === item.correct) setCorrect(correct + 1)
          }}>Check answer</button>}
      </div>
    </> : <>
      <p role="status">Practice complete · {correct} of {items.length} correct</p>
      <button type="button" className="button quiet" onClick={onClose}>Back to results</button>
    </>}
  </section>
}
