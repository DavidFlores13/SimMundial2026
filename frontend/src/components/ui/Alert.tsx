import React from 'react'

type AlertProps = {
  variant?: 'info' | 'success' | 'warning' | 'error'
  title?: string
  children: React.ReactNode
}

const variantClasses: Record<NonNullable<AlertProps['variant']>, string> = {
  info: 'bg-sky-50 border-sky-200 text-sky-800',
  success: 'bg-emerald-50 border-emerald-200 text-emerald-800',
  warning: 'bg-amber-50 border-amber-200 text-amber-900',
  error: 'bg-rose-50 border-rose-200 text-rose-900',
}

export default function Alert({ variant = 'info', title, children }: AlertProps) {
  return (
    <div className={`rounded-2xl border px-4 py-4 ${variantClasses[variant]}`}>
      {title && <div className="mb-2 text-sm font-semibold">{title}</div>}
      <div className="text-sm leading-6">{children}</div>
    </div>
  )
}
