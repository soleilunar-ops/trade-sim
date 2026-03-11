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

export interface FieldMapping {
  field_key: string
  source_doc: string
  source_field: string
  highlight_color: string
}

export interface GuideText {
  field_key: string
  guide_level: number  // 1, 2, 3
  guide_text: string
}

export interface ReferenceDoc {
  doc_type: string  // PI, CONTRACT, PO, LC 등
  doc_name?: string  // API에서 전달되는 서류명
  title?: string
  data: Record<string, any>  // 필드-값 쌍
}
