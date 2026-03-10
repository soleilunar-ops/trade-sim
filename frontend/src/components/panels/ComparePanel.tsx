'use client'

import { useState, useCallback, useMemo } from 'react'
import { useFormStore } from '@/stores/formStore'
import { useGuideStore } from '@/stores/guideStore'

/* ---------- types ---------- */

interface DocField {
  key: string
  label: string
  value: string
}

interface DocSide {
  title: string
  fields: DocField[]
}

interface FieldMark {
  field: string
  status: 'normal' | 'error'
  reason?: string
}

interface ComparePanelProps {
  panelConfig: Record<string, any>
}

/* ---------- component ---------- */

export default function ComparePanel({ panelConfig }: ComparePanelProps) {
  const leftDoc = (panelConfig?.left_doc ?? { title: '', fields: [] }) as DocSide
  const rightDoc = (panelConfig?.right_doc ?? { title: '', fields: [] }) as DocSide
  const errorCountHint = panelConfig?.error_count_hint as number | undefined

  const setFormData = useFormStore((s) => s.setFormData)
  const formData = useFormStore((s) => s.formData)

  const guideLevels = useGuideStore((s) => s.guideLevels)
  const guideEnabled = useGuideStore((s) => s.guideEnabled)

  // effective guide level: min of all levels, default 3
  const effectiveLevel = useMemo(() => {
    const vals = Object.values(guideLevels)
    return vals.length > 0 ? Math.min(...vals) : 3
  }, [guideLevels])

  const showHint = guideEnabled && effectiveLevel <= 2 && errorCountHint != null

  // marks state: field key → FieldMark
  const [marks, setMarks] = useState<Record<string, FieldMark>>({})

  const rightKeys = useMemo(() => rightDoc.fields.map((f) => f.key), [rightDoc.fields])

  const checkedCount = Object.keys(marks).length
  const totalCount = rightKeys.length

  // sync to formStore
  const syncToFormStore = useCallback(
    (nextMarks: Record<string, FieldMark>) => {
      const markedErrors: FieldMark[] = []
      const unmarkedFields: string[] = []

      for (const key of rightKeys) {
        const m = nextMarks[key]
        if (m) {
          markedErrors.push(m)
        } else {
          unmarkedFields.push(key)
        }
      }
      setFormData({ ...formData, marked_errors: markedErrors, unmarked_fields: unmarkedFields })
    },
    [rightKeys, formData, setFormData],
  )

  const handleToggle = useCallback(
    (fieldKey: string) => {
      setMarks((prev) => {
        const existing = prev[fieldKey]
        let next: Record<string, FieldMark>

        if (!existing) {
          // unchecked → normal
          next = { ...prev, [fieldKey]: { field: fieldKey, status: 'normal' } }
        } else if (existing.status === 'normal') {
          // normal → error
          next = { ...prev, [fieldKey]: { field: fieldKey, status: 'error', reason: '' } }
        } else {
          // error → unchecked (remove)
          const { [fieldKey]: _, ...rest } = prev
          next = rest
        }

        // schedule sync outside setState
        setTimeout(() => syncToFormStore(next), 0)
        return next
      })
    },
    [syncToFormStore],
  )

  const handleReasonChange = useCallback(
    (fieldKey: string, reason: string) => {
      setMarks((prev) => {
        const next = {
          ...prev,
          [fieldKey]: { ...prev[fieldKey], reason },
        }
        setTimeout(() => syncToFormStore(next), 0)
        return next
      })
    },
    [syncToFormStore],
  )

  // build left lookup for pairing
  const leftMap = useMemo(() => {
    const m: Record<string, DocField> = {}
    for (const f of leftDoc.fields) m[f.key] = f
    return m
  }, [leftDoc.fields])

  if (rightDoc.fields.length === 0) {
    return (
      <div className="flex items-center justify-center h-48 text-gray-400 text-sm">
        대조할 필드가 없습니다
      </div>
    )
  }

  return (
    <div className="space-y-3">
      {/* hint banner */}
      {showHint && (
        <div className="rounded-lg bg-amber-50 border border-amber-200 px-4 py-2 text-sm text-amber-700">
          이 문서에는 오류가 <strong>{errorCountHint}개</strong> 있습니다.
        </div>
      )}

      {/* progress */}
      <div className="flex items-center justify-between text-sm text-gray-500 px-1">
        <span>
          {checkedCount}/{totalCount} 필드 확인됨
        </span>
        <span className="text-xs">
          클릭: 미확인 &rarr; 정상 &rarr; 오류 &rarr; 미확인
        </span>
      </div>

      {/* progress bar */}
      <div className="h-1.5 bg-gray-200 rounded-full overflow-hidden">
        <div
          className="h-full bg-blue-500 transition-all duration-300"
          style={{ width: totalCount > 0 ? `${(checkedCount / totalCount) * 100}%` : '0%' }}
        />
      </div>

      {/* header row */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-2 px-1">
        <div className="text-sm font-semibold text-gray-700">{leftDoc.title || '원본 문서'}</div>
        <div className="text-sm font-semibold text-gray-700">{rightDoc.title || '대조 문서'}</div>
      </div>

      {/* field rows */}
      <div className="space-y-1">
        {rightDoc.fields.map((rf) => {
          const lf = leftMap[rf.key]
          const mark = marks[rf.key]
          const status = mark?.status

          return (
            <div key={rf.key} className="space-y-0">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                {/* left (read-only) */}
                <div className="rounded border border-gray-200 bg-gray-50 px-3 py-2">
                  <div className="text-xs text-gray-400 mb-0.5">{lf?.label ?? rf.label}</div>
                  <div className="text-sm text-gray-800">{lf?.value ?? '-'}</div>
                </div>

                {/* right (clickable) */}
                <button
                  type="button"
                  onClick={() => handleToggle(rf.key)}
                  className={`rounded border px-3 py-2 text-left transition-colors cursor-pointer ${
                    status === 'normal'
                      ? 'border-green-300 bg-green-50'
                      : status === 'error'
                        ? 'border-red-300 bg-red-50'
                        : 'border-gray-200 bg-white hover:bg-gray-50'
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <div>
                      <div className="text-xs text-gray-400 mb-0.5">{rf.label}</div>
                      <div className="text-sm text-gray-800">{rf.value}</div>
                    </div>
                    <div className="ml-2 flex-shrink-0">
                      {status === 'normal' && (
                        <span className="inline-flex items-center justify-center w-6 h-6 rounded-full bg-green-100 text-green-600 text-xs font-bold">
                          &#10003;
                        </span>
                      )}
                      {status === 'error' && (
                        <span className="inline-flex items-center justify-center w-6 h-6 rounded-full bg-red-100 text-red-600 text-xs font-bold">
                          &#10007;
                        </span>
                      )}
                      {!status && (
                        <span className="inline-flex items-center justify-center w-6 h-6 rounded-full bg-gray-100 text-gray-400 text-xs">
                          ?
                        </span>
                      )}
                    </div>
                  </div>
                </button>
              </div>

              {/* error reason input */}
              {status === 'error' && (
                <div className="md:ml-[calc(50%+0.25rem)] mt-1 mb-1">
                  <input
                    type="text"
                    placeholder="오류 사유를 입력하세요"
                    value={mark?.reason ?? ''}
                    onChange={(e) => handleReasonChange(rf.key, e.target.value)}
                    onClick={(e) => e.stopPropagation()}
                    className="w-full rounded border border-red-200 bg-white px-3 py-1.5 text-sm outline-none focus:border-red-400 focus:ring-2 focus:ring-red-100"
                  />
                </div>
              )}
            </div>
          )
        })}
      </div>
    </div>
  )
}
