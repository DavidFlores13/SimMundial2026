import React from 'react'

type CardProps = {
  title?: string
  children: React.ReactNode
  className?: string
}

export default function Card({ title, children, className = '' }: CardProps) {
  return (
    <div className={`glass-card rounded-[2rem] p-6 ${className}`}>
      {title && (
        <div className="mb-5 flex items-center gap-3">
          <span className="inline-flex h-3 w-3 rounded-full bg-emerald-400 shadow-[0_0_20px_rgba(52,211,153,0.35)]" />
          <h3 className="text-lg font-semibold text-slate-950">{title}</h3>
        </div>
      )}
      {children}
    </div>
  )
}
