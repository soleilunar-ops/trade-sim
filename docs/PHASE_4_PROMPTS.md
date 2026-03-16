# Phase 4: 수출 체인1+4+5 + 이메일 — 전체 프롬프트 마스터

> 12개 태스크 (T10~T21). 리디자인 4개 포함. 이메일 20상황. 수출 플로우 완성.
> ※ EMAIL_001은 common_email 체인 소속 — 수출 체인 통합테스트와 별도 검증

---
### ⚠️ 매 Step 완료 시 PROGRESS.md 업데이트 필수

모든 Step의 프롬프트 마지막에 아래를 반드시 포함해야 합니다:
- trade-sim/docs/PROGRESS.md에서 마지막 완료 Step, 다음 Step, 체크박스를 업데이트
- Git 커밋이 있었으면 커밋 이력에 추가
- 이 규칙은 Phase 1~6 모든 프롬프트에 동일 적용됩니다.

---|---|
| 목표 | T10~T21 (12개 태스크) + 수출 전체 플로우 통합 테스트 |
| 기간 | 3~4주 |
| 참조 | IMPLEMENTATION_CHECKLIST Phase 4 / DEVELOPMENT_NOTES §3.5 리디자인 |

### Step 목록

```
Step 4.0: 데이터 수집 (FTA PSR, 환급률표, 리디자인 설계, 이메일 시나리오, AI 루브릭)
Step 4.1: T10 해외시장조사 (리디자인: 상사 지시 대응형)
Step 4.2: T11 바이어 선별+팔로업 (리디자인: 명함 기반)
Step 4.3: T12 PI 작성 + 가격 네고 (ChatPanel 사용)
Step 4.4: T13 수출계약 검토 (리디자인: ComparePanel, 불리 조항 찾기)
Step 4.5: T14 오더관리
Step 4.6: T15 PSR 판정 (CalcPanel, FTA PSR 데이터)
Step 4.7: T16 원산지확인서 수집
Step 4.8: T17 C/O 발급
Step 4.9: T18 서류세트 구성 (ComparePanel, L/C 대조)
Step 4.10: T19 대금수령/은행네고
Step 4.11: T20 관세환급 + 회계처리
Step 4.12: T21 무역 영문이메일 (20상황, AI 첨삭)
Step 4.13: 체인1 플로우 테스트
Step 4.14: 체인4 플로우 테스트
Step 4.15: 체인5 플로우 테스트
Step 4.16: 수출 전체 플로우 (체인1→2→3→4→5) 통합 테스트 + Git 커밋
```

---

## Step 4.0: 데이터 수집

### 📋 Cursor 프롬프트

```
Phase 4 시작 전 데이터를 수집해줘.

1. trade_data_schema.json에 수출 체인1+4+5의 하위 필드 추가
   - pi, contract 객체의 구체적 필드 (체인1)
   - co 객체의 구체적 필드 (체인4)
   - lc 객체의 구체적 필드 (체인5)
   - 신규 키 추가: market_research, buyer, order, psr, oc, doc_set, payment, drawback
   - _TASK_KEY_MAP에도 8개 추가: MARKET_001, BUYER_001, ORDER_001, PSR_001, OC_001, DOC_SET_001, PAYMENT_001, DRAWBACK_001

2. task_data_flows 매핑 (체인1+4+5)
   - 체인1: 시장조사→바이어→PI→계약→오더 흐름
   - 체인4: PSR→원산지확인서→C/O 흐름 (HS_001은 체인3 소속, 크로스체인 HS→PSR)
   - 체인5: 서류세트→대금→환급 흐름 (크로스체인: CI+BL+CO+PL→DOC_SET)
   - 구체적 task_data_flows:
     * HS_001 → PSR_001 (context): HS코드로 PSR 판정 기준 결정
     * PSR_001 → OC_001 (context): PSR 판정 결과로 원산지확인서 수집 대상 결정
     * OC_001 → CO_001 (reference): 수집된 확인서 기반 C/O 발급
     * CI_001 → DOC_SET_001 (reference): CI를 L/C 서류세트에 포함
     * BL_001 → DOC_SET_001 (reference): BL을 L/C 서류세트에 포함
     * PL_001 → DOC_SET_001 (reference): PL을 L/C 서류세트에 포함
     * CO_001 → DOC_SET_001 (reference): C/O를 L/C 서류세트에 포함
     * DOC_SET_001 → PAYMENT_001 (context): 서류 제출 후 대금 수령
     * CI_001 → DRAWBACK_001 (reference): 환급 신청 시 CI 참조

3. 리디자인 4개 태스크 상세 설계:
   - T10 해외시장조사: "내일 미팅 자료 준비" 시나리오, 보고서 수신자=과장/대표
   - T11 바이어 선별: 명함 5장 데이터 구조, 팔로업 이메일 양식
   - T13 수출계약 검토: 불리 조항 5~10개 유형 정의
   - (T12 PI+네고: ChatPanel 대화 트리 설계, 깊이 3~4단계)

4. 이메일 20상황 시나리오 설계 (sub_task당 시나리오 1종)

5. AI 첨삭 루브릭:
   backend/data/tasks/ai_rubric_email.json:
   문법 30% / 용어 30% / 톤 20% / 완성도 20%
   각 항목 5점 만점 세부 기준 포함

결과를 알려줘.
```

