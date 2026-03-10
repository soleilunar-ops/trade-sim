'use client'

import { useState, useCallback, useMemo } from 'react'
import { useFormStore } from '@/stores/formStore'

/* ---------- types ---------- */

interface CalcField {
  key: string
  label: string
  type: 'input' | 'result' | 'rate'
  unit?: string
  defaultValue?: number
}

interface CalcTemplate {
  name: string
  description: string
  fields: CalcField[]
  formula: string // display only
}

interface CalcPanelProps {
  panelConfig: Record<string, any>
}

/* ---------- built-in templates ---------- */

const CALC_TEMPLATES: Record<string, CalcTemplate> = {
  rvc: {
    name: 'FTA RVC 계산',
    description: '역내부가가치 비율 계산 (직접법)',
    fields: [
      { key: 'fob_price', label: 'FOB 가격', type: 'input', unit: 'USD' },
      { key: 'non_originating', label: '비원산지 재료비', type: 'input', unit: 'USD' },
      { key: 'rvc_ratio', label: 'RVC 비율', type: 'result', unit: '%' },
      { key: 'rvc_pass', label: '충족 여부', type: 'result' },
    ],
    formula: 'RVC = (FOB - 비원산지재료) / FOB × 100',
  },
  customs: {
    name: '관세 계산',
    description: '과세가격 기반 관세액 산출',
    fields: [
      { key: 'cif_price', label: 'CIF 가격', type: 'input', unit: 'USD' },
      { key: 'exchange_rate', label: '환율', type: 'input', unit: 'KRW/USD', defaultValue: 1350 },
      { key: 'taxable_value', label: '과세가격', type: 'result', unit: 'KRW' },
      { key: 'duty_rate', label: '관세율', type: 'rate', unit: '%', defaultValue: 8 },
      { key: 'duty_amount', label: '관세액', type: 'result', unit: 'KRW' },
      { key: 'vat_amount', label: '부가세', type: 'result', unit: 'KRW' },
      { key: 'total_tax', label: '총 세액', type: 'result', unit: 'KRW' },
    ],
    formula: '관세 = 과세가격 × 세율, 부가세 = (과세가격 + 관세) × 10%',
  },
  exchange: {
    name: '환율 환산',
    description: '외화 금액 ↔ 원화 환산',
    fields: [
      { key: 'foreign_amount', label: '외화 금액', type: 'input', unit: 'USD' },
      { key: 'exchange_rate', label: '적용 환율', type: 'input', unit: 'KRW/USD', defaultValue: 1350 },
      { key: 'krw_amount', label: '원화 금액', type: 'result', unit: 'KRW' },
    ],
    formula: '원화 = 외화 × 환율',
  },
  demurrage: {
    name: 'Demurrage 계산',
    description: '체선료/체화료 산출 (구간별 요율)',
    fields: [
      { key: 'free_days', label: 'Free Time', type: 'input', unit: '일', defaultValue: 7 },
      { key: 'actual_days', label: '실제 사용일', type: 'input', unit: '일' },
      { key: 'over_days', label: '초과일수', type: 'result', unit: '일' },
      { key: 'demurrage', label: 'Demurrage', type: 'result', unit: 'USD' },
    ],
    formula: '1~3일: $50/일, 4~7일: $100/일, 8일~: $150/일',
  },
}

/* ---------- calc logic ---------- */

function calculate(calcType: string, values: Record<string, number>): Record<string, number> {
  const results: Record<string, number> = {}

  switch (calcType) {
    case 'rvc': {
      const fob = values.fob_price || 0
      const nonOrig = values.non_originating || 0
      const ratio = fob > 0 ? Number((((fob - nonOrig) / fob) * 100).toFixed(2)) : 0
      results.rvc_ratio = ratio
      results.rvc_pass = ratio >= 40 ? 1 : 0 // 1=충족, 0=미충족
      break
    }
    case 'customs': {
      const cif = values.cif_price || 0
      const rate = values.exchange_rate || 1350
      const dutyRate = values.duty_rate || 8
      const taxable = Math.floor(cif * rate)
      const duty = Math.floor(taxable * (dutyRate / 100))
      const vat = Math.floor((taxable + duty) * 0.1)
      results.taxable_value = taxable
      results.duty_amount = duty
      results.vat_amount = vat
      results.total_tax = duty + vat
      break
    }
    case 'exchange': {
      const amount = values.foreign_amount || 0
      const exRate = values.exchange_rate || 1350
      results.krw_amount = Math.floor(amount * exRate)
      break
    }
    case 'demurrage': {
      const free = values.free_days || 7
      const actual = values.actual_days || 0
      const over = Math.max(0, actual - free)
      results.over_days = over
      let total = 0
      for (let d = 1; d <= over; d++) {
        if (d <= 3) total += 50
        else if (d <= 7) total += 100
        else total += 150
      }
      results.demurrage = total
      break
    }
  }

  return results
}

