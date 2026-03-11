'use client'

import { useState, useEffect, useRef, useMemo } from 'react'
import { FieldMapping, ReferenceDoc } from '@/types/task'
import { useFormStore } from '@/stores/formStore'

/* ─── Template Types ─── */

interface TplField { key: string; label: string }
interface TplSection {
  title?: string
  layout: 'row' | 'grid2' | 'list' | 'table'
  fields: TplField[]
}
interface DocTemplate {
  docTitle: string
  sections: TplSection[]
}

/* ─── Document Templates ─── */

const BL_SECTIONS: TplSection[] = [
  { layout: 'row', fields: [
    { key: 'bl_no', label: 'B/L No.' },
    { key: 'date_of_issue', label: 'Date of Issue' },
  ]},
  { title: 'PARTIES', layout: 'grid2', fields: [
    { key: 'shipper', label: 'Shipper' },
    { key: 'consignee', label: 'Consignee' },
  ]},
  { layout: 'list', fields: [
    { key: 'notify_party', label: 'Notify Party' },
  ]},
  { title: 'SHIPMENT', layout: 'grid2', fields: [
    { key: 'vessel_name', label: 'Ocean Vessel' },
    { key: 'voyage_no', label: 'Voyage No.' },
    { key: 'port_of_loading', label: 'Port of Loading' },
    { key: 'port_of_discharge', label: 'Port of Discharge' },
  ]},
  { title: 'GOODS', layout: 'table', fields: [
    { key: 'description', label: 'Description' },
    { key: 'hs_code', label: 'HS Code' },
    { key: 'quantity', label: 'Qty' },
    { key: 'gross_weight_kg', label: 'Gross Wt (KG)' },
    { key: 'measurement_cbm', label: 'CBM' },
  ]},
  { layout: 'list', fields: [
    { key: 'freight_terms', label: 'Freight' },
  ]},
]

