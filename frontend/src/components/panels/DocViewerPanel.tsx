'use client'

import { useState, useEffect, useRef, useMemo } from 'react'
import { FieldMapping, ReferenceDoc } from '@/types/task'
import { useFormStore } from '@/stores/formStore'

interface DocViewerPanelProps {
  documents: ReferenceDoc[]
  fieldMappings: FieldMapping[]
}

const HIGHLIGHT_COLORS: Record<string, string> = {
  yellow: 'bg-yellow-200',
  green: 'bg-green-200',
  blue: 'bg-blue-200',
  pink: 'bg-pink-200',
  orange: 'bg-orange-200',
}

export default function DocViewerPanel({ documents, fieldMappings }: DocViewerPanelProps) {
  const currentFieldKey = useFormStore((s) => s.currentFieldKey)
  const [activeTab, setActiveTab] = useState(0)
  const highlightRef = useRef<HTMLTableRowElement>(null)

  // currentFieldKey → 매핑된 source_doc, source_field, highlight_color
  const activeMapping = useMemo(() => {
    if (!currentFieldKey) return null
    return fieldMappings.find((m) => m.field_key === currentFieldKey) || null
  }, [currentFieldKey, fieldMappings])

  // 매핑된 문서 탭으로 자동 전환
  useEffect(() => {
    if (!activeMapping) return
    const idx = documents.findIndex((d) => d.doc_type === activeMapping.source_doc)
    if (idx >= 0) setActiveTab(idx)
  }, [activeMapping, documents])

  // 하이라이트 요소로 스크롤
  useEffect(() => {
    if (highlightRef.current) {
      highlightRef.current.scrollIntoView({ behavior: 'smooth', block: 'center' })
    }
  }, [activeMapping])

  if (documents.length === 0) {
    return (
      <div className="flex items-center justify-center h-48 text-gray-400 text-sm">
        참조문서가 없습니다
      </div>
    )
  }

  const currentDoc = documents[activeTab]

  return (
    <div className="flex flex-col h-full">
      {/* 탭 헤더 */}
      <div className="flex border-b border-gray-200 bg-gray-50 shrink-0">
        {documents.map((doc, i) => (
          <button
            key={doc.doc_type}
            onClick={() => setActiveTab(i)}
            className={`px-4 py-2 text-sm font-medium transition-colors
              ${i === activeTab
                ? 'border-b-2 border-blue-500 text-blue-600 bg-white'
                : 'text-gray-500 hover:text-gray-700 hover:bg-gray-100'
              }`}
          >
            {doc.title}
          </button>
        ))}
      </div>

      {/* 문서 본문 */}
      <div className="flex-1 overflow-y-auto p-4">
        <table className="w-full text-sm">
          <tbody>
            {Object.entries(currentDoc.data).map(([key, value]) => {
              const isHighlighted =
                activeMapping &&
                activeMapping.source_doc === currentDoc.doc_type &&
                activeMapping.source_field === key
              const colorClass = isHighlighted
                ? HIGHLIGHT_COLORS[activeMapping!.highlight_color] || HIGHLIGHT_COLORS.yellow
                : ''

              return (
                <tr
                  key={key}
                  ref={isHighlighted ? highlightRef : undefined}
                  className={`border-b border-gray-100 transition-colors duration-300 ${colorClass}`}
                >
                  <td className="py-2 px-3 font-medium text-gray-600 w-1/3 align-top whitespace-nowrap">
                    {key}
                  </td>
                  <td className="py-2 px-3 text-gray-800">
                    {typeof value === 'object' ? JSON.stringify(value, null, 2) : String(value ?? '')}
                  </td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>

      {/* 하단 상태 표시 */}
      {activeMapping && (
        <div className="shrink-0 px-4 py-2 bg-blue-50 border-t border-blue-100 text-xs text-blue-600">
          <span className="font-medium">{activeMapping.field_key}</span>
          {' → '}
          <span>{activeMapping.source_doc}.{activeMapping.source_field}</span>
        </div>
      )}
    </div>
  )
}
