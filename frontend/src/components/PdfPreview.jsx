import { useEffect, useRef, useState } from 'react'
import { api } from '../api'
import { Loading, Modal } from './ui'

export function PrintExam({ exam, label = 'In đề', children }) {
  const [open, setOpen] = useState(false)
  const canPrint = exam.questions.some(q => !q.is_cancelled)
  const close = () => setOpen(false)
  return <>
    <button className="btn" disabled={!canPrint} onClick={() => setOpen(true)}>{label}</button>
    {open && <PdfPreview title="Xem trước đề thi" url={'/api/exams/' + exam.id + '/print.pdf'}
      fileName={'De_' + exam.id + '.pdf'} onClose={close}>{children?.(close)}</PdfPreview>}
  </>
}

export function PdfPreview({ title, url, fileName, onClose, children }) {
  const [file, setFile] = useState(null)
  const [error, setError] = useState('')
  const ref = useRef(null)
  useEffect(() => {
    let disposed = false
    let src
    api.blob(url, fileName).then(({ blob, name }) => {
      if (disposed) return
      src = URL.createObjectURL(blob)
      setFile({ src, name })
    }).catch(e => { if (!disposed) setError(e.message) })
    return () => {
      disposed = true
      if (src) URL.revokeObjectURL(src)
    }
  }, [url, fileName])
  const print = () => {
    try {
      ref.current.contentWindow.focus()
      ref.current.contentWindow.print()
    } catch {
      window.open(file.src, '_blank', 'noopener')
    }
  }
  return <Modal title={title} onClose={onClose} wide>
    {children}
    {error ? <p className="err">{error}</p> : !file ? <Loading loading /> : <>
      <iframe ref={ref} title={title} src={file.src} style={{ width: '100%', height: '70vh', border: '1px solid var(--line)', borderRadius: 8 }} />
      <div className="row gap mt">
        <span className="grow" />
        <a className="btn" href={file.src} download={file.name}>Tải PDF</a>
        <button className="btn primary" onClick={print}>In</button>
      </div>
    </>}
  </Modal>
}
