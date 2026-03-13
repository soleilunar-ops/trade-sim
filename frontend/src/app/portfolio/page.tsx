'use client';

import { useEffect, useState, useCallback } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { useAuthStore } from '@/stores/authStore';
import { api } from '@/lib/api';
import {
  RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar,
  ResponsiveContainer,
} from 'recharts';

interface Profile {
  id: string;
  profile_name: string;
  tier: string;
  career_level: string;
  is_active: boolean;
}

interface SectionConfig {
  type: string;
  title: string;
  show_grade?: boolean;
  max_items?: number;
}

const TIER_LABELS: Record<string, string> = { ncs: 'NCS', small_corp: '중소기업', large_corp: '대기업' };
const CAREER_LABELS: Record<string, string> = { staff: '사원', senior: '주임/대리', manager: '과장 이상' };
const GRADE_BG: Record<string, string> = {
  A: 'bg-green-100 text-green-800', B: 'bg-blue-100 text-blue-800',
  C: 'bg-yellow-100 text-yellow-800', D: 'bg-red-100 text-red-800',
};

const DEFAULT_SECTIONS: SectionConfig[] = [
  { type: 'summary', title: '업무 경험 요약' },
  { type: 'task_list', title: '수행한 업무 목록', show_grade: true },
  { type: 'skill_radar', title: '역량 분포' },
  { type: 'best_works', title: '우수 결과물', max_items: 3 },
];

