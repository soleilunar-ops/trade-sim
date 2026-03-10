export interface TaskField {
  id: string
  task_id: string
  field_key: string
  field_label: string
  field_type: 'text' | 'number' | 'date' | 'select' | 'textarea' | 'calculated'
  field_order: number
  is_required: boolean
  is_critical: boolean
  validation_rule: Record<string, any> | null
  options: Record<string, any> | null
  placeholder: string | null
  help_text: string | null
  calculation: string | null
  section: string | null
}