/* ---------- component ---------- */

export default function CalcPanel({ panelConfig }: CalcPanelProps) {
  const calcType = (panelConfig?.calc_type as string) || 'rvc'
  const template = CALC_TEMPLATES[calcType] || CALC_TEMPLATES.rvc

  const setFormData = useFormStore((s) => s.setFormData)
  const formData = useFormStore((s) => s.formData)

  // initialize input values from defaults
  const initialValues = useMemo(() => {
    const v: Record<string, number> = {}
    for (const f of template.fields) {
      if ((f.type === 'input' || f.type === 'rate') && f.defaultValue != null) {
        v[f.key] = f.defaultValue
      }
    }
    return v
  }, [template])

  const [values, setValues] = useState<Record<string, number>>(initialValues)

  const results = useMemo(() => calculate(calcType, values), [calcType, values])

  const handleChange = useCallback(
    (key: string, raw: string) => {
      const num = raw === '' ? 0 : Number(raw)
      if (isNaN(num)) return

      const next = { ...values, [key]: num }
      setValues(next)

      // sync calc results to formStore
      const calcResults = calculate(calcType, next)
      setFormData({ ...formData, calc_type: calcType, calc_inputs: next, calc_results: calcResults })
    },
    [values, calcType, formData, setFormData],
  )

  const formatNumber = (n: number, unit?: string) => {
    if (unit === '%') return `${n.toFixed(2)}%`
    if (unit === 'KRW') return `${n.toLocaleString()}원`
    if (unit === 'USD') return `$${n.toLocaleString()}`
    if (unit === '일') return `${n}일`
    return String(n)
  }

  return (
    <div className="space-y-4">
      {/* header */}
      <div>
        <h3 className="text-sm font-semibold text-gray-700">{template.name}</h3>
        <p className="text-xs text-gray-400 mt-0.5">{template.description}</p>
      </div>

      {/* formula hint */}
      <div className="rounded bg-blue-50 border border-blue-200 px-3 py-2 text-xs text-blue-700">
        {template.formula}
      </div>

      {/* fields */}
      <div className="space-y-3">
        {template.fields.map((field) => {
          const isInput = field.type === 'input' || field.type === 'rate'
          const resultValue = results[field.key]
          const displayValue = isInput ? values[field.key] : resultValue

          return (
            <div key={field.key}>
              <label className="block text-sm font-medium text-gray-600 mb-1">
                {field.label}
                {field.unit && <span className="text-xs text-gray-400 ml-1">({field.unit})</span>}
              </label>
              {isInput ? (
                <input
                  type="number"
                  value={values[field.key] ?? ''}
                  onChange={(e) => handleChange(field.key, e.target.value)}
                  className="w-full rounded border border-gray-300 px-3 py-2 text-sm outline-none focus:border-blue-400 focus:ring-2 focus:ring-blue-100"
                />
              ) : (
                <div className={`w-full rounded border px-3 py-2 text-sm font-medium ${
                  field.key === 'rvc_pass'
                    ? displayValue === 1
                      ? 'border-green-300 bg-green-50 text-green-700'
                      : 'border-red-300 bg-red-50 text-red-700'
                    : 'border-gray-200 bg-gray-50 text-gray-800'
                }`}>
                  {field.key === 'rvc_pass'
                    ? (displayValue === 1 ? '충족' : '미충족')
                    : displayValue != null
                      ? formatNumber(displayValue, field.unit)
                      : '-'
                  }
                </div>
              )}
            </div>
          )
        })}
      </div>
    </div>
  )
}
