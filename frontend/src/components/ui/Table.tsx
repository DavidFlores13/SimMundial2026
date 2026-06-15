import React from 'react'

type TableProps = {
  children: React.ReactNode
  className?: string
}

export default function Table({ children, className = '' }: TableProps) {
  return (
    <div className={`overflow-x-auto rounded-[1.75rem] border border-slate-200/80 bg-white/95 shadow-xl shadow-slate-950/10 ${className}`}>
      <table className="min-w-full divide-y divide-slate-200">{children}</table>
    </div>
  )
}
