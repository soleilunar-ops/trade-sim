# 무역 실무 시뮬레이터 — 개발 시 고려사항 v1.1

> 이 문서는 아키텍처 확정 후 실제 개발 과정에서 참고해야 할 사항들입니다.
> 지금 결정하지 않아도 되지만, 해당 기능을 구현할 때 반드시 읽어야 합니다.

---

## 1. Phase별 시작 전 확인사항

### Phase 3 시작 전 (수출 체인2+3, 9개 태스크)
- □ CI 작성의 필드 목록(약 15개)을 확정해야 함. 참조: 무역시뮬레이터_전체기능_상세명세서_FINAL.xlsx의 CI 행
- □ 수출신고서의 40개 필드를 관세청 기재요령에서 추출해야 함. 출처: 관세청 수출신고서 기재요령 PDF (무료)
- □ B/L Draft에 삽입할 "의도적 오류"를 설계해야 함. 오류 유형: Consignee 이름 오타, HS코드 불일치, 수량 불일치, 날짜 오류 등
- □ HS코드 TreePanel에 넣을 관세율표 데이터를 관세청 HS DB에서 다운로드해야 함 (12,462소호, Excel 무료)
- □ trade_data_schema.json에 수출 체인2+3의 구체적 하위 필드(ci, pl, bl, export_declaration)를 확정해야 함
- □ 수출 체인2+3의 task_data_flows.field_mappings를 확정해야 함 (CI→PL, CI→BL, CI→수출신고서)

### Phase 4 시작 전 (수출 체인1+4+5 + 이메일, 15개 태스크)
- □ 리디자인 6개 태스크의 변경 후 Step-by-Step을 새로 작성해야 함
- □ AI 바이어 네고 ChatPanel의 대화 시나리오를 설계해야 함 (PI+네고, 클레임)
- □ 이메일 20개 상황별 시나리오를 제작해야 함
- □ AI 첨삭 프롬프트(루브릭)를 설계해야 함: 문법30%/용어30%/톤20%/완성도20%
- □ FTA포털에서 PSR 데이터를 다운로드+캐싱해야 함

### Phase 5 시작 전 (수입+공통, 23개 태스크)
- □ Phase 5의 각 태스크를 Phase 3 수준으로 상세 체크리스트 펼쳐야 함
- □ 수입신고서 40+필드를 관세청 수입신고 기재요령에서 추출해야 함
- □ 과세가격 결정(가산/공제 요소) 로직을 관세법 제30~35조에서 정리해야 함
- □ ICC A/B/C 보험약관 요약을 정리해야 함 (화물 사고 태스크용)

### Phase 6 시작 전 (체인 연결 + 마무리)
- □ 전체 체인의 task_data_flows.field_mappings를 구체적으로 채워야 함
- □ 포트폴리오 PDF 디자인을 확정해야 함
- □ 중간진입 시 default_data를 전체 태스크에 대해 생성해야 함

---

## 2. 기술적 고려사항

### 2.1 ChatPanel (시나리오 선택지 방식)
- ChatPanel은 실시간 AI가 아닌 **미리 만든 선택지** 방식으로 구현
- 바이어/포워더가 제안 → 사용자가 2~3개 선택지 중 택1 → 상대방 반응 → 다음 선택지
- 영어 소통(문장 작성)은 EmailEditorPanel에서 별도 수행
- 네고 판단과 영어 작성을 분리하여 각각에 집중하는 경험 제공
- 선택지 데이터는 scenarios.events에 저장:
  ```json
  {
    "trigger": "nego_start",
    "type": "buyer_nego",
    "text": "바이어: Can you offer 5% discount?",
    "options": [
      {"id": "A", "text": "3% 역제안", "next_event": "nego_counter_3"},
      {"id": "B", "text": "수량 조건부 할인", "next_event": "nego_qty_condition"},
      {"id": "C", "text": "할인 거절", "next_event": "nego_reject"}
    ]
  }
  ```
