'use client';

import { useEffect, useState, useCallback } from 'react';

type ToastType = 'success' | 'error' | 'warning' | 'info';

interface ToastMessage {
  id: number;
  message: string;
  type: ToastType;
}

const TYPE_STYLES: Record<ToastType, string> = {
  success: 'bg-green-600',
  error: 'bg-red-600',
  warning: 'bg-amber-500',
  info: 'bg-blue-600',
};

let toastId = 0;
const listeners: Set<(msg: ToastMessage) => void> = new Set();

export function showToast(message: string, type: ToastType = 'info') {
  const msg: ToastMessage = { id: ++toastId, message, type };
  listeners.forEach(fn => fn(msg));
}

export default function ToastContainer() {
  const [toasts, setToasts] = useState<ToastMessage[]>([]);

  const addToast = useCallback((msg: ToastMessage) => {
    setToasts(prev => [...prev, msg]);
    setTimeout(() => {
      setToasts(prev => prev.filter(t => t.id !== msg.id));
    }, 4000);
  }, []);

  useEffect(() => {
    listeners.add(addToast);
    return () => { listeners.delete(addToast); };
  }, [addToast]);

  if (toasts.length === 0) return null;

  return (
    <div className="fixed top-4 right-4 z-50 space-y-2">
      {toasts.map(t => (
        <div
          key={t.id}
          className={`${TYPE_STYLES[t.type]} text-white px-4 py-3 rounded-lg shadow-lg text-sm max-w-xs animate-in slide-in-from-right`}
        >
          {t.message}
        </div>
      ))}
    </div>
  );
}
