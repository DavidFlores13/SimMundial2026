import React from 'react'

type Variant = 'primary' | 'secondary' | 'success' | 'warning' | 'danger'

type ButtonProps = React.ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: Variant
  block?: boolean
}

const variantClasses: Record<Variant, string> = {
  primary: 'bg-blue-600 hover:bg-blue-700 text-white shadow-blue-500/20',
  secondary: 'bg-slate-200 hover:bg-slate-300 text-slate-900 shadow-slate-900/10',
  success: 'bg-emerald-600 hover:bg-emerald-700 text-white shadow-emerald-500/20',
  warning: 'bg-amber-500 hover:bg-amber-600 text-slate-950 shadow-amber-500/20',
  danger: 'bg-rose-600 hover:bg-rose-700 text-white shadow-rose-500/20',
}

export default function Button({
  variant = 'primary',
  block = false,
  className = '',
  disabled,
  ...props
}: ButtonProps) {
  return (
    <button
      className={`inline-flex items-center justify-center gap-2 rounded-2xl px-4 py-2 text-sm font-semibold transition duration-200 ${variantClasses[variant]} ${block ? 'w-full' : ''} ${disabled ? 'opacity-60 cursor-not-allowed' : 'shadow-sm'} focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-400/40 ${className}`}
      disabled={disabled}
      {...props}
    />
  )
}
