'use client'

import { useMemo } from 'react'
import { GuideText } from '@/types/task'
import { useFormStore } from '@/stores/formStore'
import { useGuideStore } from '@/stores/guideStore'

interface GuidePanelProps {
  guideTexts: GuideText[]
}

const LEVEL_LABELS: Record<number, string> = {
  3: '상세 가이드',
  2: '간략 가이드',
  1: '최소 힌트',
}

export default function GuidePanel({ guideTexts }: GuidePanelProps) {
  const currentFieldKey = useFormStore((s) => s.currentFieldKey)
  const { guideEnabled, toggleGuide, guideLevels } = useGuideStore()

  // 현재 필드의 가이드 레벨 (기본 3=상세)
  const currentLevel = currentFieldKey ? (guideLevels[currentFieldKey] ?? 3) : 0

  // 현재 필드 + 현재 레벨 이하의 가이드 텍스트 찾기
  const activeGuide = useMemo(() => {
    if (!currentFieldKey || currentLevel === 0) return null
    // 현재 레벨과 일치하는 가이드 텍스트 찾기, 없으면 하위 레벨로 폴백
    for (let level = currentLevel; level >= 1; level--) {
      const found = guideTexts.find(
        (g) => g.field_key === currentFieldKey && g.guide_level === level
      )
      if (found) return found
    }
    return null
  }, [currentFieldKey, currentLevel, guideTexts])

  return (
    <div className="flex flex-col h-full">
      {/* 헤더 + 토글 */}
      <div className="flex items-center justify-between px-4 py-2 border-b border-gray-200 bg-gray-50 shrink-0">
        <span className="text-sm font-semibold text-gray-700">가이드</span>
        <button
          onClick={toggleGuide}
          className={`relative w-10 h-5 rounded-full transition-colors ${
            guideEnabled ? 'bg-blue-500' : 'bg-gray-300'
          }`}
        >
          <span
            className={`absolute top-0.5 w-4 h-4 bg-white rounded-full shadow transition-transform ${
              guideEnabled ? 'translate-x-5' : 'translate-x-0.5'
            }`}
          />
        </button>
      </div>

      {/* 본문 */}
      <div className="flex-1 overflow-y-auto p-4">
        {!guideEnabled ? (
          <div className="flex flex-col items-center justify-center h-full text-gray-400 text-sm space-y-2">
            <svg className="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5}
                d="M13.875 18.825A10.05 10.05 0 0112 19c-4.478 0-8.268-2.943-9.543-7a9.97 9.97 0 011.563-3.029m5.858.908a3 3 0 114.243 4.243M9.878 9.878l4.242 4.242M3 3l18 18" />
            </svg>
            <p>가이드가 꺼져 있습니다</p>
            <p className="text-xs">위 토글을 켜면 도움말이 표시됩니다</p>
          </div>
        ) : !currentFieldKey ? (
          <div className="flex flex-col items-center justify-center h-full text-gray-400 text-sm space-y-2">
            <svg className="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5}
                d="M15.042 21.672L13.684 16.6m0 0l-2.51 2.225.569-9.47 5.227 7.917-3.286-.672zM12 2.25V4.5m5.834.166l-1.591 1.591M20.25 10.5H18M7.757 14.743l-1.59 1.59M6 10.5H3.75m4.007-4.243l-1.59-1.59" />
            </svg>
            <p>필드를 클릭하면 가이드가 표시됩니다</p>
          </div>
        ) : !activeGuide ? (
          <div className="text-gray-400 text-sm text-center pt-8">
            이 필드에 대한 가이드가 없습니다
          </div>
        ) : (
          <div className="space-y-3">
            {/* 레벨 배지 */}
            <div className="flex items-center gap-2">
              <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${
                activeGuide.guide_level === 3
                  ? 'bg-blue-100 text-blue-700'
                  : activeGuide.guide_level === 2
                    ? 'bg-green-100 text-green-700'
                    : 'bg-gray-100 text-gray-600'
              }`}>
                Lv{activeGuide.guide_level}
              </span>
              <span className="text-xs text-gray-400">
                {LEVEL_LABELS[activeGuide.guide_level]}
              </span>
            </div>

            {/* 가이드 말풍선 */}
            <div className="relative bg-blue-50 border border-blue-200 rounded-lg p-3">
              <div className="absolute -top-2 left-4 w-3 h-3 bg-blue-50 border-l border-t border-blue-200 rotate-45" />
              <p className="text-sm text-gray-700 leading-relaxed whitespace-pre-wrap">
                {activeGuide.guide_text}
              </p>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
