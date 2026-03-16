# Phase 3: 수출 체인2+3 (서류선적+통관) — 전체 프롬프트 마스터

> 9개 태스크를 구현하는 Phase. "1태스크 완전체" 원칙: T01(CI)을 먼저 완전히 구현 후 나머지 진행.

---
### ⚠️ 매 Step 완료 시 PROGRESS.md 업데이트 필수

모든 Step의 프롬프트 마지막에 아래를 반드시 포함해야 합니다:
- trade-sim/docs/PROGRESS.md에서 마지막 완료 Step, 다음 Step, 체크박스를 업데이트
- Git 커밋이 있었으면 커밋 이력에 추가
- 이 규칙은 Phase 1~6 모든 프롬프트에 동일 적용됩니다.

---|---|
| 목표 | T01~T09 (9개 태스크) + 체인2+3 통합 테스트 |
| 기간 | 4~5주 (준비 1~2주 + 구현 2~3주) |
| 참조 | IMPLEMENTATION_CHECKLIST Phase 3 / DEVELOPMENT_NOTES §1 Phase 3 시작 전 |

### Step 목록

```
Step 3.0: 데이터 수집 + 사전 준비
  └── CI 15필드 확정, 수출신고서 40필드, B/L 오류 설계, HS DB, trade_data 매핑
Step 3.1: T01 CI 작성 (완전체 — 전체 파이프라인 관통)
  └── 레이아웃 → 필드 → 가이드 → 시나리오(NCS×사원 1종) → 정답 → 피드백 → validator → 테스트
Step 3.2: T01 나머지 시나리오 (8종 일괄)
Step 3.3: T02 PL 작성
Step 3.4: T03 S/I + Booking
Step 3.5: T04 CLP 작성
Step 3.6: T05 B/L Draft 확인 + Amendment
Step 3.7: T06 선적통지
Step 3.8: T07 HS코드 확인
Step 3.9: T08 수출요건 확인
Step 3.10: T09 수출신고서 작성
Step 3.11: 체인2 플로우 테스트
Step 3.12: 체인3 플로우 테스트
Step 3.13: 체인2→3 데이터 흐름 테스트 + Phase 3 통합 + Git 커밋
```

---

## Step 3.0: 데이터 수집 + 사전 준비

**DEVELOPMENT_NOTES §1 Phase 3 시작 전 확인사항 기반**

### 📋 Cursor 프롬프트

```
Phase 3 시작 전에 필요한 데이터를 수집하고 정리해줘.

## 1. CI (Commercial Invoice) 필드 15개 확정
아래 필드를 backend/data/tasks/ 에 ci_fields.json으로 저장해줘:

[
  {"field_key": "invoice_no", "field_label": "Invoice No.", "field_type": "text", "is_required": true, "section": "header"},
  {"field_key": "invoice_date", "field_label": "Date", "field_type": "date", "is_required": true, "section": "header"},
  {"field_key": "shipper", "field_label": "Shipper/Exporter", "field_type": "text", "is_required": true, "section": "parties"},
  {"field_key": "consignee", "field_label": "Consignee", "field_type": "text", "is_required": true, "section": "parties"},
  {"field_key": "notify_party", "field_label": "Notify Party", "field_type": "text", "is_required": false, "section": "parties"},
  {"field_key": "port_of_loading", "field_label": "Port of Loading", "field_type": "text", "is_required": true, "section": "shipping"},
  {"field_key": "port_of_discharge", "field_label": "Port of Discharge", "field_type": "text", "is_required": true, "section": "shipping"},
  {"field_key": "vessel_name", "field_label": "Vessel/Flight", "field_type": "text", "is_required": false, "section": "shipping"},
  {"field_key": "description", "field_label": "Description of Goods", "field_type": "textarea", "is_required": true, "section": "goods"},
  {"field_key": "hs_code", "field_label": "HS Code", "field_type": "text", "is_required": true, "section": "goods"},
  {"field_key": "quantity", "field_label": "Quantity", "field_type": "number", "is_required": true, "section": "goods"},
  {"field_key": "unit_price", "field_label": "Unit Price", "field_type": "number", "is_required": true, "section": "goods"},
  {"field_key": "total_amount", "field_label": "Total Amount", "field_type": "calculated", "is_required": true, "section": "goods", "calculation": "quantity * unit_price"},
  {"field_key": "currency", "field_label": "Currency", "field_type": "select", "is_required": true, "section": "goods", "options": ["USD", "EUR", "JPY", "CNY"]},
  {"field_key": "payment_terms", "field_label": "Payment Terms", "field_type": "text", "is_required": true, "section": "terms"}
]

## 2. trade_data_schema.json에 수출 체인2+3 하위 필드 추가
기존 trade_data_schema.json의 ci, pl, bl, export_declaration 객체에 구체적 하위 필드를 추가해줘.

## 3. 수출 체인2+3의 task_data_flows 매핑 데이터
backend/data/tasks/data_flows_export_chain2_3.json 생성:
- PI → CI: reference (PI 전체를 참조문서로 표시)
- CI → PL: reference + auto_fill (buyer, product, hs_code 등)
- CI → S/I: reference
- CI/PL → B/L: compare (대조 문서)
- CI → 수출신고서: reference + auto_fill

## 4. B/L 의도적 오류 설계
backend/data/tasks/bl_errors.json 생성:
사원급 (3개 명확한 오류), 대리급 (4개 교묘한 오류), 과장급 (5개 복합 오류)

결과를 알려줘.
```

