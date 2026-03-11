'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { useAuthStore } from '@/stores/authStore';
import { api } from '@/lib/api';

interface Profile {
  id: string;
  profile_name: string;
  tier: string;
  career_level: string;
  is_active: boolean;
}

interface Progress {
  task_id: string;
  best_grade: string | null;
  attempt_count: number;
}

interface ProfileProgress {
  profile: Profile;
  total_tasks: number;
  completed_tasks: number;
  progress: Progress[];
}

const TIER_LABELS: Record<string, string> = {
  ncs: 'NCS',
  small_corp: '중소기업',
  large_corp: '대기업',
};

const CAREER_LABELS: Record<string, string> = {
  staff: '사원',
  senior: '주임/대리',
  manager: '과장 이상',
};

const GRADE_COLORS: Record<string, string> = {
  A: 'bg-green-100 text-green-800',
  B: 'bg-blue-100 text-blue-800',
  C: 'bg-yellow-100 text-yellow-800',
  D: 'bg-red-100 text-red-800',
};

export default function DashboardPage() {
  const { user, fetchUser, isLoading: authLoading, logout } = useAuthStore();
  const router = useRouter();

  const [profiles, setProfiles] = useState<Profile[]>([]);
  const [progressData, setProgressData] = useState<ProfileProgress | null>(null);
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
    async function loadData() {
      setIsLoading(true);
      try {
        const profileList = await api.getProfiles();
        setProfiles(profileList);
        const active = profileList.find((p: Profile) => p.is_active);
        if (active) {
          const prog = await api.getProfileProgress(active.id);
          setProgressData(prog);
        }
      } catch {
        // ignore
      } finally {
        setIsLoading(false);
      }
    }
    loadData();
  }, [user]);

  if (authLoading || !user) {
    return <div className="flex min-h-screen items-center justify-center">로딩 중...</div>;
  }

  const activeProfile = profiles.find((p) => p.is_active);
  const gradeDistribution = progressData
    ? progressData.progress.reduce(
        (acc, p) => {
          if (p.best_grade) acc[p.best_grade] = (acc[p.best_grade] || 0) + 1;
          return acc;
        },
        {} as Record<string, number>,
      )
    : {};

  const completionRate = progressData
    ? progressData.total_tasks > 0
      ? Math.round((progressData.completed_tasks / progressData.total_tasks) * 100)
      : 0
    : 0;

  return (
    <main className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 px-6 py-4 flex items-center justify-between">
        <h1 className="text-xl font-bold">업무 경험 현황</h1>
        <div className="flex items-center gap-4">
          <span className="text-sm text-gray-600">{user.name}</span>
          <button onClick={logout} className="text-sm text-gray-500 hover:text-gray-700">
            로그아웃
          </button>
        </div>
      </header>

      <div className="max-w-6xl mx-auto p-6 space-y-6">
        {/* Profile Section */}
        <section className="bg-white rounded-lg shadow p-6">
          <h2 className="text-lg font-semibold mb-4">활성 프로필</h2>
          {activeProfile ? (
            <div className="flex items-center gap-4">
              <div className="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center text-blue-600 font-bold text-lg">
                {activeProfile.profile_name[0]}
              </div>
              <div>
                <p className="font-medium">{activeProfile.profile_name}</p>
                <p className="text-sm text-gray-500">
                  {TIER_LABELS[activeProfile.tier] || activeProfile.tier} / {CAREER_LABELS[activeProfile.career_level] || activeProfile.career_level}
                </p>
              </div>
            </div>
          ) : (
            <p className="text-gray-500">프로필을 생성해 주세요.</p>
          )}
        </section>

        {/* Stats */}
        {progressData && (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="bg-white rounded-lg shadow p-6 text-center">
              <p className="text-3xl font-bold text-blue-600">{progressData.completed_tasks}</p>
              <p className="text-sm text-gray-500 mt-1">완료 태스크</p>
            </div>
            <div className="bg-white rounded-lg shadow p-6 text-center">
              <p className="text-3xl font-bold text-blue-600">{completionRate}%</p>
              <p className="text-sm text-gray-500 mt-1">진행률 ({progressData.completed_tasks}/{progressData.total_tasks})</p>
            </div>
            <div className="bg-white rounded-lg shadow p-6">
              <p className="text-sm text-gray-500 mb-2 text-center">등급 분포</p>
              <div className="flex justify-center gap-2">
                {['A', 'B', 'C', 'D'].map((g) => (
                  <span key={g} className={`px-3 py-1 rounded-full text-sm font-medium ${GRADE_COLORS[g]}`}>
                    {g}: {gradeDistribution[g] || 0}
                  </span>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* Navigation Cards */}
        <section className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Link
            href="/flow/export"
            className="bg-white rounded-lg shadow p-6 hover:shadow-md transition group"
          >
            <h3 className="text-lg font-semibold group-hover:text-blue-600">수출 업무</h3>
            <p className="text-sm text-gray-500 mt-2">수출 체인별 업무 흐름을 경험합니다.</p>
          </Link>
          <Link
            href="/flow/import"
            className="bg-white rounded-lg shadow p-6 hover:shadow-md transition group"
          >
            <h3 className="text-lg font-semibold group-hover:text-blue-600">수입 업무</h3>
            <p className="text-sm text-gray-500 mt-2">수입 체인별 업무 흐름을 경험합니다.</p>
          </Link>
        </section>

        {/* Recent Progress */}
        {progressData && progressData.progress.length > 0 && (
          <section className="bg-white rounded-lg shadow p-6">
            <h2 className="text-lg font-semibold mb-4">최근 진행 현황</h2>
            <div className="space-y-2">
              {progressData.progress.slice(0, 10).map((p) => (
                <Link
                  key={p.task_id}
                  href={`/task/${p.task_id}/work`}
                  className="flex items-center justify-between p-3 rounded hover:bg-gray-50 transition"
                >
                  <span className="text-sm font-medium">{p.task_id}</span>
                  <div className="flex items-center gap-3">
                    <span className="text-xs text-gray-500">{p.attempt_count}회 시도</span>
                    {p.best_grade && (
                      <span className={`px-2 py-0.5 rounded text-xs font-medium ${GRADE_COLORS[p.best_grade]}`}>
                        {p.best_grade}
                      </span>
                    )}
                  </div>
                </Link>
              ))}
            </div>
          </section>
        )}

        {isLoading && (
          <div className="text-center py-8 text-gray-400">데이터 로딩 중...</div>
        )}
      </div>
    </main>
  );
}
