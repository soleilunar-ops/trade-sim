'use client';
import { Suspense, useEffect, useState } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import { useAuthStore } from '@/stores/authStore';

function CallbackHandler() {
  const [error, setError] = useState<string | null>(null);
  const router = useRouter();
  const searchParams = useSearchParams();
  const { fetchUser } = useAuthStore();

  useEffect(() => {
    const token = searchParams.get('token');
    const errorMsg = searchParams.get('error');

    if (errorMsg) {
      setError(errorMsg);
      setTimeout(() => router.push(`/auth/login?error=${encodeURIComponent(errorMsg)}`), 2000);
      return;
    }

    if (!token) {
      setError('인증 토큰이 없습니다');
      setTimeout(() => router.push('/auth/login?error=인증 토큰이 없습니다'), 2000);
      return;
    }

    // 토큰 저장 후 사용자 정보 조회
    localStorage.setItem('access_token', token);
    fetchUser()
      .then(() => {
        router.push('/dashboard');
      })
      .catch(() => {
        setError('사용자 정보를 불러올 수 없습니다');
        setTimeout(() => router.push('/auth/login?error=사용자 정보를 불러올 수 없습니다'), 2000);
      });
  }, [searchParams, fetchUser, router]);

  return (
    <div className="text-center">
      {error ? (
        <>
          <p className="text-red-600 text-lg mb-2">{error}</p>
          <p className="text-gray-500 text-sm">로그인 페이지로 이동합니다...</p>
        </>
      ) : (
        <>
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto mb-4" />
          <p className="text-gray-600">로그인 처리 중...</p>
        </>
      )}
    </div>
  );
}

export default function OAuthCallbackPage() {
  return (
    <main className="flex min-h-screen items-center justify-center bg-gray-50">
      <Suspense fallback={
        <div className="text-center">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto mb-4" />
          <p className="text-gray-600">로그인 처리 중...</p>
        </div>
      }>
        <CallbackHandler />
      </Suspense>
    </main>
  );
}