- 각 선택에 따라 다음 이벤트가 분기되는 트리 구조
- 최종 합의 결과에 따라 수정 PI 작성 + 이메일 발송으로 연결
- ChatPanel을 쓰는 태스크: PI+네고, 클레임 대응, 바이어 팔로업 (3개)
- 비용: 0원 (AI API 호출 없음)

### 2.2 ComparePanel 오류 마킹 UX (확정: 필드 클릭 + 사원급 힌트)
- B/L의 각 필드를 클릭 가능한 영역으로 만들어야 함
- 클릭 시 "정상/오류" 토글 + 오류 시 사유 입력 (자유 텍스트)
- CI/PL의 대응 필드를 나란히 표시하여 시각적 비교 용이하게
- 마킹 완료 후 "Amendment 요청 이메일 작성" 단계로 자연스러운 전환
- **사원급 힌트**: GuidePanel에서 "Consignee, Amount, HS Code 부분을 특히 확인하세요" 안내. 이는 기존 적응형 가이드 시스템을 그대로 활용 (추가 개발 불필요)
- **대리급+**: 힌트 없이 전체 필드에서 직접 찾기
- 오류 마킹 데이터 구조:
  ```json
  {
    "marked_errors": [
      {"field": "consignee", "status": "error", "reason": "CI에는 Trading인데 Trade로 되어있음"},
      {"field": "hs_code", "status": "normal"},
      {"field": "quantity", "status": "normal"}
    ],
    "unmarked_fields": ["shipper", "amount", "port_of_loading"]
  }
  ```
- 채점: 의도적 오류 N개 중 발견한 수 + 오탐(정상을 오류로 마킹) 감점

### 2.3 TreePanel (HS코드 관세율표)
- 관세율표는 류(2단위) → 호(4단위) → 소호(6단위) → HSK(10단위)의 4계층 트리
- 12,462개 노드를 한번에 로딩하면 느림 → lazy loading (펼칠 때 하위 로딩)
- 검색 기능 필요: 키워드로 HS코드 또는 품명 검색
- 선택한 코드를 FormPanel의 hs_code 필드에 자동 입력

### 2.4 CalcPanel 계산 로직
- FTA RVC 계산: RVC = (FOB - 비원산지재료) / FOB × 100
- 관세 계산: 과세가격 × 세율 (관세율표에서 조회)
- 환율 환산: 금액 × 당일 환율 (캐시 데이터)
- Demurrage: 구간별 요율 (1~3일: $50, 4~7일: $100, 8일~: $150 등)
- 모든 계산 결과는 소수점 처리 규칙을 통일해야 함 (원 단위 절사? 반올림?)

### 2.5 자동저장 구현
```typescript
// 자동저장 구현 방식
// 1. Zustand persist: formData가 변경될 때마다 localStorage에 저장
// 2. 서버 동기화: 30초마다 PUT /sessions/{id}/draft
// 3. 복원: 페이지 로드 시 localStorage 먼저 확인 → 없으면 서버에서 가져오기
// 4. 충돌: localStorage와 서버 데이터가 다르면 최신 것(updated_at 기준) 사용
```

### 2.6 모바일 반응형 기준
- 화면 너비 1024px 이상: 데스크톱 레이아웃 (패널 분할)
- 화면 너비 768~1023px: 태블릿 (2분할)
- 화면 너비 767px 이하: 모바일 (탭 전환)
- Tailwind 기준: md: 이상 = 데스크톱, 미만 = 모바일

### 2.7 비동기 AI 평가 폴링
```
사용자 제출 → 즉시 1~2단계 결과 표시 → ai_status: "processing"
  ↓
프론트에서 3초마다 GET /submit/{result_id}/ai-status 호출
  ↓
ai_status가 "completed"로 변경되면:
  - AI 코멘트 + 최종 등급 표시
  - 폴링 중단
  - "AI 평가가 완료되었습니다" 토스트 알림
```
폴링 최대 횟수: 20회 (60초). 60초 내 완료 안 되면 "AI 평가가 지연되고 있습니다. 나중에 확인하세요" 표시.