### ✅ 검증
```
Step 3.0 사전 준비 데이터 검증해줘.
- ci_fields.json: 15개 필드, 유효한 JSON
- trade_data_schema.json: ci 하위 필드가 ci_fields의 field_key와 일치
- data_flows_export_chain2_3.json: PI→CI, CI→PL, CI→BL 등 매핑 존재
- bl_errors.json: 사원/대리/과장 3단계 오류 존재
```

---

## Step 3.1: T01 CI 작성 (완전체 구현)

> 이 Step이 가장 중요합니다. 전체 파이프라인(시나리오→레이아웃→양식→채점→피드백→가이드)이 처음으로 관통하는 지점.

### 📋 Cursor 프롬프트

```
T01 CI 작성 태스크를 완전히 구현해줘. 이 태스크가 Phase 2에서 만든 모든 엔진의 첫 번째 실제 적용입니다.

## 1. 레이아웃 JSON (task_layouts 테이블에 INSERT 또는 시딩 파일)
backend/data/layouts/CI_001.json:
{
  "task_id": "CI_001",
  "layout_desktop": {
    "top": "ScenarioBar",
    "left": {"panel": "DocViewerPanel", "width": "30%"},
    "center": {"panel": "FormPanel", "width": "40%"},
    "right": {"panel": "GuidePanel", "width": "30%"},
    "bottom": "FeedbackPanel"
  },
  "layout_mobile": {
    "tabs": [
      {"name": "서류작성", "panel": "FormPanel"},
      {"name": "참조문서", "panel": "DocViewerPanel"},
      {"name": "가이드", "panel": "GuidePanel"}
    ],
    "default_tab": "서류작성",
    "bottom_fixed": "FeedbackPanel"
  },
  "panel_config": {
    "DocViewerPanel": {"docs": ["PI"]},
    "FormPanel": {"auto_save": true},
    "GuidePanel": {"adaptive": true, "highlight": true}
  }
}

## 2. 필드 정의 (task_fields 테이블)
Step 3.0에서 만든 ci_fields.json의 15개 필드를 task_fields 테이블에 INSERT.
task_id = "CI_001"

## 3. 참조 매핑 (task_field_mappings 테이블)
CI의 각 필드가 PI의 어떤 필드를 참조하는지:
- ci.consignee → PI.consignee (highlight: yellow)
- ci.hs_code → PI.hs_code / CONTRACT.hs_code
- ci.quantity → PI.quantity
- ci.unit_price → PI.unit_price

## 4. 가이드 텍스트 (task_guide_texts 테이블)
15개 필드 × Lv3만 우선 생성 (Lv1, Lv2는 나중에 보완):
예시:
- consignee Lv3: "바이어 정보를 입력하세요. PI의 Consignee와 동일해야 합니다. 회사명, 주소를 정확히 기입하세요."
- hs_code Lv3: "상품의 HS코드 10자리를 입력하세요. PI 또는 계약서의 HS코드를 참조하세요. 관세율표에서 확인할 수 있습니다."

## 5. 시나리오 1종 (NCS×사원) — scenarios 테이블
backend/data/scenarios/CI_001_ncs_staff.json 생성:
{
  "task_id": "CI_001",
  "tier": "ncs",
  "career_level": "staff",
  "scenario_text": "과장님이 CI 작성을 지시했습니다. \"ABC Trading에 보낼 스테인리스 프라이팬 1,000개 CI 만들어줘. PI 참고해서 작성하고, 다 되면 나한테 보여줘.\"",
  "situation_from": "manager",
  "time_pressure": false,
  "reference_docs": [
    {
      "type": "PI",
      "data": {
        "pi_no": "PI-2025-001",
        "date": "2025-01-15",
        "consignee": "ABC Trading Co., Ltd., 123 Le Loi Street, Ho Chi Minh City, Vietnam",
        "product": "Stainless Steel Frying Pan (18/10)",
        "hs_code": "7323930000",
        "quantity": 1000,
        "unit_price": 8.00,
        "total_amount": 8000.00,
        "currency": "USD",
        "incoterms": "FOB Busan",
        "payment_terms": "T/T 50% in advance, 50% before shipment"
      }
    }
  ],
  "task_specific_data": {
    "shipper_info": "한국무역 주식회사, 부산광역시 중구 중앙대로 123",
    "port_of_loading": "Busan, Korea",
    "port_of_discharge": "Ho Chi Minh City, Vietnam"
  },
  "answer_keys": {
    "invoice_no": {"value": "자유 형식", "scoring": "not_empty"},
    "invoice_date": {"value": "2025-01-20 ~ 2025-02-20", "scoring": "date_range"},
    "shipper": {"value": "한국무역 주식회사", "scoring": "contains"},
    "consignee": {"value": "ABC Trading Co., Ltd.", "scoring": "text_match"},
    "port_of_loading": {"value": "Busan", "scoring": "contains"},
    "port_of_discharge": {"value": "Ho Chi Minh", "scoring": "contains"},
    "description": {"value": "Stainless Steel Frying Pan", "scoring": "contains"},
    "hs_code": {"value": "7323930000", "scoring": "hs_code"},
    "quantity": {"value": 1000, "scoring": "number_exact"},
    "unit_price": {"value": 8.00, "scoring": "number_exact"},
    "total_amount": {"value": 8000.00, "scoring": "calculated"},
    "currency": {"value": "USD", "scoring": "select_exact"},
    "payment_terms": {"value": "T/T", "scoring": "contains"}
  },
  "events": [],
  "feedbacks": {
    "normal": {"from": "과장님", "text": "확인했어. CI 잘 만들었네. 이거 바이어한테 보내줘."},
    "minor_error": {"from": "과장님", "text": "여기 좀 확인해봐. PI랑 다른 부분이 있는 것 같은데."},
    "major_error": {"from": "과장님", "text": "이거 다시 해야겠다. 기본 정보가 틀렸어. PI 다시 확인하고 수정해."}
  }
}

이 시나리오를 scenarios 테이블에 INSERT하고, validator로 검증해줘:
docker-compose exec backend python -m scripts.validate_scenario data/scenarios/CI_001_ncs_staff.json

## 6. 통합 테스트
/task/CI_001/work 페이지에서:
1. 시나리오 로딩 → ScenarioBar에 브리핑 표시
2. DocViewerPanel에 PI 참조문서 표시
3. FormPanel에 15개 필드 렌더링
4. GuidePanel에 가이드 표시
5. 양식 입력 → 제출 → 채점 → FeedbackPanel에 과장님 반응
6. 등급(A/B/C/D) 표시

결과를 알려줘.
```

