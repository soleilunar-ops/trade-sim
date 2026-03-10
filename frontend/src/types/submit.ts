export interface FeedbackData {
  result_id: string
  feedback: {
    from: string
    text: string
    type: string  // normal, minor_error, major_error
  }
  grade: string  // A, B, C, D
  score_summary: {
    auto: Record<string, any>
    rule: Record<string, any>
  }
  ai_status: string  // pending, processing, completed, skipped, failed
  ai_comment?: string
  needs_revision: boolean
  field_results?: FieldResult[]
}

export interface FieldResult {
  field_key: string
  field_label: string
  status: 'correct' | 'minor_error' | 'major_error'
  submitted: string
  expected?: string
  message?: string
}
