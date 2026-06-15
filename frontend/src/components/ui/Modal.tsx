import React from 'react'
import Button from './Button'

type ModalProps = {
  title: string
  isOpen: boolean
  onClose: () => void
  footer?: React.ReactNode
  children: React.ReactNode
}

export default function Modal({ title, isOpen, onClose, footer, children }: ModalProps) {
  if (!isOpen) return null

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4">
      <div className="w-full max-w-2xl overflow-hidden rounded-3xl bg-white shadow-2xl">
        <div className="flex items-center justify-between border-b border-slate-200 px-6 py-4">
          <h2 className="text-lg font-semibold text-slate-900">{title}</h2>
          <Button variant="secondary" onClick={onClose} className="px-3 py-1">Cerrar</Button>
        </div>
        <div className="space-y-4 px-6 py-5">{children}</div>
        {footer && <div className="border-t border-slate-200 px-6 py-4">{footer}</div>}
      </div>
    </div>
  )
}