### 2.8 외부 API 캐시 동기화 스케줄러
```python
# APScheduler 사용
from apscheduler.schedulers.asyncio import AsyncIOScheduler

scheduler = AsyncIOScheduler()

# 환율: 매일 새벽 3시
scheduler.add_job(sync_exchange_rates, 'cron', hour=3)

# HS코드: 매월 1일 새벽 4시
scheduler.add_job(sync_hs_codes, 'cron', day=1, hour=4)

# FTA PSR: 매 분기 첫날
scheduler.add_job(sync_fta_psr, 'cron', month='1,4,7,10', day=1, hour=5)

scheduler.start()
```

### 2.9 채점 규칙 (v1.1 추가)
채점 엔진 구현 시 반드시 참조해야 할 파일:
- `backend/data/tasks/scoring_rules.json` — 필드 유형별 부분점수 규칙
- `backend/data/tasks/grade_rules.json` — 점수→등급 매핑

**부분점수 적용 순서**:
1. 필드의 `field_type`을 확인 (text/number/date/select/calculated)
2. scoring_rules.json에서 해당 타입의 허용 범위 조회
3. 사용자 입력값과 answer_keys의 정답을 비교
4. 허용 범위에 따라 0~100% 점수 부여
5. 전체 필드의 가중 평균 → 총점

**등급 결정 순서**:
1. 총점 계산
2. grade_rules.json에서 점수 구간 조회
3. 필수필드 누락 체크 → 누락 시 D등급 강제
4. 중대 오류 수 체크 → 조건에 따라 등급 상한 적용

**피드백 연결**:
- A등급 → feedbacks.normal
- B등급 → feedbacks.minor_error
- C/D등급 → feedbacks.major_error

### 2.10 시나리오 Validator (v1.1 추가)
167개 시나리오 JSON의 오류를 자동으로 잡는 도구. Phase 2에서 구현.

**검증 항목**:
1. answer_keys의 모든 field_key가 해당 태스크의 task_fields에 존재하는지
2. feedbacks에 normal, minor_error, major_error가 모두 있는지
3. events의 분기 트리가 유효한지 (모든 next_event가 실제 존재하는 event를 가리키는지)
4. reference_docs의 문서 타입이 유효한지 (PI, CONTRACT, PO, LC 등)
5. 같은 task_id를 가진 시나리오들의 task_specific_data가 동일한 키 구조를 갖는지
6. scenario_text에 금지 용어("학습", "실습", "훈련")가 없는지

**실행 방식**:
```bash
# 단일 시나리오 검증
docker-compose exec backend python -m scripts.validate_scenario data/scenarios/CI_001_ncs_staff.json

# 전체 시나리오 일괄 검증
docker-compose exec backend python -m scripts.validate_all_scenarios
```

**CI 연동**: GitHub Actions에서 시나리오 파일 변경 시 자동 실행.

### 2.11 거래 데이터(trade_data) 스키마 (v1.1 추가)
체인 모드에서 태스크 간 데이터 전달 시 `trade_sessions.trade_data`의 키 구조.

**최상위 키 (확정)**:
```json
{
  "trade_id": "EXP-001",
  "meta": { "buyer", "product", "hs_code", "quantity", "unit_price", "incoterms", "payment" },
  "pi": { },
  "contract": { },
  "ci": { },
  "pl": { },
  "si": { },
  "clp": { },
  "bl": { },
  "export_declaration": { },
  "import_declaration": { },
  "co": { },
  "lc": { }
}
```

**규칙**:
- 최상위 키는 고정. 새 문서 유형 추가 시 trade_data_schema.json 업데이트 필수.
- 하위 필드는 해당 태스크의 task_fields.field_key와 동일한 키를 사용.
- task_data_flows.field_mappings에서 참조하는 키는 반드시 이 스키마에 존재해야 함.
- 각 Phase 시작 전 해당 체인의 하위 필드를 구체적으로 확정.

---

## 3. 콘텐츠 제작 시 고려사항

### 3.1 시나리오 제작 순서
1. 태스크의 task_fields를 먼저 확정 (양식에 어떤 필드가 있는지)
2. 기본 시나리오 1개 제작 (NCS×사원)
3. Tier 변형: 대기업/중소 맥락 추가
4. 연차 변형: 대리/과장 난이도 조절
5. 정답 데이터(answer_keys) 작성
6. 피드백 멘트 3종 (정상/경미/중대) 작성
7. 이벤트 시나리오 (있으면) 작성
8. 검증: JSON 스키마 적합성 + 정답 정합성

