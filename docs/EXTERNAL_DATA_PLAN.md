# 외부 데이터 수집 계획

> 각 Phase 시작 전에 필요한 데이터를 수집합니다.
> 수집 완료 시 □ → ✅ 로 변경합니다.

---

## Phase 1에서 필요 (시딩용 기초 데이터)

### 태스크/체인 정의 데이터 (자체 제작)
- □ 44개 태스크 정의 JSON (tasks 테이블 시딩용)
- □ 14개 체인 정의 JSON (chains + chain_tasks 시딩용)
- □ 20개 이메일 하위태스크 JSON (sub_tasks 시딩용)
- □ 7종 보고서 양식 JSON (report_templates 시딩용)
- □ 태스크 간 데이터 흐름 JSON (task_data_flows 시딩용)

> 이 데이터는 PROJECT_SPECIFICATION과 SYSTEM_ARCHITECTURE 문서를 기반으로 AI가 생성합니다.

---

## Phase 3 시작 전 필요 (수출 체인2+3: 서류선적+통관, 9개 태스크)

### 관세청 데이터
- □ **수출신고서 양식 + 기재요령 PDF**
  - 출처: 관세청 (https://www.customs.go.kr)
  - 용도: T09 수출신고서 작성 — 40개 필드 정의
  - 비용: 무료
  - 수집 방법: 관세청 홈페이지 > 정보공개 > 수출신고서 기재요령 PDF 다운로드

- □ **HS코드 관세율표 DB (Excel)**
  - 출처: 관세청 관세법령정보포털 (https://unipass.customs.go.kr/clip/index.do)
  - 용도: T07 HS코드 확인 — TreePanel 데이터 (12,462 소호)
  - 비용: 무료
  - 수집 방법: 관세법령정보포털 > 세율/품목분류 > 관세율표 다운로드 (Excel)
  - 데이터 구조: 류(2단위) → 호(4단위) → 소호(6단위) → HSK(10단위)

### KITA 표준양식
- □ **CI (Commercial Invoice) 표준양식**
  - 출처: KITA (https://www.kita.net) 또는 자체 제작
  - 용도: T01 CI 작성 — 약 15개 필드 정의
  - 비용: 무료

- □ **PL (Packing List) 표준양식**
  - 출처: KITA 또는 자체 제작
  - 용도: T02 PL 작성

- □ **S/I (Shipping Instruction) 양식**
  - 출처: 포워더 표준양식 참고 자체 제작
  - 용도: T03 S/I 작성

- □ **B/L (Bill of Lading) 양식**
  - 출처: 선사 표준양식 참고 자체 제작
  - 용도: T05 B/L Draft 확인 — ComparePanel 데이터

### B/L 오류 설계
- □ **B/L 의도적 오류 목록 설계**
  - 자체 제작 (DEVELOPMENT_NOTES §1 Phase 3 참조)
  - 오류 유형: Consignee 이름 오타, HS코드 불일치, 수량 불일치, 날짜 오류 등
  - 사원급 힌트 포함 설계

---

## Phase 4 시작 전 필요 (수출 체인1+4+5 + 이메일, 15개 태스크)

### FTA 데이터
- □ **FTA포털 PSR (품목별 원산지기준) DB**
  - 출처: FTA포털 (https://www.fta.go.kr, okfta)
  - 용도: T15 PSR 판정 — CTC/RVC 판정 기준
  - 비용: 무료
  - 규모: 21개 FTA, 100,000+ PSR

### 환급 데이터
- □ **관세청 간이정액환급률표 (Excel)**
  - 출처: 관세청
  - 용도: T20 관세환급 — 환급액 계산
  - 비용: 무료

### 이메일 시나리오
- □ **20개 상황별 이메일 시나리오 설계**
  - 자체 제작
  - 용도: T21 무역 영문이메일

### AI 평가
- □ **AI 첨삭 프롬프트(루브릭) 설계**
  - 자체 제작 (DEVELOPMENT_NOTES §1 Phase 4 참조)
  - 기준: 문법 30% / 용어 30% / 톤 20% / 완성도 20%

### 리디자인 태스크
- □ **리디자인 6개 태스크 변경 후 Step-by-Step 재작성**
  - 자체 제작 (DEVELOPMENT_NOTES §3.5 참조)

---

## Phase 5 시작 전 필요 (수입+공통, 23개 태스크)

### 관세청 데이터
- □ **수입신고서 양식 + 기재요령 PDF**
  - 출처: 관세청
  - 용도: T26 수입신고서 — 40+ 필드 정의
  - 비용: 무료

- □ **과세가격 결정 로직 정리**
  - 출처: 관세법 제30~35조 (법제처)
  - 용도: T26 과세가격 계산

### 보험 데이터
- □ **ICC A/B/C 보험약관 요약**
  - 출처: 적하보험 관련 공개 자료
  - 용도: T31 화물 검수 (보험청구)

---

## 상시 필요 (외부 API)

### 한국은행 환율 API
- □ **API 키 발급**
  - 출처: 한국은행 경제통계시스템 (https://ecos.bok.or.kr)
  - 용도: CacheManager — 환율 데이터 캐싱 (하루 1회)
  - 비용: 무료
  - 수집 시점: Phase 2 (외부 API 캐싱 구현 시)

---

## 데이터 저장 위치

| 데이터 유형 | 저장 위치 | 형식 |
|---|---|---|
| 태스크/체인 정의 | backend/data/tasks/ | JSON |
| 레이아웃 정의 | backend/data/layouts/ | JSON |
| 시나리오 | backend/data/scenarios/ | JSON |
| HS코드 DB | backend/data/external/hs_codes/ | CSV/JSON |
| 환율 캐시 | DB (external_data_cache 테이블) | JSONB |
| FTA PSR | backend/data/external/fta_psr/ | CSV/JSON |
| 환급률표 | backend/data/external/tariff_refund/ | CSV/JSON |
| 양식 템플릿 | backend/data/templates/ | JSON |
