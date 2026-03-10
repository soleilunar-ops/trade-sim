'use client'

import { useState, useEffect, useCallback } from 'react'
import { useTaskStore } from '@/stores/taskStore'

/* ---------- types ---------- */

interface EventItem {
  id: string
  type: 'warning' | 'info' | 'urgent'
  title: string
  detail: string
  timestamp?: string
}

interface EventBarProps {
  panelConfig: Record<string, any>
}

/* ---------- component ---------- */

export default function EventBar({ panelConfig }: EventBarProps) {
  const activeScenario = useTaskStore((s) => s.activeScenario)

  // gather events from scenario or panelConfig
  const configEvents = (panelConfig?.events as EventItem[]) || []
  const scenarioEvents: EventItem[] = (() => {
    const ev = activeScenario?.events
    if (!ev) return []
    if (Array.isArray(ev)) {
      return ev
        .filter((e: any) => e.type === 'alert' || e.type === 'warning' || e.type === 'info' || e.type === 'urgent')
        .map((e: any, i: number) => ({
          id: e.trigger || `ev-${i}`,
          type: (e.type === 'alert' ? 'warning' : e.type) as EventItem['type'],
          title: e.text || e.title || '',
          detail: e.detail || e.text || '',
        }))
    }
    return []
  })()

  const allEvents = configEvents.length > 0 ? configEvents : scenarioEvents

  const [visibleToasts, setVisibleToasts] = useState<Set<string>>(new Set())
  const [dismissedToasts, setDismissedToasts] = useState<Set<string>>(new Set())
  const [modalEvent, setModalEvent] = useState<EventItem | null>(null)

  // auto-show events as toasts
  useEffect(() => {
    if (allEvents.length === 0) return

    const timers: ReturnType<typeof setTimeout>[] = []
    allEvents.forEach((ev, i) => {
      const timer = setTimeout(() => {
        setVisibleToasts((prev) => new Set([...Array.from(prev), ev.id]))
        // auto-dismiss after 5s
        const dismissTimer = setTimeout(() => {
          setVisibleToasts((prev) => {
            const next = new Set(prev)
            next.delete(ev.id)
            return next
          })
          setDismissedToasts((prev) => new Set([...Array.from(prev), ev.id]))
        }, 5000)
        timers.push(dismissTimer)
      }, i * 2000) // stagger
      timers.push(timer)
    })

    return () => timers.forEach(clearTimeout)
  }, [allEvents])

  const handleDismiss = useCallback((id: string) => {
    setVisibleToasts((prev) => {
      const next = new Set(prev)
      next.delete(id)
      return next
    })
    setDismissedToasts((prev) => new Set([...Array.from(prev), id]))
  }, [])

  const handleClick = useCallback((ev: EventItem) => {
    setModalEvent(ev)
    handleDismiss(ev.id)
  }, [handleDismiss])

  const getTypeStyle = (type: EventItem['type']) => {
    switch (type) {
      case 'urgent': return 'bg-red-50 border-red-300 text-red-700'
      case 'warning': return 'bg-amber-50 border-amber-300 text-amber-700'
      default: return 'bg-blue-50 border-blue-300 text-blue-700'
    }
  }

  const getTypeIcon = (type: EventItem['type']) => {
    switch (type) {
      case 'urgent': return '!'
      case 'warning': return '\u26A0'
      default: return 'i'
    }
  }

  const activeToasts = allEvents.filter((e) => visibleToasts.has(e.id))

  if (allEvents.length === 0) {
    return null // no events, render nothing
  }

  return (
    <>
      {/* toast bar */}
      <div className="space-y-1.5">
        {activeToasts.map((ev) => (
          <div
            key={ev.id}
            onClick={() => handleClick(ev)}
            className={`flex items-center gap-2 rounded-lg border px-3 py-2 cursor-pointer transition-all animate-slide-in ${getTypeStyle(ev.type)}`}
          >
            <span className="w-5 h-5 rounded-full bg-white/50 flex items-center justify-center text-xs font-bold flex-shrink-0">
              {getTypeIcon(ev.type)}
            </span>
            <span className="text-sm flex-1 truncate">{ev.title}</span>
            <button
              type="button"
              onClick={(e) => { e.stopPropagation(); handleDismiss(ev.id) }}
              className="text-xs opacity-60 hover:opacity-100"
            >
              &times;
            </button>
          </div>
        ))}

        {/* dismissed events summary */}
        {dismissedToasts.size > 0 && activeToasts.length === 0 && (
          <div className="flex items-center gap-2 text-xs text-gray-400 px-2">
            <span>{dismissedToasts.size}개 이벤트 발생</span>
            <button
              type="button"
              onClick={() => {
                setDismissedToasts(new Set())
                setVisibleToasts(new Set(allEvents.map((e) => e.id)))
              }}
              className="text-blue-500 hover:underline"
            >
              다시 보기
            </button>
          </div>
        )}
      </div>

      {/* modal */}
      {modalEvent && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40" onClick={() => setModalEvent(null)}>
          <div
            className="bg-white rounded-xl shadow-xl max-w-md w-full mx-4 overflow-hidden"
            onClick={(e) => e.stopPropagation()}
          >
            <div className={`px-4 py-3 ${getTypeStyle(modalEvent.type)} border-b`}>
              <div className="flex items-center gap-2">
                <span className="font-bold">{getTypeIcon(modalEvent.type)}</span>
                <span className="font-semibold text-sm">{modalEvent.title}</span>
              </div>
            </div>
            <div className="px-4 py-4">
              <p className="text-sm text-gray-700 whitespace-pre-wrap">{modalEvent.detail}</p>
            </div>
            <div className="px-4 py-3 border-t border-gray-100 flex justify-end">
              <button
                type="button"
                onClick={() => setModalEvent(null)}
                className="px-4 py-1.5 text-sm rounded bg-gray-100 hover:bg-gray-200 transition-colors"
              >
                확인
              </button>
            </div>
          </div>
        </div>
      )}

      <style jsx>{`
        @keyframes slideIn {
          from { transform: translateY(-10px); opacity: 0; }
          to { transform: translateY(0); opacity: 1; }
        }
        .animate-slide-in {
          animation: slideIn 0.3s ease-out;
        }
      `}</style>
    </>
  )
}