### ✅ 검증
```
T01 CI 작성 완전체 검증:
1. □ 레이아웃 JSON이 task_layouts에 존재
2. □ 15개 필드가 task_fields에 존재
3. □ 참조 매핑이 task_field_mappings에 존재
4. □ 가이드 텍스트가 task_guide_texts에 존재 (최소 15 × Lv3)
5. □ 시나리오가 scenarios에 존재 (NCS×사원)
6. □ validator 통과
7. □ /task/CI_001/work 렌더링 정상
8. □ 제출 → 채점 → 피드백 정상
9. □ 등급 표시 정상
10. □ 자동저장 작동
11. □ 가이드 표시 정상
12. □ 데이터 흐름 정상 (CI 데이터가 trade_data에 저장)
```

---

## Step 3.2 ~ 3.10: 나머지 태스크 (T01 나머지 + T02~T09)

### 태스크별 구현 패턴 (공통)

각 태스크는 아래 패턴을 따릅니다:

```
[태스크별 프롬프트 구조]
1. 레이아웃 JSON (backend/data/layouts/{TASK_ID}.json)
2. 필드 정의 (task_fields INSERT)
3. 참조 매핑 (task_field_mappings INSERT — 해당하는 경우)
4. 가이드 텍스트 (task_guide_texts INSERT — Lv3 우선)
5. 데이터 흐름 (task_data_flows INSERT — 체인 모드)
6. 시나리오 N종 (backend/data/scenarios/{TASK_ID}_{tier}_{level}.json)
7. 정답 데이터 (answer_keys — 시나리오 내 포함)
8. 피드백 멘트 (feedbacks — 시나리오 내 포함)
9. 이벤트 (events — 해당하는 경우)
10. validator 검증
11. 통합 테스트 (12항목)
```