### 3.2 시나리오 JSON 작성 규칙
- 상위 구조(meta/briefing/reference_docs/answer_keys/events/feedbacks)는 반드시 포함
- task_specific_data는 태스크마다 자유롭지만, 같은 태스크의 여러 시나리오는 같은 구조를 써야 함
- answer_keys의 field_key는 task_fields의 field_key와 정확히 일치해야 함
- 피드백 멘트는 한국어 직장 대화체로 자연스럽게 (존댓말/반말 상황에 맞게)
- 시나리오 텍스트에 학습 용어(실습/훈련/학습) 사용 금지

### 3.3 피드백 멘트 패턴 (재사용 가능)
```
[필드 누락 시]
과장님: "○○이 빠져있어. 이거 없으면 [후속 문제] 발생해."
포워더: "○○ 확인 부탁드립니다. 없으면 [후속 문제] 처리가 안 됩니다."
바이어: "Could you please include ○○? We need it for [reason]."

[계산 오류 시]
과장님: "숫자 다시 확인해봐. [구체적 부분]이 안 맞는 것 같은데."
세관: "신고 금액과 서류 금액이 불일치합니다. 소명자료를 제출하세요."

[정상 시]
과장님: "확인했어. 다음 진행해."
포워더: "서류 잘 받았습니다. 이상 없습니다."
바이어: "Thank you. Everything looks good."
```

### 3.4 이벤트 시나리오 설계 원칙
- 이벤트는 "예상치 못한 상황에 대응하는 경험"을 제공하는 것이 목적
- 모든 태스크에 이벤트가 있을 필요 없음 (과하면 피로)
- 이벤트 발생 확률이 아니라 "이 시나리오에서는 반드시 발생"으로 설계 (예측 가능한 학습)
- 이벤트 대응은 선택지(2~3개) 중 택1 + 자유 입력(이메일/소명서) 조합

### 3.5 리디자인 6개 태스크 — 변경 후 상세 설계 시 참고

| 태스크 | 핵심 변경 | 구현 시 주의점 |
|---|---|---|
| 수출계약 검토 | 작성→검토 | ComparePanel 활용. 의도적 불리 조항 삽입 로직 필요. 불리 조항 예: 일방적 클레임 처리, 과도한 지체상금, 불리한 준거법 |
| 거래선 관리→휴면바이어 | 분석→이메일 | 거래 실적 데이터를 배경 정보로 자동 제공. 사용자는 이메일만 작성 |
| 실적분석 | 연차별 분리 | 사원: 데이터 정리(엑셀형 UI), 대리: 간단 보고(이메일), 과장: 전략 보고서(ReportPanel) — 3가지 완전히 다른 레이아웃 |
| 전시회→후속업무 | 기획→후속 | 명함 데이터(이름/회사/관심제품)를 시나리오로 제공. 사용자는 유망도 판단+팔로업 이메일 |
| 바이어 선별 | B2B검색→명함기반 | 명함 5장 데이터 + 바이어 배경정보. 팔로업 이메일 후 AI 바이어 응답 |
| 해외시장조사 | 교과서→급한 업무 | "내일 미팅인데 자료 준비해"라는 시간 압박 시나리오. 보고서 수신자=대표/과장 명시 |

---

## 4. 테스트 기준

### 4.1 태스크별 통합 테스트 항목
매 태스크 구현 완료 시 아래 항목을 확인:
1. □ 시나리오 로딩 정상 (프로필 매칭)
2. □ 레이아웃 렌더링 정상 (데스크톱+모바일)
3. □ 참조문서 표시 정상 (하이라이트 포함)
4. □ 양식 필드 기입 가능 (모든 field_type)
5. □ 자동저장 작동 (localStorage + 서버)
6. □ 가이드 표시 정상 (Lv1~3 + 토글)
7. □ 제출 → 1단계 자동검증 정상
8. □ 제출 → 2단계 규칙채점 정상
9. □ 피드백 표시 정상 (상대방 반응 + 등급)
10. □ 이벤트 발생/대응 정상 (있는 경우)
11. □ 데이터 흐름 (이전 태스크 → 이 태스크) 정상
12. □ 에러 처리 (네트워크 오류, 빈 데이터)

