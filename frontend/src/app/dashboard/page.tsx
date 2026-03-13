'use client';

import { useEffect, useState, useCallback } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { useAuthStore } from '@/stores/authStore';
import { api } from '@/lib/api';
import {
  PieChart, Pie, Cell, Tooltip, Legend,
  RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar,
  ResponsiveContainer,
} from 'recharts';
import Skeleton from '@/components/common/Skeleton';
import EmptyState from '@/components/common/EmptyState';

// ─── 타입 ───

interface Profile {
  id: string;
  profile_name: string;
  tier: string;
  career_level: string;
  is_active: boolean;
}

interface Stats {
  total_tasks: number;
  completed_tasks: number;
  average_score: number;
  average_grade: string;
  grade_distribution: Record<string, number>;
  total_time_spent: number;
  a_grade_count: number;
}

interface ChainItem {
  chain_id: string;
  chain_name: string;
  total: number;
  completed: number;
}

interface PartItem {
  part_name: string;
  average_score: number;
  task_count: number;
}

// ─── 상수 ───

const TIER_LABELS: Record<string, string> = {
  ncs: 'NCS', small_corp: '중소기업', large_corp: '대기업',
};
const CAREER_LABELS: Record<string, string> = {
  staff: '사원', senior: '주임/대리', manager: '과장 이상',
};
const GRADE_COLORS: Record<string, string> = {
  A: '#22C55E', B: '#3B82F6', C: '#F59E0B', D: '#EF4444',
};
const GRADE_BG: Record<string, string> = {
  A: 'bg-green-100 text-green-800',
  B: 'bg-blue-100 text-blue-800',
  C: 'bg-yellow-100 text-yellow-800',
  D: 'bg-red-100 text-red-800',
};

// ─── 메인 ───

