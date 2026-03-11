'use client'

import { useEffect, useRef, useCallback } from 'react'
import { useParams, useRouter } from 'next/navigation'
import { UseFormReturn } from 'react-hook-form'
import { api } from '@/lib/api'
import { useTaskStore } from '@/stores/taskStore'
import { TaskLayoutData, DesktopLayoutData, MobileLayoutData } from '@/types/layout'
import { ReferenceDoc } from '@/types/task'
import TaskLayout from '@/components/layout/TaskLayout'

export default function TaskWorkPage() {
  const params = useParams()
  const router = useRouter()
  const taskId = params.taskId as string

  const {
    task, activeScenario, isLoading, error,
    setTask, setScenarios, setActiveScenario, setLoading, setError, reset,
  } = useTaskStore()

  const formMethodsRef = useRef<UseFormReturn | null>(null)

  // 데이터 로드
  useEffect(() => {
    async function loadData() {
      setLoading(true)
      setError(null)
      try {
        const [taskDetail, scenarios] = await Promise.all([
          api.getTaskDetail(taskId),
          api.getScenarios(taskId),
        ])
        setTask(taskDetail)
        setScenarios(scenarios)
        if (scenarios.length > 0) {
          setActiveScenario(scenarios[0])
        }
      } catch (err: any) {
        setError(err.message)
      } finally {
        setLoading(false)
      }
    }

    loadData()
    return () => reset()
  }, [taskId, setTask, setScenarios, setActiveScenario, setLoading, setError, reset])

  // 제출 핸들러 (Step 2.15에서 API 연동 예정)
  const handleSubmit = useCallback(() => {
    if (!formMethodsRef.current) return
    formMethodsRef.current.handleSubmit((data) => {
      console.log('제출 데이터:', data)
    })()
  }, [])

  // --- 로딩/에러/빈 상태 ---
  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="animate-spin w-8 h-8 border-4 border-blue-300 border-t-blue-600 rounded-full" />
      </div>
    )
  }

  if (error) {
    return (
      <div className="flex flex-col items-center justify-center h-screen gap-4">
        <p className="text-red-500">{error}</p>
        <button
          onClick={() => router.back()}
          className="text-sm text-blue-500 hover:underline"
        >
          돌아가기
        </button>
      </div>
    )
  }

  if (!task) return null

  // --- 레이아웃 데이터 구성 ---
  const layout = task.layouts[0]
  const layoutData: TaskLayoutData = {
    task_id: task.id,
    layout_desktop: (layout?.layout_desktop as DesktopLayoutData) || {
      center: { panel: 'FormPanel', width: '100%' },
    },
    layout_mobile: (layout?.layout_mobile as MobileLayoutData) || {
      tabs: [{ name: '작성', panel: 'FormPanel' }],
      default_tab: '작성',
    },
    panel_config: layout?.panel_config || {},
  }

  // --- 참조문서 변환 ---
  const documents: ReferenceDoc[] = activeScenario?.reference_docs
    ? Array.isArray(activeScenario.reference_docs)
      ? activeScenario.reference_docs
      : Object.entries(activeScenario.reference_docs).map(([docType, data]) => ({
          doc_type: docType,
          title: docType,
          data: data as Record<string, any>,
        }))
    : []

  // --- 패널 props 구성 ---
  const panelProps: Record<string, any> = {
    FormPanel: {
      fields: task.fields,
      guideTexts: task.guide_texts,
      formRef: (methods: UseFormReturn) => {
        formMethodsRef.current = methods
      },
    },
    DocViewerPanel: {
      documents,
      fieldMappings: task.field_mappings,
    },
    GuidePanel: {
      guideTexts: task.guide_texts,
    },
    FeedbackPanel: {
      feedback: null,
      onRetry: () => console.log('재제출 요청'),
    },
    ScenarioBar: activeScenario
      ? {
          scenario_text: activeScenario.scenario_text,
          scenario_name: activeScenario.scenario_name,
          situation_from: activeScenario.situation_from,
          time_pressure: activeScenario.time_pressure,
        }
      : {
          scenario_text: '',
          scenario_name: task.name,
          situation_from: null,
          time_pressure: false,
        },
  }

  return (
    <div className="h-screen flex flex-col bg-gray-100">
      {/* 상단 헤더 */}
      <header className="shrink-0 bg-white border-b border-gray-200 px-4 py-3 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <button
            onClick={() => router.back()}
            className="text-gray-500 hover:text-gray-700 transition"
          >
            &larr; 뒤로
          </button>
          <h1 className="text-lg font-semibold text-gray-800">{task.name}</h1>
          {task.name_detail && (
            <span className="text-sm text-gray-500">&mdash; {task.name_detail}</span>
          )}
        </div>
        <button
          onClick={handleSubmit}
          className="px-4 py-2 bg-blue-600 text-white text-sm font-medium rounded-lg hover:bg-blue-700 transition"
        >
          제출
        </button>
      </header>

      {/* 메인 레이아웃 */}
      <main className="flex-1 min-h-0 p-2">
        <TaskLayout layoutData={layoutData} panelProps={panelProps} />
      </main>
    </div>
  )
}