### Step 3.2: T01 나머지 시나리오 8종

| 시나리오 | tier | career_level | 주요 차이 |
|---|---|---|---|
| NCS×대리 | ncs | senior | 가이드 Lv1, 독립 수행 |
| NCS×과장 | ncs | manager | 가이드 없음, 검수 관점 |
| 대기업×사원 | large_corp | staff | ERP 데이터 자동추출 → 검수 |
| 대기업×대리 | large_corp | senior | 시스템 제출 |
| 대기업×과장 | large_corp | manager | 승인/반려 |
| 중소×사원 | small_corp | staff | 엑셀 양식 수기 입력 |
| 중소×대리 | small_corp | senior | 이메일 발송까지 |
| 중소×과장 | small_corp | manager | 대표 보고 |

### Step 3.3: T02 PL 작성
- 필드: 중량/CBM 계산 포함
- 시나리오: 1종 (Tier/연차 차이 미미)
- 데이터 흐름: CI → PL (reference + auto_fill)

### Step 3.4: T03 S/I + Booking
- 필드: 선적 지시 양식
- 시나리오: 약 4종 (Tier 차이 큼)
- 데이터 흐름: CI/PL → S/I (reference)

### Step 3.5: T04 CLP 작성
- 필드: 컨테이너 적재 계산
- 시나리오: 약 2종
- CalcPanel 사용 (컨테이너 적재율 계산)

### Step 3.6: T05 B/L Draft 확인 + Amendment
- **ComparePanel 중심** — 핵심 태스크
- 의도적 오류: bl_errors.json 참조 (사원/대리/과장별)
- 오류 마킹 → Amendment 이메일 작성 (EmailEditorPanel)
- 시나리오: 약 6종 (연차 차이 큼)
- 데이터 흐름: CI/PL → B/L (compare)

### Step 3.7: T06 선적통지
- EmailEditorPanel 중심
- 필수정보: 선박명/ETD/ETA/B/L No
- 시나리오: 1종

### Step 3.8: T07 HS코드 확인
- **TreePanel 중심** — 핵심 태스크
- 관세율표 데이터 연동 (external_data_cache)
- 분류 근거 작성 폼
- 시나리오: 약 6종 (연차 차이 큼)
- 채점: HS코드 부분점수 (10단위=100%, 6단위=80%)

### Step 3.9: T08 수출요건 확인
- 체크리스트 UI (전략물자/226조/대외무역법)
- 시나리오: 약 2종

### Step 3.10: T09 수출신고서 작성
- **40필드** — 가장 많은 필드를 가진 태스크
- CalcPanel: FOB 환율 환산
- 세관 보완요구 이벤트 (EventBar)
- 시나리오: 9종 (Tier×연차 둘 다 큼)
- 데이터 흐름: CI → 수출신고서 (reference + auto_fill)

---

## Step 3.11 ~ 3.13: 체인 통합 테스트

### Step 3.11: 체인2 플로우 테스트
```
체인2 전체 플로우를 순차적으로 테스트해줘:
CI → PL → S/I → CLP → B/L → 선적통지

1. 세션 생성 (session_type=chain, chain_id=EXPORT_CHAIN_2)
2. CI 작성 → 제출 → trade_data.ci에 저장 확인
3. PL 작성 시 CI 데이터가 참조문서로 표시되는지 확인
4. S/I 작성 시 CI/PL 데이터가 참조되는지 확인
5. B/L 확인 시 CI 데이터와 대조되는지 확인
6. 선적통지 이메일에 B/L 정보가 반영되는지 확인
```

### Step 3.12: 체인3 플로우 테스트
```
체인3: HS코드 → 수출요건 → 수출신고서
```

### Step 3.13: 체인2→3 데이터 흐름 + Phase 3 통합
```
체인2의 CI 데이터가 체인3의 수출신고서에 반영되는지 확인.
trade_data_schema.json 기준으로 데이터 흐름 검증.
모든 시나리오 validator 통과 확인.
모든 채점이 scoring_rules/grade_rules 기준으로 작동 확인.
Git 커밋.
```

---

## Phase 3 완료 기준

```
- ✅ 9개 태스크 모두 구현 + 시나리오 존재
- ✅ 체인2 순차 플로우 정상
- ✅ 체인3 순차 플로우 정상
- ✅ 체인2→3 데이터 흐름 정상 (trade_data_schema 기준)
- ✅ 모든 시나리오 validator 통과
- ✅ 모든 채점이 scoring_rules/grade_rules 기준 작동
```
