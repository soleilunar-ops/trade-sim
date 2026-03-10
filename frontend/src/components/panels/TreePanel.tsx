'use client'

import { useState, useCallback, useMemo, useRef, useEffect } from 'react'
import { useFormStore } from '@/stores/formStore'

/* ---------- types ---------- */

interface TreeNode {
  code: string
  name: string
  level: number // 1=류, 2=호, 3=소호, 4=HSK
  children?: TreeNode[]
  rate?: string
}

interface TreePanelProps {
  panelConfig: Record<string, any>
}

/* ---------- built-in sample HS data (류 level) ---------- */

const SAMPLE_HS_DATA: TreeNode[] = [
  { code: '01', name: '살아 있는 동물', level: 1, children: [
    { code: '0101', name: '말·당나귀·노새', level: 2, children: [
      { code: '010110', name: '순종 번식용', level: 3, rate: '0%' },
      { code: '010190', name: '기타', level: 3, rate: '8%' },
    ]},
  ]},
  { code: '39', name: '플라스틱과 그 제품', level: 1, children: [
    { code: '3901', name: '에틸렌의 중합체', level: 2, children: [
      { code: '390110', name: '폴리에틸렌 (비중 0.94 미만)', level: 3, rate: '6.5%' },
      { code: '390120', name: '폴리에틸렌 (비중 0.94 이상)', level: 3, rate: '6.5%' },
    ]},
    { code: '3926', name: '기타 플라스틱 제품', level: 2, children: [
      { code: '392690', name: '기타', level: 3, rate: '8%' },
    ]},
  ]},
  { code: '84', name: '원자로·보일러·기계류', level: 1, children: [
    { code: '8471', name: '자동자료처리기계', level: 2, children: [
      { code: '847130', name: '휴대용 자동자료처리기계 (노트북)', level: 3, rate: '0%' },
      { code: '847141', name: '기타 디지털 자동자료처리기계', level: 3, rate: '0%' },
      { code: '847150', name: '처리장치 (본체)', level: 3, rate: '0%' },
    ]},
    { code: '8473', name: '부분품과 부속품', level: 2, children: [
      { code: '847330', name: '84.71의 부분품과 부속품', level: 3, rate: '0%' },
    ]},
  ]},
  { code: '85', name: '전기기기와 그 부분품', level: 1, children: [
    { code: '8517', name: '전화기·통신기기', level: 2, children: [
      { code: '851712', name: '셀룰러 통신용 전화기 (스마트폰)', level: 3, rate: '0%' },
    ]},
    { code: '8542', name: '전자집적회로 (반도체)', level: 2, children: [
      { code: '854231', name: '프로세서와 컨트롤러', level: 3, rate: '0%' },
      { code: '854232', name: '메모리', level: 3, rate: '0%' },
    ]},
  ]},
  { code: '87', name: '차량 (철도·궤도용 제외)', level: 1, children: [
    { code: '8703', name: '승용자동차', level: 2, children: [
      { code: '870323', name: '1,500~3,000cc', level: 3, rate: '8%' },
      { code: '870324', name: '3,000cc 초과', level: 3, rate: '8%' },
      { code: '870380', name: '전기추진 차량', level: 3, rate: '8%' },
    ]},
  ]},
  { code: '90', name: '광학·정밀기기', level: 1, children: [
    { code: '9018', name: '의료용 기기', level: 2, children: [
      { code: '901890', name: '기타 의료용 기기', level: 3, rate: '8%' },
    ]},
  ]},
]

/* ---------- helpers ---------- */

function flattenNodes(nodes: TreeNode[]): TreeNode[] {
  const result: TreeNode[] = []
  function walk(ns: TreeNode[]) {
    for (const n of ns) {
      result.push(n)
      if (n.children) walk(n.children)
    }
  }
  walk(nodes)
  return result
}

/* ---------- TreeNodeRow ---------- */

function TreeNodeRow({
  node,
  expanded,
  onToggle,
  onSelect,
  depth,
  highlight,
}: {
  node: TreeNode
  expanded: boolean
  onToggle: () => void
  onSelect: () => void
  depth: number
  highlight: boolean
}) {
  const hasChildren = node.children && node.children.length > 0

  return (
    <div
      className={`flex items-center py-1.5 px-2 cursor-pointer hover:bg-blue-50 transition-colors text-sm ${
        highlight ? 'bg-yellow-50' : ''
      }`}
      style={{ paddingLeft: `${depth * 20 + 8}px` }}
    >
      {/* expand toggle */}
      <button
        type="button"
        onClick={(e) => { e.stopPropagation(); onToggle() }}
        className="w-5 h-5 flex items-center justify-center text-gray-400 flex-shrink-0"
      >
        {hasChildren ? (expanded ? '\u25BE' : '\u25B8') : '\u00A0'}
      </button>

      {/* content */}
      <div className="flex-1 ml-1 flex items-center justify-between min-w-0" onClick={onSelect}>
        <div className="truncate">
          <span className="font-mono text-blue-600 mr-2">{node.code}</span>
          <span className="text-gray-700">{node.name}</span>
        </div>
        {node.rate && (
          <span className="text-xs text-gray-400 ml-2 flex-shrink-0">{node.rate}</span>
        )}
      </div>
    </div>
  )
}