const TEMPLATES: Record<string, DocTemplate> = {
  PI: {
    docTitle: 'PROFORMA INVOICE',
    sections: [
      { layout: 'row', fields: [
        { key: 'pi_no', label: 'PI No.' },
        { key: 'pi_date', label: 'Date' },
      ]},
      { title: 'PARTIES', layout: 'grid2', fields: [
        { key: 'exporter_name', label: 'Seller' },
        { key: 'buyer_name', label: 'Buyer' },
        { key: 'exporter_address', label: 'Address' },
        { key: 'buyer_address', label: 'Address' },
      ]},
      { title: 'GOODS', layout: 'table', fields: [
        { key: 'product_name', label: 'Description' },
        { key: 'hs_code', label: 'HS Code' },
        { key: 'quantity', label: 'Qty' },
        { key: 'unit_price', label: 'Unit Price' },
        { key: 'total_amount', label: 'Amount' },
        { key: 'currency', label: 'Curr.' },
      ]},
      { title: 'TERMS', layout: 'list', fields: [
        { key: 'payment_terms', label: 'Terms of Payment' },
        { key: 'incoterms', label: 'Incoterms' },
        { key: 'validity_date', label: 'Validity' },
      ]},
    ],
  },
  CONTRACT: {
    docTitle: 'SALES CONTRACT',
    sections: [
      { layout: 'row', fields: [
        { key: 'contract_no', label: 'Contract No.' },
        { key: 'contract_date', label: 'Date' },
      ]},
      { title: 'PARTIES', layout: 'grid2', fields: [
        { key: 'seller_name', label: 'Seller' },
        { key: 'buyer_name', label: 'Buyer' },
      ]},
      { title: 'GOODS', layout: 'table', fields: [
        { key: 'product_name', label: 'Description' },
        { key: 'quantity', label: 'Qty' },
        { key: 'unit_price', label: 'Unit Price' },
        { key: 'total_amount', label: 'Amount' },
      ]},
      { title: 'TERMS', layout: 'list', fields: [
        { key: 'hs_code', label: 'HS Code' },
        { key: 'shipment_date', label: 'Shipment Date' },
        { key: 'port_of_shipment', label: 'Port of Shipment' },
        { key: 'port_of_destination', label: 'Port of Destination' },
        { key: 'lc_no', label: 'L/C No.' },
        { key: 'payment_terms', label: 'Payment Terms' },
      ]},
    ],
  },
  CI: {
    docTitle: 'COMMERCIAL INVOICE',
    sections: [
      { layout: 'row', fields: [
        { key: 'invoice_no', label: 'Invoice No.' },
        { key: 'invoice_date', label: 'Date' },
      ]},
      { title: 'PARTIES', layout: 'grid2', fields: [
        { key: 'exporter_name', label: 'Seller/Exporter' },
        { key: 'consignee_name', label: 'Buyer/Consignee' },
        { key: 'exporter_address', label: 'Address' },
        { key: 'consignee_address', label: 'Address' },
      ]},
      { title: 'TERMS', layout: 'list', fields: [
        { key: 'lc_no', label: 'L/C or Contract No.' },
        { key: 'payment_terms', label: 'Terms of Payment' },
        { key: 'incoterms', label: 'Incoterms' },
        { key: 'country_of_origin', label: 'Country of Origin' },
      ]},
      { title: 'GOODS', layout: 'table', fields: [
        { key: 'description', label: 'Description' },
        { key: 'hs_code', label: 'HS Code' },
        { key: 'quantity', label: 'Qty' },
        { key: 'unit_price', label: 'Unit Price' },
        { key: 'total_amount', label: 'Amount' },
        { key: 'currency', label: 'Curr.' },
      ]},
    ],
  },
  PL: {
    docTitle: 'PACKING LIST',
    sections: [
      { layout: 'row', fields: [
        { key: 'pl_no', label: 'P/L No.' },
        { key: 'pl_date', label: 'Date' },
      ]},
      { title: 'PARTIES', layout: 'grid2', fields: [
        { key: 'exporter_name', label: 'Seller/Exporter' },
        { key: 'consignee_name', label: 'Buyer/Consignee' },
      ]},
      { layout: 'list', fields: [
        { key: 'invoice_no', label: 'Invoice No.' },
        { key: 'shipping_marks', label: 'Shipping Marks' },
      ]},
      { title: 'GOODS & PACKING', layout: 'table', fields: [
        { key: 'description', label: 'Description' },
        { key: 'quantity', label: 'Qty' },
        { key: 'package_type', label: 'Package' },
        { key: 'total_packages', label: 'Pkgs' },
      ]},
      { title: 'WEIGHT & MEASUREMENT', layout: 'table', fields: [
        { key: 'net_weight_kg', label: 'Net Wt (KG)' },
        { key: 'gross_weight_kg', label: 'Gross Wt (KG)' },
        { key: 'measurement_cbm', label: 'CBM' },
      ]},
    ],
  },
  BL: { docTitle: 'BILL OF LADING', sections: BL_SECTIONS },
  BL_DRAFT: { docTitle: 'BILL OF LADING — DRAFT', sections: BL_SECTIONS },
  SI: {
    docTitle: 'SHIPPING INSTRUCTION',
    sections: [
      { title: 'PARTIES', layout: 'grid2', fields: [
        { key: 'shipper_name', label: 'Shipper' },
        { key: 'consignee_name', label: 'Consignee' },
        { key: 'shipper_address', label: 'Address' },
        { key: 'consignee_address', label: 'Address' },
      ]},
      { layout: 'list', fields: [
        { key: 'notify_party', label: 'Notify Party' },
      ]},
      { title: 'SHIPMENT', layout: 'grid2', fields: [
        { key: 'port_of_loading', label: 'Port of Loading' },
        { key: 'port_of_discharge', label: 'Port of Discharge' },
        { key: 'vessel_name', label: 'Vessel/Voyage' },
        { key: 'sailing_date', label: 'Sailing Date' },
      ]},
      { title: 'CARGO', layout: 'list', fields: [
        { key: 'cargo_description', label: 'Cargo Description' },
        { key: 'gross_weight_kg', label: 'Gross Weight (KG)' },
        { key: 'measurement_cbm', label: 'Measurement (CBM)' },
        { key: 'freight_terms', label: 'Freight Terms' },
        { key: 'special_instruction', label: 'Special Instruction' },
      ]},
    ],
  },
  CLP: {
    docTitle: 'CONTAINER LOAD PLAN',
    sections: [
      { title: 'CONTAINER', layout: 'list', fields: [
        { key: 'container_no', label: 'Container No.' },
        { key: 'container_type', label: 'Container Type' },
        { key: 'seal_no', label: 'Seal No.' },
      ]},
      { title: 'CARGO', layout: 'list', fields: [
        { key: 'description', label: 'Description' },
        { key: 'quantity', label: 'Quantity' },
        { key: 'gross_weight_kg', label: 'Gross Weight (KG)' },
        { key: 'measurement_cbm', label: 'Measurement (CBM)' },
      ]},
      { title: 'CAPACITY', layout: 'grid2', fields: [
        { key: 'max_payload_kg', label: 'Max Payload (KG)' },
        { key: 'max_cbm', label: 'Max Volume (CBM)' },
        { key: 'loading_rate_weight', label: 'Loading Rate (Wt%)' },
        { key: 'loading_rate_volume', label: 'Loading Rate (Vol%)' },
      ]},
    ],
  },
}

