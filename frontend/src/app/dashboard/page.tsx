'use client';
import { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAuthStore } from '@/stores/authStore';

export default function DashboardPage() {
  const { user, fetchUser, isLoading, logout } = useAuthStore();
  const router = useRouter();

  useEffect(() => {
    fetchUser();
  }, [fetchUser]);

  useEffect(() => {
    if (!isLoading && !user) {
      router.push('/auth/login');
    }
  }, [user, isLoading, router]);

  if (isLoading || !user) {
    return <div className="flex min-h-screen items-center justify-center">로딩 중...</div>;
  }

  return (
    <main className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-4xl mx-auto">
        <div className="flex justify-between items-center mb-8">
          <h1 className="text-2xl font-bold">업무 경험 현황</h1>
          <button onClick={logout} className="text-sm text-gray-500 hover:text-gray-700">로그아웃</button>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <p className="text-lg">안녕하세요, {user.name}님!</p>
          <p className="text-gray-600 mt-2">프로필을 설정하고 업무를 시작하세요.</p>
        </div>
      </div>
    </main>
  );
}
