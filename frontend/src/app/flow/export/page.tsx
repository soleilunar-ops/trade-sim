'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { useAuthStore } from '@/stores/authStore';
import { api } from '@/lib/api';

interface Chain {
  id: string;
  name: string;
  description: string | null;
  flow_type: string;
  chain_order: number;
  est_time_hours: number | null;
}

interface Task {
  id: string;
  name: string;
  name_detail: string | null;
  part: string;
  chain_order: number;
  part_order: number;
  est_time_min: number | null;
  est_time_max: number | null;
}

export default function ExportFlowPage() {
  const { user, fetchUser, isLoading: authLoading } = useAuthStore();
  const router = useRouter();

  const [chains, setChains] = useState<Chain[]>([]);
  const [selectedChain, setSelectedChain] = useState<Chain | null>(null);
  const [tasks, setTasks] = useState<Task[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    fetchUser();
  }, [fetchUser]);

  useEffect(() => {
    if (!authLoading && !user) {
      router.push('/auth/login');
    }
  }, [user, authLoading, router]);

  useEffect(() => {
    if (!user) return;
    async function loadChains() {
      setIsLoading(true);
      try {
        const allChains: Chain[] = await api.getChains();
        const exportChains = allChains.filter((c) => c.flow_type === 'export');
        setChains(exportChains);
        if (exportChains.length > 0) {
          setSelectedChain(exportChains[0]);
        }
      } catch {
        // ignore
      } finally {
        setIsLoading(false);
      }
    }
    loadChains();
  }, [user]);

  useEffect(() => {
    if (!selectedChain) return;
    async function loadTasks() {
      try {
        const allTasks: Task[] = await api.getTasks({ chain: selectedChain!.id });
        setTasks(allTasks.sort((a, b) => a.part_order - b.part_order));
      } catch {
        // ignore
      }
    }
    loadTasks();
  }, [selectedChain]);

  if (authLoading || !user) {
    return <div className="flex min-h-screen items-center justify-center">로딩 중...</div>;
  }

  return (
    <main className="min-h-screen bg-gray-50">
      <header className="bg-white border-b border-gray-200 px-6 py-4 flex items-center gap-4">
        <button onClick={() => router.push('/dashboard')} className="text-gray-500 hover:text-gray-700">
          &larr; 대시보드
        </button>
        <h1 className="text-xl font-bold">수출 업무 흐름</h1>
      </header>

      <div className="max-w-6xl mx-auto p-6">
        {isLoading ? (
          <div className="text-center py-12 text-gray-400">로딩 중...</div>
        ) : chains.length === 0 ? (
          <div className="text-center py-12 text-gray-400">수출 체인이 없습니다.</div>
        ) : (
          <div className="space-y-6">
            {/* Chain Tabs */}
            <div className="flex gap-2 overflow-x-auto pb-2">
              {chains.map((c) => (
                <button
                  key={c.id}
                  onClick={() => setSelectedChain(c)}
                  className={`px-4 py-2 rounded-lg text-sm font-medium whitespace-nowrap transition ${
                    selectedChain?.id === c.id
                      ? 'bg-blue-600 text-white'
                      : 'bg-white text-gray-700 hover:bg-gray-100'
                  }`}
                >
                  {c.name}
                </button>
              ))}
            </div>

            {/* Chain Info */}
            {selectedChain && (
              <div className="bg-white rounded-lg shadow p-6">
                <h2 className="text-lg font-semibold">{selectedChain.name}</h2>
                {selectedChain.description && (
                  <p className="text-sm text-gray-500 mt-1">{selectedChain.description}</p>
                )}
                {selectedChain.est_time_hours && (
                  <p className="text-xs text-gray-400 mt-1">
                    예상 소요: {selectedChain.est_time_hours}시간
                  </p>
                )}
              </div>
            )}

            {/* Task List */}
            <div className="space-y-2">
              {tasks.map((t, idx) => (
                <Link
                  key={t.id}
                  href={`/task/${t.id}/work`}
                  className="flex items-center bg-white rounded-lg shadow p-4 hover:shadow-md transition group"
                >
                  <div className="w-8 h-8 rounded-full bg-blue-100 text-blue-600 flex items-center justify-center text-sm font-bold shrink-0">
                    {idx + 1}
                  </div>
                  <div className="ml-4 flex-1 min-w-0">
                    <p className="font-medium group-hover:text-blue-600 truncate">{t.name}</p>
                    {t.name_detail && (
                      <p className="text-sm text-gray-500 truncate">{t.name_detail}</p>
                    )}
                  </div>
                  <div className="ml-4 text-xs text-gray-400 shrink-0">
                    {t.est_time_min && t.est_time_max
                      ? `${t.est_time_min}~${t.est_time_max}분`
                      : ''}
                  </div>
                </Link>
              ))}
              {tasks.length === 0 && (
                <p className="text-center py-8 text-gray-400">이 체인에 등록된 태스크가 없습니다.</p>
              )}
            </div>
          </div>
        )}
      </div>
    </main>
  );
}
