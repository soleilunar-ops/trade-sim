/** ScenarioPublic 스키마와 1:1 매칭 (answer_keys 절대 미포함) */
export interface Scenario {
  id: string
  task_id: string
  sub_task_id: string | null
  tier: string
  career_level: string
  scenario_name: string
  scenario_text: string
  industry: string | null
  situation_from: string | null
  time_pressure: boolean
  difficulty: number
  version: string
  task_specific_data: Record<string, any> | null
  reference_docs: Record<string, any> | null
  events: Record<string, any> | null
  feedbacks: Record<string, any> | null
  created_at: string
}