/* ─── Highlight Colors ─── */

const HL: Record<string, string> = {
  yellow: 'bg-yellow-100 border-l-yellow-400',
  green: 'bg-green-100 border-l-green-400',
  blue: 'bg-blue-100 border-l-blue-400',
  pink: 'bg-pink-100 border-l-pink-400',
  orange: 'bg-orange-100 border-l-orange-400',
}

/* ─── Value Formatting ─── */

function fmtValue(v: unknown): string {
  if (v === null || v === undefined || v === '') return '—'
  if (typeof v === 'number') {
    return v % 1 === 0 ? v.toLocaleString() : v.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })
  }
  return String(v)
}

/* ─── Section Renderers ─── */

interface SectionProps {
  section: TplSection
  data: Record<string, any>
  hlKey: string | null
  hlColor: string
  hlRef: React.RefObject<any>
}

function RowSection({ section, data, hlKey, hlColor, hlRef }: SectionProps) {
  return (
    <div className="flex border-b border-gray-300">
      {section.fields.map((f, i) => {
        const isHl = f.key === hlKey
        return (
          <div
            key={f.key}
            ref={isHl ? hlRef : undefined}
            className={`flex-1 px-3 py-2 ${i > 0 ? 'border-l border-gray-300' : ''} ${isHl ? `${hlColor} border-l-4` : ''}`}
            title={String(data[f.key] ?? '')}
          >
            <div className="text-[10px] text-gray-400 uppercase tracking-wide">{f.label}</div>
            <div className="text-sm font-medium text-gray-800 truncate">{fmtValue(data[f.key])}</div>
          </div>
        )
      })}
    </div>
  )
}

function Grid2Section({ section, data, hlKey, hlColor, hlRef }: SectionProps) {
  return (
    <div className="grid grid-cols-2 border-b border-gray-300">
      {section.fields.map((f, i) => {
        const isHl = f.key === hlKey
        return (
          <div
            key={`${f.key}-${i}`}
            ref={isHl ? hlRef : undefined}
            className={`px-3 py-1.5 ${i % 2 === 0 ? 'border-r border-gray-200' : ''} ${i >= 2 ? 'border-t border-gray-100' : ''} ${isHl ? `${hlColor} border-l-4` : ''}`}
            title={String(data[f.key] ?? '')}
          >
            <div className="text-[10px] text-gray-400">{f.label}</div>
            <div className="text-sm text-gray-800 line-clamp-2">{fmtValue(data[f.key])}</div>
          </div>
        )
      })}
    </div>
  )
}

