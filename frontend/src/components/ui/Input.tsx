import React from 'react'

type InputProps = React.InputHTMLAttributes<HTMLInputElement> & {
  label?: string
  helpText?: string
  error?: string
}

export default function Input({ label, helpText, error, className = '', ...props }: InputProps) {
  return (
    <label className="flex flex-col gap-2 text-sm text-slate-700">
      {label && <span className="font-medium">{label}</span>}
      <input
        className={`rounded-xl border px-4 py-2 text-sm outline-none transition bg-slate-50 ${error ? 'border-rose-500 ring-1 ring-rose-500/20 bg-rose-50' : 'border-slate-300 focus:border-blue-500 focus:bg-white'} ${className}`}
        {...props}
      />
      {helpText && <span className="text-xs text-slate-500">{helpText}</span>}
      {error && <span className="text-xs text-rose-600">{error}</span>}
    </label>
  )
}