/* ---------- component ---------- */

export default function TreePanel({ panelConfig }: TreePanelProps) {
  const treeData = (panelConfig?.tree_data as TreeNode[]) || SAMPLE_HS_DATA
  const targetField = (panelConfig?.target_field as string) || 'hs_code'

  const setFormData = useFormStore((s) => s.setFormData)
  const formData = useFormStore((s) => s.formData)
  const setCurrentFieldKey = useFormStore((s) => s.setCurrentFieldKey)

  const [expanded, setExpanded] = useState<Set<string>>(new Set())
  const [search, setSearch] = useState('')
  const [selected, setSelected] = useState<string | null>(null)

  const debounceRef = useRef<ReturnType<typeof setTimeout> | null>(null)
  const [debouncedSearch, setDebouncedSearch] = useState('')

  useEffect(() => {
    if (debounceRef.current) clearTimeout(debounceRef.current)
    debounceRef.current = setTimeout(() => setDebouncedSearch(search), 300)
    return () => { if (debounceRef.current) clearTimeout(debounceRef.current) }
  }, [search])

  // search matching
  const allNodes = useMemo(() => flattenNodes(treeData), [treeData])
  const matchedCodes = useMemo(() => {
    if (!debouncedSearch.trim()) return new Set<string>()
    const q = debouncedSearch.toLowerCase()
    return new Set(
      allNodes
        .filter((n) => n.code.includes(q) || n.name.toLowerCase().includes(q))
        .map((n) => n.code),
    )
  }, [allNodes, debouncedSearch])

  // auto-expand matched parents
  useEffect(() => {
    if (matchedCodes.size === 0) return
    const next = new Set(expanded)
    for (const node of allNodes) {
      if (node.children?.some((c) => matchedCodes.has(c.code))) {
        next.add(node.code)
      }
    }
    setExpanded(next)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [matchedCodes])

  const toggleExpand = useCallback((code: string) => {
    setExpanded((prev) => {
      const next = new Set(prev)
      if (next.has(code)) next.delete(code)
      else next.add(code)
      return next
    })
  }, [])

  const handleSelect = useCallback(
    (node: TreeNode) => {
      setSelected(node.code)
      setFormData({ ...formData, [targetField]: node.code })
      setCurrentFieldKey(targetField)
    },
    [formData, setFormData, targetField, setCurrentFieldKey],
  )

  // recursive render
  function renderNodes(nodes: TreeNode[], depth: number) {
    return nodes.map((node) => {
      const isExpanded = expanded.has(node.code)
      const isHighlight = matchedCodes.has(node.code)

      // if searching, hide non-matching top-level nodes that have no matching descendants
      if (debouncedSearch && !isHighlight && !node.children?.some((c) => matchedCodes.has(c.code))) {
        // check deeper
        const hasDeepMatch = node.children?.some((c) =>
          c.children?.some((cc) => matchedCodes.has(cc.code)),
        )
        if (!hasDeepMatch) return null
      }

      return (
        <div key={node.code}>
          <TreeNodeRow
            node={node}
            expanded={isExpanded}
            onToggle={() => toggleExpand(node.code)}
            onSelect={() => handleSelect(node)}
            depth={depth}
            highlight={isHighlight}
          />
          {isExpanded && node.children && renderNodes(node.children, depth + 1)}
        </div>
      )
    })
  }

  return (
    <div className="flex flex-col h-full">
      {/* search */}
      <div className="p-2 border-b border-gray-200">
        <input
          type="text"
          placeholder="HS코드 또는 품명 검색..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="w-full rounded border border-gray-300 px-3 py-1.5 text-sm outline-none focus:border-blue-400 focus:ring-2 focus:ring-blue-100"
        />
        {debouncedSearch && (
          <p className="text-xs text-gray-400 mt-1">{matchedCodes.size}건 검색됨</p>
        )}
      </div>

      {/* selected */}
      {selected && (
        <div className="px-3 py-1.5 bg-blue-50 border-b border-blue-200 text-sm">
          선택: <span className="font-mono font-semibold text-blue-700">{selected}</span>
        </div>
      )}

      {/* tree */}
      <div className="flex-1 overflow-y-auto">
        {renderNodes(treeData, 0)}
      </div>
    </div>
  )
}
