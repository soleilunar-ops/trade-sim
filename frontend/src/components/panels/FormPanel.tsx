'use client'

import { useMemo } from 'react'
import { useForm, UseFormReturn } from 'react-hook-form'
import { TaskField } from '@/types/task'
import { useFormStore } from '@/stores/formStore'

interface FormPanelProps {
  fields: TaskField[]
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
      const choices = field.options
        ? Array.isArray(field.options) ? field.options : Object.entries(field.options)
        : []
      return (
        <select {...commonProps} className={baseClass}>
          <option value="">-- 선택 --</option>
          {Array.isArray(field.options)
            ? choices.map((opt: any) => (
                <option key={opt.value ?? opt} value={opt.value ?? opt}>
                  {opt.label ?? opt}
                </option>
              ))
            : (choices as [string, string][]).map(([value, label]) => (
                <option key={value} value={value}>{label}</option>
              ))
          }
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

export default function FormPanel({ fields, onFieldFocus, formRef }: FormPanelProps) {
  const form = useForm({ mode: 'onBlur' })
  const setCurrentFieldKey = useFormStore((s) => s.setCurrentFieldKey)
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

  return (
    <div className="space-y-6">
      {sections.map((group, gi) => (
        <fieldset key={gi} className="space-y-4">
          {group.section && (
            <legend className="text-sm font-semibold text-gray-700 border-b border-gray-200 pb-1 mb-2 w-full">
              {group.section}
            </legend>
          )}

          {group.fields.map((field) => {
            const error = form.formState.errors[field.field_key]
            return (
              <div key={field.field_key}>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  {field.field_label}
                  {field.is_required && <span className="text-red-500 ml-0.5">*</span>}
                  {field.is_critical && (
                    <span className="ml-1.5 text-xs bg-red-100 text-red-600 px-1.5 py-0.5 rounded">
                      중요
                    </span>
                  )}
                </label>

                <FieldInput
                  field={field}
                  form={form}
                  onFocus={() => handleFocus(field.field_key)}
                />

                {field.help_text && !error && (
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
  )
}
