'use client'

import { useMemo } from 'react'
import { useForm, UseFormReturn } from 'react-hook-form'
import { TaskField, GuideText } from '@/types/task'
import { useFormStore } from '@/stores/formStore'
import { useGuideStore } from '@/stores/guideStore'

interface FormPanelProps {
  fields: TaskField[]
  guideTexts?: GuideText[]
  onFieldFocus?: (fieldKey: string) => void
  formRef?: (methods: UseFormReturn) => void
}

/**
 * section별로 필드를 그룹화하고, field_order로 정렬
 */
function groupBySection(fields: TaskField[]) {
  const sorted = [...fields].sort((a, b) => a.field_order - b.field_order)
  const groups: { section: string | null; fields: TaskField[] }[] = []
  let current: (typeof groups)[number] | null = null

  for (const field of sorted) {
    if (!current || current.section !== field.section) {
      current = { section: field.section, fields: [] }
      groups.push(current)
    }
    current.fields.push(field)
  }
  return groups
}

/**
 * validation_rule JSON → react-hook-form validate 규칙 변환
 */
function buildValidation(field: TaskField) {
  const rules: Record<string, any> = {}

  if (field.is_required) {
    rules.required = `${field.field_label} 은(는) 필수 항목입니다`
  }

  if (field.validation_rule) {
    const vr = field.validation_rule
    if (vr.min !== undefined) rules.min = { value: vr.min, message: `최소값: ${vr.min}` }
    if (vr.max !== undefined) rules.max = { value: vr.max, message: `최대값: ${vr.max}` }
    if (vr.minLength !== undefined) rules.minLength = { value: vr.minLength, message: `최소 ${vr.minLength}자` }
    if (vr.maxLength !== undefined) rules.maxLength = { value: vr.maxLength, message: `최대 ${vr.maxLength}자` }
    if (vr.pattern) rules.pattern = { value: new RegExp(vr.pattern), message: vr.patternMessage || '형식이 올바르지 않습니다' }
  }

  return rules
}

/**
 * options 필드에서 선택지 배열 추출
 */
function extractChoices(options: Record<string, any> | null): string[] {
  if (!options) return []
  // {choices: ["A","B"]} 형식
  if (options.choices && Array.isArray(options.choices)) return options.choices
  // ["A","B"] 형식
  if (Array.isArray(options)) return options
  return []
}

function FieldInput({
  field,
  form,
  onFocus,
}: {
  field: TaskField
  form: UseFormReturn
  onFocus: () => void
}) {
  const { register, formState: { errors } } = form
  const validation = useMemo(() => buildValidation(field), [field])
  const error = errors[field.field_key]
  const baseClass = `w-full rounded border px-3 py-2 text-sm outline-none transition
    ${error ? 'border-red-400 focus:ring-red-200' : 'border-gray-300 focus:border-blue-400 focus:ring-blue-100'} focus:ring-2`

  const commonProps = {
    ...register(field.field_key, validation),
    onFocus,
    placeholder: field.placeholder || undefined,
  }

  switch (field.field_type) {
    case 'textarea':
      return <textarea {...commonProps} rows={3} className={`${baseClass} resize-y`} />

    case 'select': {
      const choices = extractChoices(field.options)
      return (
        <select {...commonProps} className={baseClass}>
          <option value="">-- 선택 --</option>
          {choices.map((opt) => (
            <option key={opt} value={opt}>{opt}</option>
          ))}
        </select>
      )
    }

    case 'calculated':
      return (
        <div>
          <input
            {...register(field.field_key)}
            disabled
            className={`${baseClass} bg-gray-50 text-gray-500 cursor-not-allowed`}
          />
          {field.calculation && (
            <p className="mt-1 text-xs text-gray-400">수식: {field.calculation}</p>
          )}
        </div>
      )

    case 'number':
      return <input type="number" {...commonProps} className={baseClass} />

    case 'date':
      return <input type="date" {...commonProps} className={baseClass} />

    default: // text
      return <input type="text" {...commonProps} className={baseClass} />
  }
}

/* ─── Inline Guide Hint ─── */