function ListSection({ section, data, hlKey, hlColor, hlRef }: SectionProps) {
  return (
    <div className="border-b border-gray-300">
      {section.fields.map((f) => {
        const isHl = f.key === hlKey
        return (
          <div
            key={f.key}
            ref={isHl ? hlRef : undefined}
            className={`flex px-3 py-1.5 border-b border-gray-100 last:border-b-0 ${isHl ? `${hlColor} border-l-4` : ''}`}
            title={String(data[f.key] ?? '')}
          >
            <span className="w-2/5 text-[11px] text-gray-500 shrink-0 pt-0.5">{f.label}</span>
            <span className="text-sm text-gray-800 flex-1 break-words">{fmtValue(data[f.key])}</span>
          </div>
        )
      })}
    </div>
  )
}

function TableSection({ section, data, hlKey, hlColor, hlRef }: SectionProps) {
  return (
    <div className="border-b border-gray-300 overflow-x-auto">
      <table className="w-full table-fixed text-sm">
        <thead>
          <tr className="bg-gray-50">
            {section.fields.map((f) => (
              <th key={f.key} className="px-2 py-1 text-[10px] text-gray-500 font-normal text-left uppercase tracking-wide border-b border-gray-200">
                {f.label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          <tr>
            {section.fields.map((f) => {
              const isHl = f.key === hlKey
              return (
                <td
                  key={f.key}
                  ref={isHl ? hlRef : undefined}
                  className={`px-2 py-1.5 truncate ${typeof data[f.key] === 'number' ? 'text-right font-mono tabular-nums' : ''} ${isHl ? `${hlColor} border-l-4` : ''}`}
                  title={String(data[f.key] ?? '')}
                >
                  {fmtValue(data[f.key])}
                </td>
              )
            })}
          </tr>
        </tbody>
      </table>
    </div>
  )
}

/* ─── Fallback: enhanced key-value for unknown doc types ─── */

function FallbackView({ data, hlKey, hlColor, hlRef }: { data: Record<string, any>; hlKey: string | null; hlColor: string; hlRef: React.RefObject<any> }) {
  return (
    <div className="divide-y divide-gray-100">
      {Object.entries(data).map(([key, value]) => {
        const isHl = key === hlKey
        return (
          <div
            key={key}
            ref={isHl ? hlRef : undefined}
            className={`flex px-3 py-2 ${isHl ? `${hlColor} border-l-4` : ''}`}
            title={String(value ?? '')}
          >
            <span className="w-2/5 text-[11px] text-gray-500 shrink-0 pt-0.5">{key}</span>
            <span className="text-sm text-gray-800 flex-1 truncate">
              {typeof value === 'object' ? JSON.stringify(value) : fmtValue(value)}
            </span>
          </div>
        )
      })}
    </div>
  )
}

/* ─── Section Router ─── */

function RenderSection(props: SectionProps) {
  switch (props.section.layout) {
    case 'row': return <RowSection {...props} />
    case 'grid2': return <Grid2Section {...props} />
    case 'list': return <ListSection {...props} />
    case 'table': return <TableSection {...props} />
  }
}

/* ─── Main Component ─── */

interface DocViewerPanelProps {
  documents: ReferenceDoc[]
  fieldMappings: FieldMapping[]
}

export default function DocViewerPanel({ documents, fieldMappings }: DocViewerPanelProps) {
  const currentFieldKey = useFormStore((s) => s.currentFieldKey)
  const [activeTab, setActiveTab] = useState(0)
  const highlightRef = useRef<any>(null)

  const activeMapping = useMemo(() => {
    if (!currentFieldKey) return null
    return fieldMappings.find((m) => m.field_key === currentFieldKey) || null
  }, [currentFieldKey, fieldMappings])

  // Auto-switch to mapped document tab
  useEffect(() => {
    if (!activeMapping) return
    const idx = documents.findIndex((d) => d.doc_type === activeMapping.source_doc)
    if (idx >= 0) setActiveTab(idx)
  }, [activeMapping, documents])

  // Scroll to highlighted field
  useEffect(() => {
    if (highlightRef.current) {
      highlightRef.current.scrollIntoView({ behavior: 'smooth', block: 'center' })
    }
  }, [activeMapping])

  if (documents.length === 0) {
    return (
      <div className="flex items-center justify-center h-48 text-gray-400 text-sm">
        참조문서가 없습니다
      </div>
    )
  }

  const currentDoc = documents[activeTab]
  const template = TEMPLATES[currentDoc.doc_type]

  // Determine highlight target
  const hlKey = activeMapping?.source_doc === currentDoc.doc_type ? activeMapping.source_field : null
  const hlColor = activeMapping ? (HL[activeMapping.highlight_color] || HL.yellow) : ''

  // Doc display name: prefer doc_name, then title, then doc_type
  const getDocLabel = (doc: ReferenceDoc) =>
    (doc as any).doc_name || doc.title || doc.doc_type

  return (
    <div className="flex flex-col h-full">
      {/* Tab header */}
      {documents.length > 1 && (
        <div className="flex border-b border-gray-200 bg-gray-50 shrink-0">
          {documents.map((doc, i) => (
            <button
              key={`${doc.doc_type}-${i}`}
              onClick={() => setActiveTab(i)}
              className={`px-3 py-2 text-xs font-medium transition-colors truncate max-w-[150px]
                ${i === activeTab
                  ? 'border-b-2 border-blue-500 text-blue-600 bg-white'
                  : 'text-gray-500 hover:text-gray-700 hover:bg-gray-100'
                }`}
              title={getDocLabel(doc)}
            >
              {doc.doc_type}
            </button>
          ))}
        </div>
      )}

      {/* Document body */}
      <div className="flex-1 overflow-y-auto">
        {template ? (
          <div className="border border-gray-300 m-2 bg-white">
            {/* Document title */}
            <div className="text-center py-2 border-b border-gray-300 bg-gray-50">
              <h3 className="text-xs font-bold tracking-widest text-gray-700">
                {template.docTitle}
              </h3>
            </div>

            {/* Sections */}
            {template.sections.map((section, si) => (
              <div key={si}>
                {section.title && (
                  <div className="px-3 py-1 bg-gray-50 border-b border-gray-200">
                    <span className="text-[10px] font-semibold text-gray-500 uppercase tracking-wider">
                      {section.title}
                    </span>
                  </div>
                )}
                <RenderSection
                  section={section}
                  data={currentDoc.data}
                  hlKey={hlKey}
                  hlColor={hlColor}
                  hlRef={highlightRef}
                />
              </div>
            ))}
          </div>
        ) : (
          <div className="m-2 border border-gray-200 rounded bg-white">
            <div className="text-center py-2 border-b border-gray-200 bg-gray-50">
              <h3 className="text-xs font-bold text-gray-600">{getDocLabel(currentDoc)}</h3>
            </div>
            <FallbackView data={currentDoc.data} hlKey={hlKey} hlColor={hlColor} hlRef={highlightRef} />
          </div>
        )}
      </div>

      {/* Highlight status bar */}
      {activeMapping && (
        <div className="shrink-0 px-3 py-1.5 bg-blue-50 border-t border-blue-100 text-xs text-blue-600">
          <span className="font-medium">{activeMapping.field_key}</span>
          {' → '}
          <span>{activeMapping.source_doc}.{activeMapping.source_field}</span>
        </div>
      )}
    </div>
  )
}
