const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8001';

class ApiClient {
  private getToken(): string | null {
    if (typeof window === 'undefined') return null;
    return localStorage.getItem('access_token');
  }

  private async request<T>(path: string, options: RequestInit = {}): Promise<T> {
    const token = this.getToken();
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
      ...((options.headers as Record<string, string>) || {}),
    };
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    let res: Response;
    try {
      res = await fetch(`${API_BASE}${path}`, { ...options, headers });
    } catch {
      // 네트워크 에러
      const { showToast } = await import('@/components/common/Toast');
      showToast('네트워크 오류. 연결을 확인해주세요', 'error');
      throw new Error('Network Error');
    }

    if (!res.ok) {
      const error = await res.json().catch(() => ({ detail: 'Unknown error' }));
      const msg = error.detail || `HTTP ${res.status}`;

      if (res.status === 401) {
        // 토큰 만료/무효 → 로그인 페이지
        if (typeof window !== 'undefined') {
          localStorage.removeItem('access_token');
          window.location.href = '/auth/login';
        }
      } else if (res.status === 403) {
        const { showToast } = await import('@/components/common/Toast');
        showToast('접근 권한이 없습니다', 'error');
      } else if (res.status === 404) {
        // 404는 호출측에서 처리할 수 있도록 throw만
      } else if (res.status >= 500) {
        const { showToast } = await import('@/components/common/Toast');
        showToast('서버 오류. 잠시 후 다시 시도해주세요', 'error');
      }

      throw new Error(msg);
    }

    return res.json();
  }

  // Auth
  async register(email: string, password: string, name: string) {
    return this.request<{ access_token: string; refresh_token: string }>('/api/auth/register', {
      method: 'POST',
      body: JSON.stringify({ email, password, name }),
    });
  }

  async login(email: string, password: string) {
    return this.request<{ access_token: string; refresh_token: string }>('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });
  }

  async getMe() {
    return this.request<{ id: string; email: string; name: string; is_premium: boolean }>('/api/auth/me');
  }

  // Profile
  async getProfiles() {
    return this.request<any[]>('/api/profile/');
  }

  async createProfile(data: { profile_name: string; tier: string; career_level: string; industry?: string }) {
    return this.request<any>('/api/profile/', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async updateProfile(profileId: string, data: any) {
    return this.request<any>(`/api/profile/${profileId}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  }

  async activateProfile(profileId: string) {
    return this.request<any>(`/api/profile/${profileId}/activate`, {
      method: 'PUT',
    });
  }

  async getProfileProgress(profileId: string) {
    return this.request<any>(`/api/profile/${profileId}/progress`);
  }

  async getProfileStats(profileId: string) {
    return this.request<any>(`/api/profile/${profileId}/stats`);
  }

  async getChainProgress(profileId: string) {
    return this.request<any>(`/api/profile/${profileId}/chain-progress`);
  }

  async getPartScores(profileId: string) {
    return this.request<any>(`/api/profile/${profileId}/part-scores`);
  }

  async getPortfolioSettings() {
    return this.request<any>('/api/reports/portfolio-settings');
  }

  async updatePortfolioSettings(sections: any[]) {
    return this.request<any>('/api/reports/portfolio-settings', {
      method: 'PUT',
      body: JSON.stringify({ sections }),
    });
  }

  async downloadPortfolioPdf(profileId: string) {
    const token = this.getToken();
    const headers: Record<string, string> = {};
    if (token) headers['Authorization'] = `Bearer ${token}`;
    const res = await fetch(`${API_BASE}/api/reports/portfolio-pdf?profile_id=${profileId}`, {
      method: 'POST',
      headers,
    });
    if (!res.ok) throw new Error('PDF 다운로드 실패');
    return res.blob();
  }

  // Tasks
  async getTaskDetail(taskId: string) {
    return this.request<any>(`/api/tasks/${taskId}`);
  }

  // Tasks
  async getTasks(filters?: { chain?: string; part?: string; is_advanced?: boolean }) {
    const params = new URLSearchParams();
    if (filters?.chain) params.set('chain', filters.chain);
    if (filters?.part) params.set('part', filters.part);
    if (filters?.is_advanced !== undefined) params.set('is_advanced', String(filters.is_advanced));
    const qs = params.toString();
    return this.request<any[]>(`/api/tasks/${qs ? `?${qs}` : ''}`);
  }

  // Chains
  async getChains() {
    return this.request<any[]>('/api/chains/');
  }

  async getChainTasks(chainId: string) {
    return this.request<any[]>(`/api/chains/${chainId}/tasks`);
  }

  // Scenarios
  async getScenarios(taskId: string, tier?: string, careerLevel?: string) {
    const params = new URLSearchParams();
    if (tier) params.set('tier', tier);
    if (careerLevel) params.set('career_level', careerLevel);
    const qs = params.toString();
    return this.request<any[]>(`/api/scenarios/${taskId}${qs ? `?${qs}` : ''}`);
  }

  // Submit
  async getTaskResult(resultId: string) {
    return this.request<any>(`/api/submit/${resultId}/ai-status`);
  }

  // External Data
  async getHsCodes(params: { level?: string; parent?: string; search?: string }) {
    const qs = new URLSearchParams();
    if (params.level) qs.set('level', params.level);
    if (params.parent) qs.set('parent', params.parent);
    if (params.search) qs.set('search', params.search);
    const q = qs.toString();
    return this.request<{ count: number; items: any[] }>(`/api/external/hs-codes${q ? `?${q}` : ''}`);
  }
}

export const api = new ApiClient();