function InlineGuide({ fieldKey, guideTexts, guideLevels }: {
  fieldKey: string
  guideTexts: GuideText[]
  guideLevels: Record<string, number>
}) {
  const level = guideLevels[fieldKey] ?? 3

  // Find guide text for current level, fallback to lower
  let guide: GuideText | undefined
  for (let lv = level; lv >= 1; lv--) {
    guide = guideTexts.find((g) => g.field_key === fieldKey && g.guide_level === lv)
    if (guide) break
  }

  if (!guide) return null

  return (
    <div className="mt-1.5 flex items-start gap-1.5 text-xs text-blue-700 bg-blue-50 border border-blue-100 rounded px-2.5 py-1.5">
      <span className="shrink-0 bg-blue-200 text-blue-800 rounded px-1 py-0.5 text-[10px] font-medium leading-none mt-0.5">
        Lv{guide.guide_level}
      </span>
      <span className="leading-relaxed">{guide.guide_text}</span>
    </div>
  )
}

export default function FormPanel({ fields, guideTexts, onFieldFocus, formRef }: FormPanelProps) {
  const form = useForm({ mode: 'onBlur' })
  const currentFieldKey = useFormStore((s) => s.currentFieldKey)
  const setCurrentFieldKey = useFormStore((s) => s.setCurrentFieldKey)
  const { guideEnabled, toggleGuide, guideLevels } = useGuideStore()
  const sections = useMemo(() => groupBySection(fields), [fields])

  // 부모에게 form methods 전달 (handleSubmit 등)
  if (formRef) formRef(form)

  const handleFocus = (fieldKey: string) => {
    setCurrentFieldKey(fieldKey)
    onFieldFocus?.(fieldKey)
  }

  if (fields.length === 0) {
    return (
      <div className="flex items-center justify-center h-48 text-gray-400 text-sm">
        표시할 필드가 없습니다
      </div>
    )
  }

  const hasGuides = guideTexts && guideTexts.length > 0

  return (
    <div className="flex flex-col h-full">
      {/* Guide toggle header */}
      {hasGuides && (
        <div className="flex items-center justify-between px-4 py-1.5 border-b border-gray-200 bg-gray-50 shrink-0">
          <span className="text-xs text-gray-500">
            {guideEnabled ? '가이드 ON' : '가이드 OFF'}
          </span>
          <button
            onClick={toggleGuide}
            className={`relative w-9 h-[18px] rounded-full transition-colors ${
              guideEnabled ? 'bg-blue-500' : 'bg-gray-300'
            }`}
          >
            <span
              className={`absolute top-[2px] w-[14px] h-[14px] bg-white rounded-full shadow transition-transform ${
                guideEnabled ? 'translate-x-[18px]' : 'translate-x-[2px]'
              }`}
            />
          </button>
        </div>
      )}

      {/* Form body */}
      <div className="flex-1 overflow-y-auto px-4 py-3 space-y-5">
        {sections.map((group, gi) => (
          <fieldset key={gi} className="space-y-3">
            {group.section && (
              <legend className="text-xs font-semibold text-gray-600 border-b border-gray-200 pb-1 mb-1.5 w-full uppercase tracking-wide">
                {group.section}
              </legend>
            )}

            {group.fields.map((field) => {
              const error = form.formState.errors[field.field_key]
              const isFocused = currentFieldKey === field.field_key
              return (
                <div key={field.field_key}>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    {field.field_label}
                    {field.is_required && <span className="text-red-500 ml-0.5">*</span>}
                    {field.is_critical && (
                      <span className="ml-1.5 text-[10px] bg-red-100 text-red-600 px-1.5 py-0.5 rounded">
                        중요
                      </span>
                    )}
                  </label>

                  <FieldInput
                    field={field}
                    form={form}
                    onFocus={() => handleFocus(field.field_key)}
                  />

                  {/* Inline guide hint — shown for focused field when guide is ON */}
                  {hasGuides && guideEnabled && isFocused && (
                    <InlineGuide
                      fieldKey={field.field_key}
                      guideTexts={guideTexts!}
                      guideLevels={guideLevels}
                    />
                  )}

                  {field.help_text && !error && !isFocused && (
                    <p className="mt-1 text-xs text-gray-400">{field.help_text}</p>
                  )}
                  {error && (
                    <p className="mt-1 text-xs text-red-500">{error.message as string}</p>
                  )}
                </div>
              )
            })}
          </fieldset>
        ))}
      </div>
    </div>
  )
}
