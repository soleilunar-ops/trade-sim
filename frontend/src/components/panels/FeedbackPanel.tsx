'use client'

import { useState } from 'react'
import { FeedbackData, FieldResult } from '@/types/submit'

interface FeedbackPanelProps {
  feedback: FeedbackData | null
  onRetry?: () => void
}

const GRADE_STYLES: Record<string, string> = {
  A: 'bg-green-100 text-green-700 border-green-300',
  B: 'bg-blue-100 text-blue-700 border-blue-300',
  C: 'bg-yellow-100 text-yellow-700 border-yellow-300',
  D: 'bg-red-100 text-red-700 border-red-300',
}

const STATUS_ICON: Record<string, string> = {
  correct: '\u2705',
  minor_error: '\u26A0\uFE0F',
  major_error: '\u274C',
}

function DetailModal({
  results,
  onClose,
}: {
  results: FieldResult[]
  onClose: () => void
}) {
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40">
      <div className="bg-white rounded-lg shadow-xl w-full max-w-lg max-h-[80vh] flex flex-col">
        <div className="flex items-center justify-between px-4 py-3 border-b">
          <h3 className="font-semibold text-gray-800">필드별 상세 결과</h3>
          <button onClick={onClose} className="text-gray-400 hover:text-gray-600 text-lg">&times;</button>
        </div>
        <div className="flex-1 overflow-y-auto p-4 space-y-2">
          {results.map((r) => (
            <div
              key={r.field_key}
              className={`flex items-start gap-2 p-2 rounded text-sm ${
                r.status === 'correct' ? 'bg-green-50'
                  : r.status === 'minor_error' ? 'bg-yellow-50'
                    : 'bg-red-50'
              }`}
            >
              <span className="shrink-0 mt-0.5">{STATUS_ICON[r.status]}</span>
              <div className="flex-1 min-w-0">
                <p className="font-medium text-gray-700">{r.field_label}</p>
                <p className="text-gray-500">입력: {r.submitted}</p>
                {r.expected && <p className="text-gray-500">정답: {r.expected}</p>}
                {r.message && <p className="text-xs text-gray-400 mt-0.5">{r.message}</p>}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

export default function FeedbackPanel({ feedback, onRetry }: FeedbackPanelProps) {
  const [showDetail, setShowDetail] = useState(false)

  if (!feedback) {
    return (
      <div className="flex items-center justify-center h-32 text-gray-400 text-sm border rounded-lg border-dashed border-gray-300">
        제출 후 결과가 표시됩니다
      </div>
    )
  }

  const gradeStyle = GRADE_STYLES[feedback.grade] || GRADE_STYLES.D

  return (
    <div className="space-y-3">
      {/* 상대방 반응 (메인) */}
      <div className="bg-gray-50 border border-gray-200 rounded-lg p-3">
        <p className="text-xs text-gray-400 mb-1">{feedback.feedback.from}</p>
        <p className="text-sm text-gray-800 leading-relaxed">{feedback.feedback.text}</p>
      </div>

      {/* 등급 + 요약 */}
      <div className="flex items-center gap-3">
        <span className={`text-lg font-bold px-3 py-1 rounded border ${gradeStyle}`}>
          {feedback.grade}
        </span>
        <div className="text-sm text-gray-600">
          {feedback.field_results && (
            <span>
              {STATUS_ICON.correct} {feedback.field_results.filter((r) => r.status === 'correct').length}
              {' '}
              {STATUS_ICON.minor_error} {feedback.field_results.filter((r) => r.status === 'minor_error').length}
              {' '}
              {STATUS_ICON.major_error} {feedback.field_results.filter((r) => r.status === 'major_error').length}
            </span>
          )}
        </div>
      </div>

      {/* AI 평가 상태 */}
      {feedback.ai_status === 'pending' || feedback.ai_status === 'processing' ? (
        <div className="flex items-center gap-2 text-sm text-blue-600 bg-blue-50 rounded px-3 py-2">
          <span className="animate-spin w-4 h-4 border-2 border-blue-300 border-t-blue-600 rounded-full" />
          AI 평가 진행 중...
        </div>
      ) : feedback.ai_status === 'completed' && feedback.ai_comment ? (
        <div className="text-sm text-purple-700 bg-purple-50 border border-purple-200 rounded px-3 py-2">
          <p className="text-xs text-purple-400 mb-1">AI 평가</p>
          <p>{feedback.ai_comment}</p>
        </div>
      ) : null}

      {/* 버튼 */}
      <div className="flex gap-2">
        {feedback.field_results && feedback.field_results.length > 0 && (
          <button
            onClick={() => setShowDetail(true)}
            className="text-sm px-3 py-1.5 border border-gray-300 rounded hover:bg-gray-50 transition"
          >
            상세 보기
          </button>
        )}
        {feedback.needs_revision && onRetry && (
          <button
            onClick={onRetry}
            className="text-sm px-3 py-1.5 bg-orange-500 text-white rounded hover:bg-orange-600 transition"
          >
            수정 후 재제출
          </button>
        )}
      </div>

      {/* 상세 모달 */}
      {showDetail && feedback.field_results && (
        <DetailModal results={feedback.field_results} onClose={() => setShowDetail(false)} />
      )}
    </div>
  )
}
