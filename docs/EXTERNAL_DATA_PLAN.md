# 외부 데이터 수집 계획

> 각 Phase 시작 전에 필요한 데이터를 수집합니다.
> 수집 완료 시 □ → ✅ 로 변경합니다.

---

## Phase 0 보완: 사전 확정 필요 데이터 (Phase 1 시작 전)

> 이 항목들은 개발 시작 전에 "규칙"과 "구조"를 확정하는 작업입니다.
> 코드 구현이 아니라 문서/JSON 형태의 설계 산출물입니다.

### 채점 규칙 확정
- □ **부분점수 규칙 (scoring_rules.json)**
  - 자체 제작
  - 용도: EvaluationEngine.rule_evaluate()의 채점 기준
  - 내용:
    - text 필드: 정확일치=100%, 오타(편집거리 1~2)=80%, 완전 다름=0%
    - number 필드: 정확=100%, ±1%=90%, ±5%=70%, ±10%=50%, 초과=0%
    - date 필드: 정확=100%, ±1일=80%, ±7일=50%, 초과=0%
    - select 필드: 정확=100%, 오답=0%
    - calculated 필드: number 규칙 적용
    - HS코드: 10단위=100%, 6단위=80%, 4단위=50%, 2단위=20%
  - 저장 위치: backend/data/tasks/scoring_rules.json

- □ **등급 기준 (grade_rules.json)**
  - 자체 제작
  - 용도: EvaluationEngine.calc_grade()의 등급 결정 기준
  - 내용:
    - A등급: 90%+ (전체 필드 정확, 경미 오류 1개 이하)
    - B등급: 75~89% (경미 오류 2~3개)
    - C등급: 60~74% (중대 오류 1개 또는 경미 오류 4개+)
    - D등급: 60% 미만 (중대 오류 2개+ 또는 필수필드 누락)
  - 저장 위치: backend/data/tasks/grade_rules.json

### 시나리오 검증 도구 설계
- □ **시나리오 validator 사양서 (validator_spec.md)**
  - 자체 제작
  - 용도: 167개 시나리오 JSON의 오류를 자동으로 잡는 도구의 설계 문서
  - 검증 항목:
    - answer_keys의 모든 field_key가 task_fields에 존재하는지
    - feedbacks에 normal/minor_error/major_error가 모두 있는지
    - events의 분기 트리가 유효한지 (끊긴 노드 없음)
    - reference_docs의 문서 타입이 유효한지
    - 같은 태스크의 여러 시나리오가 동일한 task_specific_data 구조를 갖는지
  - 구현 시점: Phase 2에서 Python 스크립트로 구현
  - 저장 위치: docs/validator_spec.md

### 거래 데이터(trade_data) 스키마 정의
- □ **trade_data 스키마 (trade_data_schema.json)**
  - 자체 제작
  - 용도: 체인 모드에서 태스크 간 데이터가 전달될 때의 공통 형식
  - 내용: 최상위 키(pi, contract, ci, pl, bl, export_declaration 등)와 각 키의 주요 하위 필드 정의
  - 수출 체인2+3의 구체적 field_mappings 포함 (CI→PL, CI→BL, CI→수출신고서)
  - 저장 위치: backend/data/tasks/trade_data_schema.json
  - 확정 시점: 해당 Phase 시작 전 (수출 체인은 Phase 3 전, 수입 체인은 Phase 5 전)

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
