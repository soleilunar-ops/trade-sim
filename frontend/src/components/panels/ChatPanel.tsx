'use client'

import { useState, useCallback, useRef, useEffect } from 'react'
import { useFormStore } from '@/stores/formStore'
import { useTaskStore } from '@/stores/taskStore'

/* ---------- types ---------- */

interface ChatOption {
  id: string
  text: string
  next_event: string
}

interface ChatEvent {
  trigger: string
  type: string
  text: string
  options?: ChatOption[]
}

interface ChatMessage {
  id: number
  sender: 'system' | 'counterpart' | 'user'
  text: string
}

interface ChatPanelProps {
  panelConfig: Record<string, any>
}

/* ---------- component ---------- */

export default function ChatPanel({ panelConfig }: ChatPanelProps) {
  const activeScenario = useTaskStore((s) => s.activeScenario)
  const setFormData = useFormStore((s) => s.setFormData)
  const formData = useFormStore((s) => s.formData)

  const events = (activeScenario?.events as Record<string, ChatEvent>) || (panelConfig?.events as Record<string, ChatEvent>) || {}
  const startTrigger = (panelConfig?.start_trigger as string) || Object.keys(events)[0] || ''

  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [currentTrigger, setCurrentTrigger] = useState<string | null>(null)
  const [currentOptions, setCurrentOptions] = useState<ChatOption[]>([])
  const [choices, setChoices] = useState<Array<{ trigger: string; choiceId: string; choiceText: string }>>([])
  const [isComplete, setIsComplete] = useState(false)

  const scrollRef = useRef<HTMLDivElement>(null)
  const msgIdRef = useRef(0)

  // auto-scroll
  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: 'smooth' })
  }, [messages])

  // initialize
  useEffect(() => {
    if (startTrigger && events[startTrigger] && messages.length === 0) {
      showEvent(startTrigger)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [startTrigger])

  const addMessage = useCallback((sender: ChatMessage['sender'], text: string) => {
    const id = ++msgIdRef.current
    setMessages((prev) => [...prev, { id, sender, text }])
    return id
  }, [])

  const showEvent = useCallback(
    (trigger: string) => {
      const ev = events[trigger]
      if (!ev) {
        setIsComplete(true)
        addMessage('system', '대화가 종료되었습니다.')
        return
      }

      setCurrentTrigger(trigger)

      // counterpart message
      addMessage(ev.type === 'system' ? 'system' : 'counterpart', ev.text)

      if (ev.options && ev.options.length > 0) {
        setCurrentOptions(ev.options)
      } else {
        setCurrentOptions([])
        setIsComplete(true)
        addMessage('system', '대화가 종료되었습니다.')
      }
    },
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [events, addMessage],
  )

  const handleChoice = useCallback(
    (option: ChatOption) => {
      // user message
      addMessage('user', option.text)

      // track choice
      const newChoices = [...choices, { trigger: currentTrigger!, choiceId: option.id, choiceText: option.text }]
      setChoices(newChoices)
      setCurrentOptions([])

      // sync to formStore
      setFormData({
        ...formData,
        chat_choices: newChoices,
        chat_last_choice: option.id,
      })

      // next event
      setTimeout(() => showEvent(option.next_event), 500)
    },
    [addMessage, choices, currentTrigger, formData, setFormData, showEvent],
  )

  const getSenderStyle = (sender: ChatMessage['sender']) => {
    switch (sender) {
      case 'counterpart':
        return 'bg-white border border-gray-200 text-gray-800 self-start'
      case 'user':
        return 'bg-blue-500 text-white self-end'
      case 'system':
        return 'bg-gray-100 text-gray-500 text-xs self-center italic'
    }
  }

  const getSenderLabel = (sender: ChatMessage['sender']) => {
    switch (sender) {
      case 'counterpart': return panelConfig?.counterpart_name || 'Buyer'
      case 'user': return 'You'
      default: return ''
    }
  }

  if (Object.keys(events).length === 0) {
    return (
      <div className="flex items-center justify-center h-48 text-gray-400 text-sm">
        대화 이벤트가 없습니다
      </div>
    )
  }

  return (
    <div className="flex flex-col h-full">
      {/* header */}
      <div className="px-3 py-2 border-b border-gray-200 bg-gray-50">
        <div className="text-sm font-semibold text-gray-700">
          {panelConfig?.chat_title || '거래 협상'}
        </div>
        <div className="text-xs text-gray-400">
          선택지를 클릭하여 대화를 진행하세요
        </div>
      </div>

      {/* messages */}
      <div ref={scrollRef} className="flex-1 overflow-y-auto p-3 space-y-2">
        {messages.map((msg) => (
          <div key={msg.id} className={`flex flex-col ${msg.sender === 'user' ? 'items-end' : msg.sender === 'system' ? 'items-center' : 'items-start'}`}>
            {msg.sender !== 'system' && (
              <span className="text-xs text-gray-400 mb-0.5 px-1">{getSenderLabel(msg.sender)}</span>
            )}
            <div className={`rounded-lg px-3 py-2 text-sm max-w-[85%] whitespace-pre-wrap ${getSenderStyle(msg.sender)}`}>
              {msg.text}
            </div>
          </div>
        ))}
      </div>

      {/* options */}
      {currentOptions.length > 0 && !isComplete && (
        <div className="border-t border-gray-200 p-3 space-y-1.5 bg-gray-50">
          <p className="text-xs text-gray-400 mb-1">응답을 선택하세요:</p>
          {currentOptions.map((opt) => (
            <button
              key={opt.id}
              type="button"
              onClick={() => handleChoice(opt)}
              className="w-full text-left px-3 py-2 rounded border border-gray-300 bg-white text-sm hover:bg-blue-50 hover:border-blue-300 transition-colors"
            >
              <span className="font-medium text-blue-600 mr-2">{opt.id}.</span>
              {opt.text}
            </button>
          ))}
        </div>
      )}

      {/* complete indicator */}
      {isComplete && (
        <div className="border-t border-gray-200 px-3 py-2 bg-green-50 text-center">
          <span className="text-xs text-green-600">대화 완료 ({choices.length}개 선택)</span>
        </div>
      )}
    </div>
  )
}