export default function PortfolioPage() {
  const { user, fetchUser, isLoading: authLoading } = useAuthStore();
  const router = useRouter();

  const [profile, setProfile] = useState<Profile | null>(null);
  const [sections, setSections] = useState<SectionConfig[]>(DEFAULT_SECTIONS);
  const [enabledTypes, setEnabledTypes] = useState<Set<string>>(new Set(DEFAULT_SECTIONS.map(s => s.type)));
  const [stats, setStats] = useState<any>(null);
  const [parts, setParts] = useState<any[]>([]);
  const [progress, setProgress] = useState<any[]>([]);
  const [pdfLoading, setPdfLoading] = useState(false);
  const [saveMsg, setSaveMsg] = useState('');
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => { fetchUser(); }, [fetchUser]);
  useEffect(() => {
    if (!authLoading && !user) router.push('/auth/login');
  }, [user, authLoading, router]);

  const loadData = useCallback(async () => {
    if (!user) return;
    setIsLoading(true);
    try {
      const [profileList, settingsData] = await Promise.all([
        api.getProfiles(),
        api.getPortfolioSettings(),
      ]);
      const active = profileList.find((p: Profile) => p.is_active);
      setProfile(active || null);

      if (settingsData?.sections) {
        setSections(settingsData.sections);
        setEnabledTypes(new Set(settingsData.sections.map((s: SectionConfig) => s.type)));
      }

      if (active) {
        const [statsData, partData, progData] = await Promise.all([
          api.getProfileStats(active.id),
          api.getPartScores(active.id),
          api.getProfileProgress(active.id),
        ]);
        setStats(statsData);
        setParts(partData.parts || []);
        setProgress(progData.progress || []);
      }
    } catch { /* ignore */ } finally {
      setIsLoading(false);
    }
  }, [user]);

  useEffect(() => { loadData(); }, [loadData]);

  const toggleSection = (type: string) => {
    setEnabledTypes(prev => {
      const next = new Set(prev);
      if (next.has(type)) next.delete(type); else next.add(type);
      return next;
    });
  };

  const saveSections = async () => {
    const active = sections.filter(s => enabledTypes.has(s.type));
    try {
      await api.updatePortfolioSettings(active);
      setSaveMsg('저장 완료');
      setTimeout(() => setSaveMsg(''), 2000);
    } catch {
      setSaveMsg('저장 실패');
    }
  };

  const handlePdfDownload = async () => {
    if (!profile) return;
    setPdfLoading(true);
    try {
      const blob = await api.downloadPortfolioPdf(profile.id);
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      const date = new Date().toISOString().slice(0, 10);
      a.download = `portfolio_${profile.profile_name}_${date}.pdf`;
      a.click();
      URL.revokeObjectURL(url);
    } catch { alert('PDF 다운로드에 실패했습니다.'); }
    finally { setPdfLoading(false); }
  };

  if (authLoading || !user) {
    return <div className="flex min-h-screen items-center justify-center text-slate-400">로딩 중...</div>;
  }

  const radarData = parts.map((p: any) => ({ subject: p.part_name, score: p.average_score, fullMark: 100 }));
  const completedTasks = progress.filter((p: any) => p.best_grade);

  return (
    <main className="min-h-screen bg-slate-50">
      <header className="bg-white border-b border-slate-200 px-6 py-4 flex items-center justify-between">
        <h1 className="text-xl font-bold text-slate-800">포트폴리오</h1>
        <div className="flex items-center gap-4 text-sm">
          <Link href="/dashboard" className="text-slate-500 hover:text-slate-700">대시보드</Link>
          <Link href="/settings" className="text-slate-500 hover:text-slate-700">설정</Link>
        </div>
      </header>

      <div className="max-w-5xl mx-auto p-6 space-y-6">
        {isLoading ? (
          <div className="text-center py-16 text-slate-400">로딩 중...</div>
        ) : !profile ? (
          <div className="bg-white rounded-xl shadow-sm border p-8 text-center">
            <p className="text-slate-500">활성 프로필이 없습니다.</p>
          </div>
        ) : (
          <>
            {/* 섹션 설정 */}
            <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
              <h2 className="text-base font-semibold text-slate-800 mb-3">포함 섹션 선택</h2>
              <div className="flex flex-wrap gap-4">
                {DEFAULT_SECTIONS.map(s => (
                  <label key={s.type} className="flex items-center gap-2 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={enabledTypes.has(s.type)}
                      onChange={() => toggleSection(s.type)}
                      className="w-4 h-4 rounded border-slate-300"
                    />
                    <span className="text-sm text-slate-700">{s.title}</span>
                  </label>
                ))}
              </div>
              <div className="flex items-center gap-3 mt-4">
                <button onClick={saveSections} className="px-4 py-2 bg-slate-700 text-white text-sm rounded-lg hover:bg-slate-800">
                  섹션 저장
                </button>
                <button onClick={handlePdfDownload} disabled={pdfLoading} className="px-4 py-2 bg-blue-600 text-white text-sm rounded-lg hover:bg-blue-700 disabled:opacity-50">
                  {pdfLoading ? '생성 중...' : 'PDF 다운로드'}
                </button>
                {saveMsg && <span className="text-sm text-green-600">{saveMsg}</span>}
              </div>
            </div>

            {/* 미리보기 */}
            <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-8 space-y-8" id="portfolio-preview">
              {/* 헤더 */}
              <div className="text-center border-b-2 border-blue-500 pb-5">
                <h2 className="text-2xl font-bold text-slate-800">무역 실무 포트폴리오</h2>
                <p className="text-sm text-slate-400 mt-1">Trade Practice Portfolio</p>
              </div>

              {/* 프로필 요약 */}
              {enabledTypes.has('summary') && (
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 bg-slate-50 rounded-lg p-5">
                  <div className="text-center">
                    <p className="text-xs text-slate-400">이름</p>
                    <p className="text-lg font-bold text-slate-800">{user.name}</p>
                  </div>
                  <div className="text-center">
                    <p className="text-xs text-slate-400">프로필</p>
                    <p className="text-lg font-bold text-slate-800">{TIER_LABELS[profile.tier]} × {CAREER_LABELS[profile.career_level]}</p>
                  </div>
                  <div className="text-center">
                    <p className="text-xs text-slate-400">완료 업무</p>
                    <p className="text-lg font-bold text-blue-600">{stats?.completed_tasks || 0} / {stats?.total_tasks || 44}</p>
                  </div>
                  <div className="text-center">
                    <p className="text-xs text-slate-400">평균 점수</p>
                    <p className="text-lg font-bold text-blue-600">{stats?.average_score || 0}점 ({stats?.average_grade || '-'})</p>
                  </div>
                </div>
              )}

              {/* 역량 분포 */}
              {enabledTypes.has('skill_radar') && (
                <div>
                  <h3 className="text-lg font-semibold text-slate-800 mb-3 border-b-2 border-blue-500 pb-2">역량 분포</h3>
                  {radarData.some((d: any) => d.score > 0) ? (
                    <div className="flex justify-center">
                      <ResponsiveContainer width={400} height={300}>
                        <RadarChart data={radarData}>
                          <PolarGrid stroke="#E2E8F0" />
                          <PolarAngleAxis dataKey="subject" tick={{ fontSize: 12, fill: '#64748B' }} />
                          <PolarRadiusAxis angle={30} domain={[0, 100]} tick={{ fontSize: 10 }} />
                          <Radar dataKey="score" stroke="#3B82F6" fill="#3B82F6" fillOpacity={0.2} />
                        </RadarChart>
                      </ResponsiveContainer>
                    </div>
                  ) : (
                    <p className="text-sm text-slate-400 text-center py-8">업무 수행 후 표시됩니다</p>
                  )}
                </div>
              )}

              {/* 수행 업무 목록 */}
              {enabledTypes.has('task_list') && (
                <div>
                  <h3 className="text-lg font-semibold text-slate-800 mb-3 border-b-2 border-blue-500 pb-2">수행 업무 상세</h3>
                  {completedTasks.length > 0 ? (
                    <>
                      <table className="w-full text-sm">
                        <thead>
                          <tr className="bg-slate-800 text-white">
                            <th className="py-2 px-3 text-left">No</th>
                            <th className="py-2 px-3 text-left">태스크</th>
                            <th className="py-2 px-3 text-center">등급</th>
                            <th className="py-2 px-3 text-center">시도</th>
                          </tr>
                        </thead>
                        <tbody>
                          {completedTasks.map((p: any, i: number) => (
                            <tr key={p.task_id} className={i % 2 === 0 ? 'bg-white' : 'bg-slate-50'}>
                              <td className="py-2 px-3">{i + 1}</td>
                              <td className="py-2 px-3">{p.task_id}</td>
                              <td className="py-2 px-3 text-center">
                                <span className={`px-2 py-0.5 rounded text-xs font-semibold ${GRADE_BG[p.best_grade]}`}>
                                  {p.best_grade}
                                </span>
                              </td>
                              <td className="py-2 px-3 text-center text-slate-400">{p.attempt_count}회</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                      <div className="flex justify-center gap-4 mt-4">
                        {['A', 'B', 'C', 'D'].map(g => {
                          const count = completedTasks.filter((p: any) => p.best_grade === g).length;
                          return (
                            <div key={g} className="text-center px-4 py-2 bg-slate-50 rounded-lg">
                              <p className="text-xs text-slate-400">{g}등급</p>
                              <p className={`text-lg font-bold ${g === 'A' ? 'text-green-600' : g === 'B' ? 'text-blue-600' : g === 'C' ? 'text-amber-500' : 'text-red-500'}`}>{count}</p>
                            </div>
                          );
                        })}
                      </div>
                    </>
                  ) : (
                    <p className="text-sm text-slate-400 text-center py-8">아직 완료된 업무가 없습니다</p>
                  )}
                </div>
              )}

              {/* 우수 결과물 */}
              {enabledTypes.has('best_works') && (
                <div>
                  <h3 className="text-lg font-semibold text-slate-800 mb-3 border-b-2 border-blue-500 pb-2">우수 업무 결과물</h3>
                  {completedTasks.filter((p: any) => p.best_grade === 'A').length > 0 ? (
                    <div className="space-y-3">
                      {completedTasks.filter((p: any) => p.best_grade === 'A').slice(0, 3).map((p: any, i: number) => (
                        <div key={p.task_id} className="bg-green-50 border border-green-200 rounded-lg p-4">
                          <p className="font-semibold text-green-800">[{i + 1}] {p.task_id} — A등급</p>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p className="text-sm text-slate-400 text-center py-8">A등급 결과물이 생성되면 표시됩니다</p>
                  )}
                </div>
              )}

              {/* 푸터 */}
              <div className="text-center text-xs text-slate-300 pt-4 border-t">
                무역 실무 시뮬레이터 — Trade Practice Simulator
              </div>
            </div>
          </>
        )}
      </div>
    </main>
  );
}
