'use client';

import { useEffect, useState, useCallback } from 'react';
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

const TIER_LABELS: Record<string, string> = { ncs: 'NCS', small_corp: '중소기업', large_corp: '대기업' };
const CAREER_LABELS: Record<string, string> = { staff: '사원', senior: '주임/대리', manager: '과장 이상' };

export default function SettingsPage() {
  const { user, fetchUser, isLoading: authLoading, logout } = useAuthStore();
  const router = useRouter();

  const [profiles, setProfiles] = useState<Profile[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [activating, setActivating] = useState<string | null>(null);
  const [showNewProfile, setShowNewProfile] = useState(false);
  const [newName, setNewName] = useState('');
  const [newTier, setNewTier] = useState('ncs');
  const [newCareer, setNewCareer] = useState('staff');
  const [creating, setCreating] = useState(false);

  useEffect(() => { fetchUser(); }, [fetchUser]);
  useEffect(() => {
    if (!authLoading && !user) router.push('/auth/login');
  }, [user, authLoading, router]);

  const loadProfiles = useCallback(async () => {
    if (!user) return;
    setIsLoading(true);
    try {
      const list = await api.getProfiles();
      setProfiles(list);
    } catch { /* ignore */ } finally {
      setIsLoading(false);
    }
  }, [user]);

  useEffect(() => { loadProfiles(); }, [loadProfiles]);

  const handleActivate = async (profileId: string) => {
    setActivating(profileId);
    try {
      await api.activateProfile(profileId);
      await loadProfiles();
    } catch { /* ignore */ } finally {
      setActivating(null);
    }
  };

  const handleCreate = async () => {
    if (!newName.trim()) return;
    setCreating(true);
    try {
      await api.createProfile({
        profile_name: newName.trim(),
        tier: newTier,
        career_level: newCareer,
      });
      setShowNewProfile(false);
      setNewName('');
      await loadProfiles();
    } catch { alert('프로필 생성에 실패했습니다.'); }
    finally { setCreating(false); }
  };

  const handleLogout = () => {
    logout();
    router.push('/auth/login');
  };

  if (authLoading || !user) {
    return <div className="flex min-h-screen items-center justify-center text-slate-400">로딩 중...</div>;
  }

  const activeProfile = profiles.find(p => p.is_active);

  return (
    <main className="min-h-screen bg-slate-50">
      <header className="bg-white border-b border-slate-200 px-6 py-4 flex items-center justify-between">
        <h1 className="text-xl font-bold text-slate-800">설정</h1>
        <div className="flex items-center gap-4 text-sm">
          <Link href="/dashboard" className="text-slate-500 hover:text-slate-700">대시보드</Link>
          <Link href="/portfolio" className="text-slate-500 hover:text-slate-700">포트폴리오</Link>
        </div>
      </header>

      <div className="max-w-3xl mx-auto p-6 space-y-6">
        {/* 프로필 관리 */}
        <section className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
          <h2 className="text-base font-semibold text-slate-800 mb-4">프로필 관리</h2>
          {isLoading ? (
            <p className="text-sm text-slate-400">로딩 중...</p>
          ) : (
            <div className="space-y-3">
              {profiles.map(p => (
                <div key={p.id} className={`flex items-center justify-between p-3 rounded-lg border ${p.is_active ? 'border-blue-300 bg-blue-50' : 'border-slate-200'}`}>
                  <div>
                    <p className="font-medium text-slate-700">
                      {p.profile_name}
                      {p.is_active && <span className="ml-2 text-xs text-blue-600 font-semibold">활성</span>}
                    </p>
                    <p className="text-xs text-slate-400">{TIER_LABELS[p.tier]} × {CAREER_LABELS[p.career_level]}</p>
                  </div>
                  {!p.is_active && (
                    <button
                      onClick={() => handleActivate(p.id)}
                      disabled={activating === p.id}
                      className="px-3 py-1.5 text-xs bg-slate-100 text-slate-600 rounded-lg hover:bg-slate-200 disabled:opacity-50"
                    >
                      {activating === p.id ? '전환 중...' : '활성화'}
                    </button>
                  )}
                </div>
              ))}

              {!showNewProfile ? (
                <button
                  onClick={() => setShowNewProfile(true)}
                  className="w-full py-2 border-2 border-dashed border-slate-300 rounded-lg text-sm text-slate-400 hover:border-blue-400 hover:text-blue-500 transition"
                >
                  + 새 프로필 만들기
                </button>
              ) : (
                <div className="border border-slate-200 rounded-lg p-4 space-y-3">
                  <input
                    value={newName}
                    onChange={e => setNewName(e.target.value)}
                    placeholder="프로필 이름"
                    className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm"
                  />
                  <div className="grid grid-cols-2 gap-3">
                    <select value={newTier} onChange={e => setNewTier(e.target.value)} className="px-3 py-2 border border-slate-200 rounded-lg text-sm">
                      <option value="ncs">NCS</option>
                      <option value="large_corp">대기업</option>
                      <option value="small_corp">중소기업</option>
                    </select>
                    <select value={newCareer} onChange={e => setNewCareer(e.target.value)} className="px-3 py-2 border border-slate-200 rounded-lg text-sm">
                      <option value="staff">사원</option>
                      <option value="senior">주임/대리</option>
                      <option value="manager">과장 이상</option>
                    </select>
                  </div>
                  <div className="flex gap-2">
                    <button onClick={handleCreate} disabled={creating} className="px-4 py-2 bg-blue-600 text-white text-sm rounded-lg hover:bg-blue-700 disabled:opacity-50">
                      {creating ? '생성 중...' : '생성'}
                    </button>
                    <button onClick={() => setShowNewProfile(false)} className="px-4 py-2 text-sm text-slate-500 hover:text-slate-700">
                      취소
                    </button>
                  </div>
                </div>
              )}
            </div>
          )}
        </section>

        {/* 계정 정보 */}
        <section className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
          <h2 className="text-base font-semibold text-slate-800 mb-4">계정 정보</h2>
          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-sm text-slate-500">이메일</span>
              <span className="text-sm text-slate-700">{user.email}</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-slate-500">이름</span>
              <span className="text-sm text-slate-700">{user.name}</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-slate-500">로그인 방식</span>
              <span className="text-sm text-slate-700">이메일</span>
            </div>
          </div>
        </section>

        {/* 앱 설정 */}
        <section className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
          <h2 className="text-base font-semibold text-slate-800 mb-4">앱 설정</h2>
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-slate-700">가이드 기본값</p>
                <p className="text-xs text-slate-400">업무 시작 시 가이드 표시 여부</p>
              </div>
              <span className="text-sm text-slate-500">ON (고정)</span>
            </div>
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-slate-700">자동저장 간격</p>
                <p className="text-xs text-slate-400">양식 작성 중 자동 저장</p>
              </div>
              <span className="text-sm text-slate-500">30초</span>
            </div>
          </div>
        </section>

        {/* 로그아웃 */}
        <button
          onClick={handleLogout}
          className="w-full py-3 bg-white rounded-xl shadow-sm border border-red-200 text-red-500 font-medium hover:bg-red-50 transition"
        >
          로그아웃
        </button>
      </div>
    </main>
  );
}
