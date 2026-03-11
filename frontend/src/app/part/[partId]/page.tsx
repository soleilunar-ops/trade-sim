'use client';

import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import Link from 'next/link';
import { useAuthStore } from '@/stores/authStore';
import { api } from '@/lib/api';

interface Task {
  id: string;
  name: string;
  name_detail: string | null;
  description: string | null;
  part: string;
  chain: string;
  part_order: number;
  is_advanced: boolean;
  est_time_min: number | null;
  est_time_max: number | null;
}

const PART_LABELS: Record<string, string> = {
  contract: '계약',
  logistics: '물류',
  customs: '통관',
  payment: '결제',
  docs: '서류',
  common: '공통',
};

export default function PartPage() {
  const params = useParams();
  const router = useRouter();
  const { user, fetchUser, isLoading: authLoading } = useAuthStore();
  const partId = params.partId as string;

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
    async function loadTasks() {
      setIsLoading(true);
      try {
        const allTasks: Task[] = await api.getTasks({ part: partId });
        setTasks(allTasks.sort((a, b) => a.part_order - b.part_order));
      } catch {
        // ignore
      } finally {
        setIsLoading(false);
      }
    }
    loadTasks();
  }, [user, partId]);

  if (authLoading || !user) {
    return <div className="flex min-h-screen items-center justify-center">로딩 중...</div>;
  }

  const partLabel = PART_LABELS[partId] || partId;

  return (
    <main className="min-h-screen bg-gray-50">
      <header className="bg-white border-b border-gray-200 px-6 py-4 flex items-center gap-4">
        <button onClick={() => router.push('/dashboard')} className="text-gray-500 hover:text-gray-700">
          &larr; 대시보드
        </button>
        <h1 className="text-xl font-bold">{partLabel} 파트 태스크</h1>
      </header>

      <div className="max-w-4xl mx-auto p-6">
        {isLoading ? (
          <div className="text-center py-12 text-gray-400">로딩 중...</div>
        ) : tasks.length === 0 ? (
          <div className="text-center py-12 text-gray-400">이 파트에 등록된 태스크가 없습니다.</div>
        ) : (
          <div className="space-y-3">
            {tasks.map((t) => (
              <Link
                key={t.id}
                href={`/task/${t.id}/work`}
                className="block bg-white rounded-lg shadow p-5 hover:shadow-md transition group"
              >
                <div className="flex items-center justify-between">
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center gap-2">
                      <p className="font-medium group-hover:text-blue-600 truncate">{t.name}</p>
                      {t.is_advanced && (
                        <span className="px-2 py-0.5 bg-purple-100 text-purple-700 text-xs rounded-full shrink-0">
                          심화
                        </span>
                      )}
                    </div>
                    {t.name_detail && (
                      <p className="text-sm text-gray-500 mt-1 truncate">{t.name_detail}</p>
                    )}
                    {t.description && (
                      <p className="text-xs text-gray-400 mt-1 line-clamp-2">{t.description}</p>
                    )}
                  </div>
                  <div className="ml-4 text-xs text-gray-400 shrink-0">
                    {t.est_time_min && t.est_time_max
                      ? `${t.est_time_min}~${t.est_time_max}분`
                      : ''}
                  </div>
                </div>
              </Link>
            ))}
          </div>
        )}
      </div>
    </main>
  );
}
