import { useState } from 'react'
import { useApi } from '../hooks'
import { Badge, Loading, Modal } from './ui'

export default function ExamQuestions({ questions, manual }) {
  const [selected, setSelected] = useState(null)
  return <>
    <table className="tbl compact exam-questions">
      <thead><tr><th>#</th><th>{manual ? 'Câu / ý chấm điểm' : 'Câu hỏi'}</th><th>CLO</th><th>Điểm</th></tr></thead>
      <tbody>{questions.map(q => <tr key={q.question_id} className={q.is_cancelled ? 'cancel' : ''}>
        <td>{q.order_index}</td>
        <td><button type="button" className="exam-question-link" onClick={() => setSelected(q)}>{q.content}</button></td>
        <td>{q.clos}</td><td>{q.points}</td>
      </tr>)}</tbody>
    </table>
    {selected && <QuestionPreview key={selected.question_id} question={selected} onClose={() => setSelected(null)} />}
  </>
}

function QuestionPreview({ question, onClose }) {
  const detail = useApi(`/api/questions/${question.question_id}`)
  const q = detail.data
  return <Modal title={`Câu ${question.order_index}`} onClose={onClose}>
    <p className="exam-question-content">{question.content}</p>
    {question.is_cancelled && <p className="muted small">Câu đã hủy{q?.cancel_reason && ` · ${q.cancel_reason}`}</p>}
    {!q ? <Loading {...detail} /> : q.options.length ? <ul className="exam-question-options">
      {q.options.map(option => <li key={option.id} className={option.is_correct ? 'correct' : ''}>
        <strong>{option.label}.</strong>
        <div className="exam-question-content">{option.content}
          {option.is_correct && <Badge tone="green">Đáp án đúng</Badge>}
        </div>
      </li>)}
    </ul> : <p className="muted small">Câu này không có phương án trắc nghiệm.</p>}
  </Modal>
}