export default function DashboardPage() {
  const { user, fetchUser, isLoading: authLoading, logout } = useAuthStore();
  const router = useRouter();

  const [profiles, setProfiles] = useState<Profile[]>([]);
  const [stats, setStats] = useState<Stats | null>(null);
  const [chains, setChains] = useState<ChainItem[]>([]);
  const [parts, setParts] = useState<PartItem[]>([]);
  const [recentProgress, setRecentProgress] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [pdfLoading, setPdfLoading] = useState(false);

  useEffect(() => { fetchUser(); }, [fetchUser]);

  useEffect(() => {
    if (!authLoading && !user) router.push('/auth/login');
  }, [user, authLoading, router]);

  const loadData = useCallback(async () => {
    if (!user) return;
    setIsLoading(true);
    try {
      const profileList = await api.getProfiles();
      setProfiles(profileList);
      const active = profileList.find((p: Profile) => p.is_active);
      if (!active) { setIsLoading(false); return; }

      const [statsData, chainData, partData, progData] = await Promise.all([
        api.getProfileStats(active.id),
        api.getChainProgress(active.id),
        api.getPartScores(active.id),
        api.getProfileProgress(active.id),
      ]);
      setStats(statsData);
      setChains(chainData.chains || []);
      setParts(partData.parts || []);
      setRecentProgress(progData.progress?.slice(0, 5) || []);
    } catch {
      // 에러 시 기본값 유지
    } finally {
      setIsLoading(false);
    }
  }, [user]);

  useEffect(() => { loadData(); }, [loadData]);

  const handlePdfDownload = async () => {
    const active = profiles.find(p => p.is_active);
    if (!active) return;
    setPdfLoading(true);
    try {
      const blob = await api.downloadPortfolioPdf(active.id);
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `portfolio_${user?.name || 'user'}.pdf`;
      a.click();
      URL.revokeObjectURL(url);
    } catch {
      alert('PDF 다운로드에 실패했습니다.');
    } finally {
      setPdfLoading(false);
    }
  };

  if (authLoading || !user) {
    return <div className="flex min-h-screen items-center justify-center text-slate-400">로딩 중...</div>;
  }

  const activeProfile = profiles.find(p => p.is_active);

  // 등급 분포 차트 데이터
  const gradeData = stats
    ? Object.entries(stats.grade_distribution)
        .filter(([, v]) => v > 0)
        .map(([name, value]) => ({ name, value }))
    : [];

  // 레이더 차트 데이터
  const radarData = parts.map(p => ({
    subject: p.part_name,
    score: p.average_score,
    fullMark: 100,
  }));

  // 다음 추천 태스크 (미완료 중 첫 번째)
  const nextChain = chains.find(c => c.completed < c.total);

  return (
    <main className="min-h-screen bg-slate-50">
      {/* Header */}
      <header className="bg-white border-b border-slate-200 px-6 py-4 flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-slate-800">업무 경험 현황</h1>
          {activeProfile && (
            <p className="text-sm text-slate-500 mt-0.5">
              {activeProfile.profile_name} · {TIER_LABELS[activeProfile.tier]} × {CAREER_LABELS[activeProfile.career_level]}
            </p>
          )}
        </div>
        <div className="flex items-center gap-4 text-sm">
          <Link href="/portfolio" className="text-slate-500 hover:text-slate-700">포트폴리오</Link>
          <Link href="/settings" className="text-slate-500 hover:text-slate-700">설정</Link>
          <span className="text-slate-600">{user.name}</span>
          <button onClick={logout} className="text-slate-400 hover:text-slate-600 transition">
            로그아웃
          </button>
        </div>
      </header>

      <div className="max-w-7xl mx-auto p-6 space-y-6">
        {isLoading ? (
          <div className="space-y-6">
            <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
              {[1,2,3,4].map(i => <Skeleton key={i} variant="card" height="100px" />)}
            </div>
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <Skeleton variant="chart" height="300px" className="lg:col-span-2" />
              <Skeleton variant="chart" height="300px" />
            </div>
          </div>
        ) : !activeProfile ? (
          <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-8">
            <EmptyState
              icon="👤"
              title="프로필을 만들어 업무를 시작하세요"
              description="프로필을 먼저 생성한 후 무역 업무를 경험할 수 있습니다."
              actionLabel="설정으로 이동"
              onAction={() => router.push('/settings')}
            />
          </div>
        ) : (
          <>
            {/* [1] 전체 현황 카드 */}
            <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
              <StatCard
                label="완료 업무"
                value={`${stats?.completed_tasks || 0}/${stats?.total_tasks || 44}`}
                sub={`${stats ? Math.round((stats.completed_tasks / stats.total_tasks) * 100) : 0}%`}
                color="blue"
              />
              <StatCard
                label="평균 등급"
                value={stats?.average_grade || '-'}
                sub={`${stats?.average_score || 0}점`}
                color="indigo"
              />
              <StatCard
                label="A등급"
                value={`${stats?.a_grade_count || 0}개`}
                sub="최고 성과"
                color="green"
              />
              <StatCard
                label="수행 시간"
                value={`${stats?.total_time_spent || 0}분`}
                sub={`약 ${Math.round((stats?.total_time_spent || 0) / 60)}시간`}
                color="amber"
              />
            </div>

            {/* [2] 체인 진행 + [3] 등급 분포 */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              {/* 체인별 진행 */}
              <div className="lg:col-span-2 bg-white rounded-xl shadow-sm border border-slate-200 p-6">
                <h2 className="text-base font-semibold text-slate-800 mb-4">체인별 진행 현황</h2>
                <div className="space-y-3">
                  {chains.map(c => (
                    <div key={c.chain_id}>
                      <div className="flex items-center justify-between text-sm mb-1">
                        <span className="text-slate-600 truncate mr-2">{c.chain_name}</span>
                        <span className="text-slate-400 whitespace-nowrap">{c.completed}/{c.total}</span>
                      </div>
                      <div className="w-full bg-slate-100 rounded-full h-2">
                        <div
                          className="h-2 rounded-full transition-all"
                          style={{
                            width: `${c.total > 0 ? (c.completed / c.total) * 100 : 0}%`,
                            backgroundColor: c.completed === c.total && c.total > 0 ? '#22C55E' : '#3B82F6',
                          }}
                        />
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* 등급 분포 PieChart */}
              <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
                <h2 className="text-base font-semibold text-slate-800 mb-4">등급 분포</h2>
                {gradeData.length > 0 ? (
                  <ResponsiveContainer width="100%" height={220}>
                    <PieChart>
                      <Pie
                        data={gradeData}
                        dataKey="value"
                        nameKey="name"
                        cx="50%"
                        cy="50%"
                        outerRadius={80}
                        label={({ name, value }) => `${name}: ${value}`}
                      >
                        {gradeData.map(entry => (
                          <Cell key={entry.name} fill={GRADE_COLORS[entry.name]} />
                        ))}
                      </Pie>
                      <Tooltip />
                      <Legend />
                    </PieChart>
                  </ResponsiveContainer>
                ) : (
                  <div className="flex items-center justify-center h-[220px] text-slate-400 text-sm">
                    아직 완료된 업무가 없습니다
                  </div>
                )}
              </div>
            </div>

            {/* [4] 레이더 + [5] 최근 이력 */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* 파트별 역량 RadarChart */}
              <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
                <h2 className="text-base font-semibold text-slate-800 mb-4">파트별 역량</h2>
                {radarData.some(d => d.score > 0) ? (
                  <ResponsiveContainer width="100%" height={280}>
                    <RadarChart data={radarData}>
                      <PolarGrid stroke="#E2E8F0" />
                      <PolarAngleAxis dataKey="subject" tick={{ fontSize: 12, fill: '#64748B' }} />
                      <PolarRadiusAxis angle={30} domain={[0, 100]} tick={{ fontSize: 10 }} />
                      <Radar
                        dataKey="score"
                        stroke="#3B82F6"
                        fill="#3B82F6"
                        fillOpacity={0.2}
                      />
                      <Tooltip />
                    </RadarChart>
                  </ResponsiveContainer>
                ) : (
                  <div className="flex items-center justify-center h-[280px] text-slate-400 text-sm">
                    업무 수행 후 역량 분포가 표시됩니다
                  </div>
                )}
              </div>

              {/* 최근 수행 이력 */}
              <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
                <h2 className="text-base font-semibold text-slate-800 mb-4">최근 수행 이력</h2>
                {recentProgress.length > 0 ? (
                  <div className="space-y-2">
                    {recentProgress.map((p: any) => (
                      <Link
                        key={p.task_id}
                        href={`/task/${p.task_id}/work`}
                        className="flex items-center justify-between p-3 rounded-lg hover:bg-slate-50 transition border border-slate-100"
                      >
                        <span className="text-sm font-medium text-slate-700">{p.task_id}</span>
                        <div className="flex items-center gap-2">
                          <span className="text-xs text-slate-400">{p.attempt_count}회</span>
                          {p.best_grade && (
                            <span className={`px-2 py-0.5 rounded text-xs font-semibold ${GRADE_BG[p.best_grade]}`}>
                              {p.best_grade}
                            </span>
                          )}
                        </div>
                      </Link>
                    ))}
                  </div>
                ) : (
                  <div className="flex items-center justify-center h-[200px] text-slate-400 text-sm">
                    아직 수행 이력이 없습니다
                  </div>
                )}
              </div>
            </div>

            {/* [6] 빠른 시작 + [7] 포트폴리오 */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* 빠른 시작 */}
              <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
                <h2 className="text-base font-semibold text-slate-800 mb-3">빠른 시작</h2>
                {stats?.completed_tasks === stats?.total_tasks && (stats?.total_tasks ?? 0) > 0 ? (
                  <p className="text-green-600 font-medium">모든 업무를 완료했습니다!</p>
                ) : nextChain ? (
                  <div>
                    <p className="text-sm text-slate-600 mb-3">
                      다음 추천: <span className="font-medium">{nextChain.chain_name}</span>
                      <span className="text-slate-400 ml-2">({nextChain.completed}/{nextChain.total})</span>
                    </p>
                    <Link
                      href={`/flow/${nextChain.chain_id.includes('import') ? 'import' : 'export'}`}
                      className="inline-block px-4 py-2 bg-blue-600 text-white text-sm rounded-lg hover:bg-blue-700 transition"
                    >
                      시작하기
                    </Link>
                  </div>
                ) : (
                  <p className="text-sm text-slate-500">프로필을 선택한 후 업무를 시작하세요.</p>
                )}
              </div>

              {/* 포트폴리오 */}
              <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
                <h2 className="text-base font-semibold text-slate-800 mb-3">포트폴리오</h2>
                <p className="text-sm text-slate-500 mb-3">수행한 업무 결과를 PDF로 다운로드합니다.</p>
                <button
                  onClick={handlePdfDownload}
                  disabled={pdfLoading}
                  className="inline-block px-4 py-2 bg-slate-700 text-white text-sm rounded-lg hover:bg-slate-800 transition disabled:opacity-50"
                >
                  {pdfLoading ? '생성 중...' : 'PDF 다운로드'}
                </button>
              </div>
            </div>

            {/* [8] 모드 바로가기 */}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <Link
                href="/flow/export"
                className="bg-white rounded-xl shadow-sm border border-slate-200 p-5 hover:shadow-md transition group text-center"
              >
                <div className="text-2xl mb-2">📦</div>
                <h3 className="font-semibold text-slate-700 group-hover:text-blue-600">수출 업무</h3>
                <p className="text-xs text-slate-400 mt-1">수출 체인별 업무 흐름</p>
              </Link>
              <Link
                href="/flow/import"
                className="bg-white rounded-xl shadow-sm border border-slate-200 p-5 hover:shadow-md transition group text-center"
              >
                <div className="text-2xl mb-2">🚢</div>
                <h3 className="font-semibold text-slate-700 group-hover:text-blue-600">수입 업무</h3>
                <p className="text-xs text-slate-400 mt-1">수입 체인별 업무 흐름</p>
              </Link>
              <Link
                href="/flow/common"
                className="bg-white rounded-xl shadow-sm border border-slate-200 p-5 hover:shadow-md transition group text-center"
              >
                <div className="text-2xl mb-2">📋</div>
                <h3 className="font-semibold text-slate-700 group-hover:text-blue-600">공통 업무</h3>
                <p className="text-xs text-slate-400 mt-1">이메일·환율·이슈 등</p>
              </Link>
            </div>
          </>
        )}
      </div>
    </main>
  );
}

// ─── 서브 컴포넌트 ───

function StatCard({ label, value, sub, color }: {
  label: string; value: string; sub: string; color: string;
}) {
  const colorMap: Record<string, string> = {
    blue: 'text-blue-600',
    indigo: 'text-indigo-600',
    green: 'text-green-600',
    amber: 'text-amber-600',
  };
  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-5">
      <p className="text-xs text-slate-400 uppercase tracking-wide">{label}</p>
      <p className={`text-2xl font-bold mt-1 ${colorMap[color] || 'text-slate-800'}`}>{value}</p>
      <p className="text-xs text-slate-400 mt-1">{sub}</p>
    </div>
  );
}
