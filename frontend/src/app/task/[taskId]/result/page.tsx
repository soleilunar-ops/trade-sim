'use client';

import { useEffect, useState } from 'react';
import { useParams, useRouter, useSearchParams } from 'next/navigation';
import Link from 'next/link';
import { useAuthStore } from '@/stores/authStore';
import { api } from '@/lib/api';

const GRADE_STYLES: Record<string, { bg: string; text: string; label: string }> = {
  A: { bg: 'bg-green-100', text: 'text-green-800', label: '우수' },
  B: { bg: 'bg-blue-100', text: 'text-blue-800', label: '양호' },
  C: { bg: 'bg-yellow-100', text: 'text-yellow-800', label: '보통' },
  D: { bg: 'bg-red-100', text: 'text-red-800', label: '미흡' },
};

interface SubmitResult {
  result_id: string;
  grade: string;
  total_score: number;
  feedback: string;
  error_summary: {
    missing: number;
    format: number;
    incorrect: number;
    total: number;
  };
  needs_revision: boolean;
  ai_status: string;
  score_summary: {
    total_score: number;
    max_score: number;
    scored_count: number;
    total_count: number;
    critical_missing: number;
    major_errors: number;
  };
}

export default function TaskResultPage() {
  const params = useParams();
  const searchParams = useSearchParams();
  const router = useRouter();
  const { user, fetchUser, isLoading: authLoading } = useAuthStore();
  const taskId = params.taskId as string;

  const [result, setResult] = useState<SubmitResult | null>(null);
  const [aiStatus, setAiStatus] = useState<string>('skipped');
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    fetchUser();
  }, [fetchUser]);

  useEffect(() => {
    if (!authLoading && !user) {
      router.push('/auth/login');
    }
  }, [user, authLoading, router]);

  // Load result from sessionStorage (set by submit flow)
  useEffect(() => {
    if (!user) return;
    setIsLoading(true);
    try {
      const stored = sessionStorage.getItem(`result_${taskId}`);
      if (stored) {
        const parsed: SubmitResult = JSON.parse(stored);
        setResult(parsed);
        setAiStatus(parsed.ai_status);
      }
    } catch {
      // ignore
    } finally {
      setIsLoading(false);
    }
  }, [user, taskId]);

  // AI status polling
  useEffect(() => {
    if (!result || aiStatus !== 'pending') return;
    let attempts = 0;
    const intervals = [3000, 5000, 10000];

    function poll() {
      const delay = intervals[Math.min(attempts, intervals.length - 1)];
      setTimeout(async () => {
        try {
          const res = await api.getTaskResult(result!.result_id);
          setAiStatus(res.ai_status);
          if (res.ai_status === 'pending' || res.ai_status === 'processing') {
            attempts++;
            if (attempts < 10) poll();
          }
        } catch {
          // stop polling on error
        }
      }, delay);
    }
    poll();
  }, [result, aiStatus]);

  if (authLoading || !user) {
    return <div className="flex min-h-screen items-center justify-center">로딩 중...</div>;
  }

  if (isLoading) {
    return <div className="flex min-h-screen items-center justify-center text-gray-400">결과 로딩 중...</div>;
  }

  if (!result) {
    return (
      <main className="flex min-h-screen flex-col items-center justify-center gap-4">
        <p className="text-gray-500">제출 결과가 없습니다.</p>
        <Link href={`/task/${taskId}/work`} className="text-blue-600 hover:underline text-sm">
          태스크로 돌아가기
        </Link>
      </main>
    );
  }

  const gradeStyle = GRADE_STYLES[result.grade] || GRADE_STYLES.D;

  return (
    <main className="min-h-screen bg-gray-50">
      <header className="bg-white border-b border-gray-200 px-6 py-4 flex items-center gap-4">
        <button onClick={() => router.push('/dashboard')} className="text-gray-500 hover:text-gray-700">
          &larr; 대시보드
        </button>
        <h1 className="text-xl font-bold">결과 확인 — {taskId}</h1>
      </header>

      <div className="max-w-3xl mx-auto p-6 space-y-6">
        {/* Grade Card */}
        <div className={`rounded-lg shadow p-8 text-center ${gradeStyle.bg}`}>
          <p className={`text-6xl font-bold ${gradeStyle.text}`}>{result.grade}</p>
          <p className={`text-lg mt-2 ${gradeStyle.text}`}>{gradeStyle.label}</p>
          <p className="text-2xl font-semibold mt-4 text-gray-800">
            {result.total_score}점
          </p>
        </div>

        {/* Score Summary */}
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-lg font-semibold mb-4">채점 요약</h2>
          <div className="grid grid-cols-2 md:grid-cols-3 gap-4 text-center">
            <div>
              <p className="text-2xl font-bold text-gray-800">
                {result.score_summary.scored_count}/{result.score_summary.total_count}
              </p>
              <p className="text-xs text-gray-500">채점 항목</p>
            </div>
            <div>
              <p className="text-2xl font-bold text-gray-800">
                {result.score_summary.total_score}/{result.score_summary.max_score}
              </p>
              <p className="text-xs text-gray-500">총점</p>
            </div>
            <div>
              <p className="text-2xl font-bold text-red-600">
                {result.error_summary.total}
              </p>
              <p className="text-xs text-gray-500">오류 합계</p>
            </div>
          </div>

          {result.error_summary.total > 0 && (
            <div className="mt-4 pt-4 border-t border-gray-100 flex gap-4 justify-center text-sm">
              {result.error_summary.missing > 0 && (
                <span className="text-red-600">미입력 {result.error_summary.missing}</span>
              )}
              {result.error_summary.format > 0 && (
                <span className="text-orange-600">형식오류 {result.error_summary.format}</span>
              )}
              {result.error_summary.incorrect > 0 && (
                <span className="text-yellow-600">오답 {result.error_summary.incorrect}</span>
              )}
            </div>
          )}
        </div>

        {/* Feedback */}
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-lg font-semibold mb-3">피드백</h2>
          <p className="text-gray-700 whitespace-pre-line">{result.feedback}</p>
          {result.needs_revision && (
            <div className="mt-4 p-3 bg-yellow-50 rounded-lg text-sm text-yellow-800">
              재제출이 권장됩니다.
            </div>
          )}
        </div>

        {/* AI Status */}
        {result.ai_status !== 'skipped' && (
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-lg font-semibold mb-3">AI 평가</h2>
            <div className="flex items-center gap-2">
              {aiStatus === 'pending' || aiStatus === 'processing' ? (
                <>
                  <div className="animate-spin w-4 h-4 border-2 border-blue-300 border-t-blue-600 rounded-full" />
                  <span className="text-sm text-gray-500">AI 평가 진행 중...</span>
                </>
              ) : aiStatus === 'completed' ? (
                <span className="text-sm text-green-600">AI 평가 완료</span>
              ) : (
                <span className="text-sm text-red-500">AI 평가 실패</span>
              )}
            </div>
          </div>
        )}

        {/* Actions */}
        <div className="flex gap-4 justify-center">
          <Link
            href={`/task/${taskId}/work`}
            className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition text-sm"
          >
            재도전
          </Link>
          <Link
            href="/dashboard"
            className="px-6 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 transition text-sm"
          >
            대시보드
          </Link>
        </div>
      </div>
    </main>
  );
}