### 4.2 체인 플로우 테스트 항목
매 체인 완성 시:
1. □ 체인 내 태스크 순차 진행 가능
2. □ trade_data가 태스크 간 전달됨
3. □ 중간 태스크에서 시작해도 default_data가 제공됨
4. □ 체인 진행 현황이 대시보드에 반영됨

---

## 5. 생성된 파일 목록 (참조용)

### 이전 대화에서 생성
| 파일명 | 내용 |
|---|---|
| 무역업계_전직무_파트_직급별_워크플로우_종합.xlsx | 11개 파트 × 직급별 업무 분류 |
| 무역업계_완전직무맵_NCS매핑_실무데이터검증.xlsx | NCS 매핑 + 데이터 소스 검증 |
| 무역시뮬레이터_프로젝트정의서_v1.xlsx | 프로젝트 정의 |
| 무역시뮬레이터_전수검증_최종보고서.xlsx | 48개 태스크 전수검증 + 데이터 구비 |
| 무역시뮬레이터_전체기능_상세명세서_FINAL.xlsx | **핵심**: 48개 태스크 × 16컬럼 Step-by-Step |

### 이번 대화에서 생성
| 파일명 | 내용 |
|---|---|
| 파트3_11_상세명세_FINAL.xlsx | 파트3~11 29개 태스크 상세 |
| 무역시뮬레이터_47태스크_완전상세_통합본.xlsx | **핵심**: 전체 통합본 |
| 무역시뮬레이터_47태스크_냉정평가.xlsx | 업무완성도/디테일 평가 |
| 수정사항_최종확정.xlsx | 수정사항 A~F 29개 항목 |
| 무역시뮬레이터_최종확정_v1.xlsx | 냉정 재검토 + 최종확정 |

### 프로젝트 지식 문서 (Claude 프로젝트에 넣을 파일)
| 파일명 | 역할 |
|---|---|
| PROJECT_SPECIFICATION.md | 프로젝트 전체 결정사항 (무엇을/왜) |
| SYSTEM_ARCHITECTURE_v2.md | 기술 설계 (어떻게 만들지) |
| IMPLEMENTATION_CHECKLIST.md | 진행 추적 (뭘 했고 뭘 안 했는지) |
| DEVELOPMENT_NOTES.md | 개발 시 참고사항 (이 문서) |

---

## 6. 알려진 리스크와 대응

| 리스크 | 영향 | 대응 |
|---|---|---|
| AI가 만든 시나리오가 실무와 다를 수 있음 | 프로그램 신뢰도 저하 | A등급(정부 공식) 태스크 우선 제작. C등급은 커뮤니티 피드백으로 보완 |
| 사용자가 정답을 브라우저에서 찾으려 할 수 있음 | 학습 효과 저하 | answer_keys는 서버에서만 접근. 프론트 전송 절대 금지 |
| Claude/GPT API 비용이 사용자 증가 시 급증 | 수익성 악화 | 무료 사용자 일 3회 제한 + 캐싱 + 프리미엄 유도 |
| 관세청/한국은행 API 장애 | 일부 태스크 작동 불가 | 로컬 캐시로 대체. "최신 데이터가 아닐 수 있습니다" 안내 |
| 모바일에서 양식 기입이 불편할 수 있음 | 모바일 사용자 이탈 | 모바일 전용 간소화 UI 검토 (핵심 필드만 표시) |
| 44개 태스크 (41 메인 + 3 심화)를 전부 만들다가 번아웃 | 프로젝트 중단 | 체인 단위로 완성하여 중간 성취감 확보 |
| 개발 중 설계 변경이 필요할 때 | 기존 작업 수정 비용 | "코드=엔진, JSON=콘텐츠" 원칙 덕분에 콘텐츠 변경은 코드 배포 불필요 |

