'use client'

import { useState, useCallback } from 'react'
import { useFormStore } from '@/stores/formStore'
import { useGuideStore } from '@/stores/guideStore'

/* ---------- types ---------- */

interface EmailTemplate {
  id: string
  label: string
  subject: string
  body: string
}

interface EmailEditorPanelProps {
  panelConfig: Record<string, any>
}

/* ---------- built-in templates ---------- */

const DEFAULT_TEMPLATES: EmailTemplate[] = [
  {
    id: 'inquiry',
    label: 'Price Inquiry',
    subject: 'Inquiry for [Product Name]',
    body: 'Dear Sir/Madam,\n\nWe are interested in purchasing [Product Name]. Could you please provide us with your best quotation including:\n\n- Unit price (FOB/CIF)\n- Minimum order quantity\n- Payment terms\n- Delivery schedule\n\nWe look forward to your prompt reply.\n\nBest regards,',
  },
  {
    id: 'amendment',
    label: 'Amendment Request',
    subject: 'Request for Amendment - [Document No.]',
    body: 'Dear [Name],\n\nWe have reviewed the documents and found the following discrepancies:\n\n1. [Field]: [Issue Description]\n\nPlease kindly amend the above and send us the corrected documents at your earliest convenience.\n\nBest regards,',
  },
  {
    id: 'followup',
    label: 'Follow-up',
    subject: 'Follow-up on [Subject]',
    body: 'Dear [Name],\n\nThis is a follow-up regarding [Subject]. We would appreciate your update on the current status.\n\nPlease let us know if you need any further information from our side.\n\nBest regards,',
  },
  {
    id: 'shipping',
    label: 'Shipping Advice',
    subject: 'Shipping Advice - [Invoice No.]',
    body: 'Dear [Name],\n\nWe are pleased to inform you that your order has been shipped. Please find the details below:\n\n- Invoice No.: \n- B/L No.: \n- Vessel/Flight: \n- ETD: \n- ETA: \n\nPlease arrange the necessary import procedures accordingly.\n\nBest regards,',
  },
]

/* ---------- component ---------- */

export default function EmailEditorPanel({ panelConfig }: EmailEditorPanelProps) {
  const templates = (panelConfig?.templates as EmailTemplate[]) || DEFAULT_TEMPLATES
  const defaultTo = (panelConfig?.default_to as string) || ''
  const defaultCc = (panelConfig?.default_cc as string) || ''

  const setFormData = useFormStore((s) => s.setFormData)
  const formData = useFormStore((s) => s.formData)
  const guideLevels = useGuideStore((s) => s.guideLevels)
  const guideEnabled = useGuideStore((s) => s.guideEnabled)

  const [to, setTo] = useState(defaultTo)
  const [cc, setCc] = useState(defaultCc)
  const [subject, setSubject] = useState('')
  const [body, setBody] = useState('')

  // sync to formStore
  const syncEmail = useCallback(
    (updates: { to?: string; cc?: string; subject?: string; body?: string }) => {
      const email = {
        to: updates.to ?? to,
        cc: updates.cc ?? cc,
        subject: updates.subject ?? subject,
        body: updates.body ?? body,
      }
      setFormData({ ...formData, email_data: email })
    },
    [to, cc, subject, body, formData, setFormData],
  )

  const handleTemplate = useCallback(
    (tmpl: EmailTemplate) => {
      setSubject(tmpl.subject)
      setBody(tmpl.body)
      syncEmail({ subject: tmpl.subject, body: tmpl.body })
    },
    [syncEmail],
  )

  // guide level hint
  const effectiveLevel = (() => {
    const vals = Object.values(guideLevels)
    return vals.length > 0 ? Math.min(...vals) : 3
  })()
  const showTemplateHint = guideEnabled && effectiveLevel <= 2

  return (
    <div className="flex flex-col h-full space-y-3">
      {/* template buttons */}
      {showTemplateHint && (
        <div className="rounded bg-amber-50 border border-amber-200 px-3 py-2 text-xs text-amber-700">
          템플릿을 선택하면 기본 양식이 자동 입력됩니다.
        </div>
      )}

      <div className="flex flex-wrap gap-1.5">
        {templates.map((t) => (
          <button
            key={t.id}
            type="button"
            onClick={() => handleTemplate(t)}
            className="px-2.5 py-1 text-xs rounded border border-gray-300 bg-white hover:bg-blue-50 hover:border-blue-300 transition-colors"
          >
            {t.label}
          </button>
        ))}
      </div>

      {/* To / Cc */}
      <div className="space-y-2">
        <div>
          <label className="block text-xs font-medium text-gray-500 mb-0.5">To</label>
          <input
            type="text"
            value={to}
            onChange={(e) => { setTo(e.target.value); syncEmail({ to: e.target.value }) }}
            placeholder="recipient@example.com"
            className="w-full rounded border border-gray-300 px-3 py-1.5 text-sm outline-none focus:border-blue-400 focus:ring-2 focus:ring-blue-100"
          />
        </div>
        <div>
          <label className="block text-xs font-medium text-gray-500 mb-0.5">Cc</label>
          <input
            type="text"
            value={cc}
            onChange={(e) => { setCc(e.target.value); syncEmail({ cc: e.target.value }) }}
            placeholder="cc@example.com"
            className="w-full rounded border border-gray-300 px-3 py-1.5 text-sm outline-none focus:border-blue-400 focus:ring-2 focus:ring-blue-100"
          />
        </div>
      </div>

      {/* Subject */}
      <div>
        <label className="block text-xs font-medium text-gray-500 mb-0.5">Subject</label>
        <input
          type="text"
          value={subject}
          onChange={(e) => { setSubject(e.target.value); syncEmail({ subject: e.target.value }) }}
          placeholder="Email subject"
          className="w-full rounded border border-gray-300 px-3 py-1.5 text-sm outline-none focus:border-blue-400 focus:ring-2 focus:ring-blue-100"
        />
      </div>

      {/* Body */}
      <div className="flex-1 flex flex-col">
        <label className="block text-xs font-medium text-gray-500 mb-0.5">Body</label>
        <textarea
          value={body}
          onChange={(e) => { setBody(e.target.value); syncEmail({ body: e.target.value }) }}
          placeholder="Write your email here..."
          className="flex-1 w-full rounded border border-gray-300 px-3 py-2 text-sm outline-none resize-none focus:border-blue-400 focus:ring-2 focus:ring-blue-100 min-h-[200px]"
        />
      </div>

      {/* word count */}
      <div className="text-xs text-gray-400 text-right">
        {body.split(/\s+/).filter(Boolean).length} words
      </div>
    </div>
  )
}
