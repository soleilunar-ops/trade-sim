'use client'

import { useState, useCallback } from 'react'
import { useFormStore } from '@/stores/formStore'

/* ---------- types ---------- */

interface ReportSection {
  key: string
  label: string
  type: 'text' | 'textarea' | 'readonly'
  defaultValue?: string
}

interface ReportPanelProps {
  panelConfig: Record<string, any>
}

/* ---------- default template ---------- */

const DEFAULT_SECTIONS: ReportSection[] = [
  { key: 'recipient', label: '수신', type: 'text', defaultValue: '' },
  { key: 'sender', label: '발신', type: 'text', defaultValue: '' },
  { key: 'subject', label: '제목', type: 'text', defaultValue: '' },
  { key: 'purpose', label: '목적', type: 'textarea', defaultValue: '' },
  { key: 'content', label: '내용', type: 'textarea', defaultValue: '' },
  { key: 'conclusion', label: '결론/건의사항', type: 'textarea', defaultValue: '' },
]

/* ---------- component ---------- */

export default function ReportPanel({ panelConfig }: ReportPanelProps) {
  const reportTitle = (panelConfig?.title as string) || '보고서'
  const sections = (panelConfig?.sections as ReportSection[]) || DEFAULT_SECTIONS
  const headerInfo = panelConfig?.header_info as Record<string, string> | undefined

  const setFormData = useFormStore((s) => s.setFormData)
  const formData = useFormStore((s) => s.formData)

  const [values, setValues] = useState<Record<string, string>>(() => {
    const init: Record<string, string> = {}
    for (const s of sections) {
      init[s.key] = s.defaultValue || ''
    }
    return init
  })

  const handleChange = useCallback(
    (key: string, value: string) => {
      const next = { ...values, [key]: value }
      setValues(next)
      setFormData({ ...formData, report_data: next })
    },
    [values, formData, setFormData],
  )

  return (
    <div className="flex flex-col h-full">
      {/* report header */}
      <div className="border-b border-gray-300 px-4 py-3 bg-gray-50">
        <h3 className="text-center text-sm font-bold text-gray-800">{reportTitle}</h3>
        {headerInfo && (
          <div className="mt-2 space-y-0.5">
            {Object.entries(headerInfo).map(([k, v]) => (
              <div key={k} className="flex text-xs">
                <span className="w-16 text-gray-500 font-medium">{k}</span>
                <span className="text-gray-700">{v}</span>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* sections */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {sections.map((section) => (
          <div key={section.key}>
            <label className="block text-xs font-semibold text-gray-600 mb-1 border-b border-gray-200 pb-0.5">
              {section.label}
            </label>
            {section.type === 'readonly' ? (
              <div className="text-sm text-gray-700 bg-gray-50 rounded px-3 py-2">
                {values[section.key] || '-'}
              </div>
            ) : section.type === 'textarea' ? (
              <textarea
                value={values[section.key] || ''}
                onChange={(e) => handleChange(section.key, e.target.value)}
                rows={4}
                className="w-full rounded border border-gray-300 px-3 py-2 text-sm outline-none resize-y focus:border-blue-400 focus:ring-2 focus:ring-blue-100"
              />
            ) : (
              <input
                type="text"
                value={values[section.key] || ''}
                onChange={(e) => handleChange(section.key, e.target.value)}
                className="w-full rounded border border-gray-300 px-3 py-2 text-sm outline-none focus:border-blue-400 focus:ring-2 focus:ring-blue-100"
              />
            )}
          </div>
        ))}
      </div>
    </div>
  )
}
