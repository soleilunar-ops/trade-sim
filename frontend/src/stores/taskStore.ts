import { create } from 'zustand'
import { Scenario } from '@/types/scenario'
import { TaskField, FieldMapping, GuideText } from '@/types/task'

/** TaskDetailResponse 매칭 */
export interface TaskDetail {
  id: string
  name: string
  name_detail: string | null
  description: string | null
  part: string
  chain: string
  part_order: number
  chain_order: number
  is_advanced: boolean
  ai_eval_required: boolean
  panels_used: string[] | null
  est_time_min: number | null
  est_time_max: number | null
  tier_diff: string
  year_diff: string
  modification: string | null
  created_at: string
  fields: TaskField[]
  field_mappings: FieldMapping[]
  guide_texts: GuideText[]
  layouts: Array<{
    id: string
    task_id: string
    layout_desktop: Record<string, any>
    layout_mobile: Record<string, any> | null
    panel_config: Record<string, any> | null
  }>
  data_flows: Array<{
    id: string
    from_task_id: string
    to_task_id: string
    mapping_type: string
    field_mappings: Record<string, any> | null
    description: string | null
  }>
  sub_tasks: Array<{
    id: string
    parent_task_id: string
    name: string
    description: string | null
    sub_order: number
    scenario_template: Record<string, any> | null
    est_time_min: number | null
    est_time_max: number | null
  }>
}

interface TaskState {
  task: TaskDetail | null
  scenarios: Scenario[]
  activeScenario: Scenario | null
  isLoading: boolean
  error: string | null
  setTask: (task: TaskDetail | null) => void
  setScenarios: (scenarios: Scenario[]) => void
  setActiveScenario: (scenario: Scenario | null) => void
  setLoading: (isLoading: boolean) => void
  setError: (error: string | null) => void
  reset: () => void
}

export const useTaskStore = create<TaskState>((set) => ({
  task: null,
  scenarios: [],
  activeScenario: null,
  isLoading: false,
  error: null,

  setTask: (task) => set({ task }),
  setScenarios: (scenarios) => set({ scenarios }),
  setActiveScenario: (scenario) => set({ activeScenario: scenario }),
  setLoading: (isLoading) => set({ isLoading }),
  setError: (error) => set({ error }),
  reset: () => set({ task: null, scenarios: [], activeScenario: null, isLoading: false, error: null }),
}))