---

## Step 4.1 ~ 4.11: 태스크 구현

> Phase 3의 태스크별 구현 패턴(레이아웃→필드→가이드→시나리오→정답→피드백→validator→테스트)을 동일하게 따름.

### 태스크별 핵심 차이점

| Task | 핵심 패널 | 시나리오 수 | 특이사항 |
|---|---|---|---|
| T10 시장조사 | ReportPanel | 3종 | 리디자인: 시간 압박 시나리오 |
| T11 바이어 선별 | EmailEditorPanel | 2종 | 리디자인: 명함 5장 기반 |
| T12 PI+네고 | FormPanel+ChatPanel+EmailEditorPanel | 9종 | ChatPanel 대화 트리 |
| T13 계약 검토 | ComparePanel+EmailEditorPanel | 6종 | 리디자인: 불리 조항 마킹 |
| T14 오더관리 | FormPanel+EmailEditorPanel | 9종 | 납기 추적, 지연 이벤트 |
| T15 PSR 판정 | CalcPanel | 6종 | FTA PSR 데이터, CTC/RVC 계산 |
| T16 원산지확인서 | EmailEditorPanel+ComparePanel | 3종 | 공급업체 요청 이메일 |
| T17 C/O 발급 | FormPanel | 2종 | 협정별 양식 (AK/EUR.1/자율) |
| T18 서류세트 | ComparePanel | 2종 | L/C Documents Required 대조 |
| T19 대금수령 | FormPanel | 9종 | T/T용 + L/C용 2가지 레이아웃 |
| T20 관세환급 | CalcPanel | 3종 | 간이정액환급률표 연동 |

### Step 4.12: T21 이메일 (20상황)
```
[프롬프트 구조]
- 상황 선택 UI (sub_tasks 20개 목록)
- EmailEditorPanel 중심
- 각 상황별 시나리오 1종 (sub_task_id로 연결)
- AI 첨삭 연동 (ai_rubric_email.json 기반)
- 모범답안 비교 뷰어
- 채점: AI 평가 (문법30%/용어30%/톤20%/완성도20%)
```

---

## Step 4.13 ~ 4.16: 체인 통합 테스트

### Step 4.16: 수출 전체 플로우 통합

```
수출 전체 플로우(체인1→2→3→4→5) 관통 테스트:

1. 체인1: PI 작성 → 계약 → 오더 → trade_data에 pi/contract 저장
2. 체인2: CI(PI 참조) → PL → S/I → B/L → trade_data에 ci/pl/bl 저장
3. 체인3: HS코드 → 요건 → 수출신고서(CI 참조) → trade_data에 export_declaration 저장
4. 체인4: PSR(체인3 HS코드 크로스체인 참조) → 원산지확인서 → C/O → trade_data에 co 저장
5. 체인5: 서류세트(L/C 대조) → 대금 → 환급

전체 trade_data가 trade_data_schema.json과 일치하는지 검증.
모든 시나리오 validator 통과.
Git 커밋: "Phase 4: 수출 플로우 완성 - 체인1+4+5, 이메일 20상황"
```

---

## Phase 4 완료 기준

```
- ✅ T10~T21 (12개) 모두 구현
- ✅ 체인1, 4, 5 각각 플로우 정상
- ✅ 수출 전체 (체인1→2→3→4→5) 관통 테스트 통과
- ✅ 이메일 20상황 전체 동작
- ✅ Phase 4 모든 시나리오 validator 통과
- ✅ trade_data_schema 기준 데이터 흐름 정상
```
