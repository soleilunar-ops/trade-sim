# Phase 5: 수입 전체 + 공통 모듈 — 전체 프롬프트 마스터

> 23개 태스크(T22~T44). 수입 체인A~D + 공통(환율/이슈/보고서) + 심화 3개.
> 약 62개 시나리오 + 필드/가이드/매핑/플로우/레이아웃 일괄 시드.

---

## ⚠️ Phase 5 공통 규칙

### 매 Step 완료 시 PROGRESS.md 업데이트 필수
- trade-sim/docs/PROGRESS.md에서 마지막 완료 Step, 다음 Step, 체크박스 업데이트
- Git 커밋이 있었으면 커밋 이력에 추가
- Step 실행 로그 형식 준수

### Phase 3~4에서 확립된 코드 패턴 준수

| 패턴 | 규칙 |
|---|---|
| **레이아웃** | layout_desktop: `{top, left, center, right, bottom}` 구조. top=ScenarioBar, bottom=FeedbackPanel 고정. left/center/right에 패널 배치. layout_mobile: `{tabs, default_tab}` 구조 |
| **가이드** | 인라인 가이드 (FormPanel 내장). 별도 GuidePanel은 레이아웃에 포함하지만 독립 패널이 아닌 인라인 방식으로 동작 |
| **필드** | 6종 field_type: text, number, date, select, textarea, calculated. section 그룹핑 필수 |
| **시나리오** | answer_keys는 서버 전용 (프론트 노출 금지). feedbacks는 normal/minor_error/major_error 3종 |
| **시드 스크립트** | 파일명: `seed_{task_name}_scenarios.py`. 멱등성 (DELETE→INSERT). `docker-compose exec backend python -m scripts.seed_xxx` |
| **DocViewerPanel** | 기존 8개 템플릿(PI, CONTRACT, CI, PL, BL, BL_DRAFT, SI, CLP). Phase 5에서 수입 문서 템플릿 추가 필요 |
| **CalcPanel** | 기존 4개 템플릿(rvc, customs, exchange, demurrage). Phase 5에서 customs_valuation 확장 |
| **필드 매핑** | task_field_mappings: source_doc/source_field/highlight_color로 DocViewerPanel 하이라이트 연동 |
| **데이터 흐름** | task_data_flows: mapping_type 4종(reference, compare, auto_fill, context) |

---

## 참조 정보

|---|---|
| 목표 | T22~T44 (23개 태스크) + 수입/공통 통합 테스트 |
| 참조 | IMPLEMENTATION_CHECKLIST Phase 5 / DEVELOPMENT_NOTES §1 Phase 5 시작 전 |
| 시드 패턴 | backend/scripts/seed_ci_scenarios.py (가장 완전한 참조) |
| 레이아웃 참조 | CI_001(3-col), BL_001(2-col), EX_DEC_001(3-col+CalcPanel) |

---

## trade_data_schema.json 키 구분

### 기존 키 (Phase 1~4, 재사용)
| 키 | 설명 | Phase 5 사용 |
|---|---|---|
| `lc` | Letter of Credit (18필드) | T23 L/C 개설에서 수입 측으로 재사용 |
| `import_declaration` | 수입신고서 (빈 객체) | T26에서 45+ 필드로 확장 |
| `meta` | 거래 메타 | 공통 참조 |

### 신규 추가 키 (Phase 5)
| 키 | task_id | 설명 |
|---|---|---|
| `import_contract` | IM_CONTRACT_001 | 수입계약 데이터 |
| `purchase_cert` | PURCHASE_CERT_001 | 구매확인서 데이터 |
| `import_req` | IM_REQ_001 | 수입요건 확인 데이터 |
| `bonded` | BONDED_001 | 보세화물 관리 데이터 |
| `cargo_tracking` | CARGO_TRACK_001 | 화물 추적 데이터 |
| `do_exchange` | DO_001 | D/O 교환 데이터 |
| `demurrage` | DEMURRAGE_001 | Demurrage 관리 데이터 |
| `inspection` | INSPECT_001 | 화물 검수/보험청구 데이터 |
| `import_accounting` | IM_ACCT_001 | 수입 회계처리 데이터 |
| `import_cost` | IM_COST_001 | 수입원가 분석 데이터 |
| `fx_exposure` | FX_EXPOSURE_001 | 환노출 분석 데이터 |
| `fx_hedge` | FX_HEDGE_001 | 선물환 헤지 데이터 |
| `fx_report` | FX_REPORT_001 | 외국환거래 신고 데이터 |
| `claim` | CLAIM_001 | 클레임 대응 데이터 |
| `origin_verify` | ORIGIN_VERIFY_001 | 원산지 검증 대응 데이터 |
| `exhibition` | EXHIBITION_001 | 전시회 후속 업무 데이터 |
| `performance` | PERFORMANCE_001 | 실적분석/보고 데이터 |
| `dormant_buyer` | DORMANT_001 | 휴면 바이어 재활성화 데이터 |
| `certified_exporter` | CERT_EXP_001 | 인증수출자 자체평가 데이터 |
| `amended_dec` | AMEND_DEC_001 | 수정신고/경정청구 데이터 |
| `biz_plan` | BIZ_PLAN_001 | 사업계획서 데이터 |

> task_id는 기존 seed.py의 tasks 테이블 id 기준. 실제 task_id는 seed.py 확인 후 일치시킬 것.

---

## DocViewerPanel 수입 문서 템플릿 (Phase 5 신규)

Phase 5에서 DocViewerPanel에 추가해야 할 문서 유형:

| 문서 유형 | doc_type 코드 | 사용 태스크 | 설명 |
|---|---|---|---|
| 수입계약서 | `IMPORT_CONTRACT` | T22 | 수입 측 매매계약서 |
| L/C (MT700) | `LC_MT700` | T23 | SWIFT MT700 형식 L/C |
| 구매확인서 | `PURCHASE_CERT` | T24 | 내국신용장 관련 |
| 수입신고필증 | `IMPORT_DEC` | T26 | 관세청 양식 수입신고서 |
| 화물도착통지 | `ARRIVAL_NOTICE` | T28, T29 | 선사 화물도착통지서 |
| D/O (Delivery Order) | `DO` | T29 | 화물인도지시서 |
| 화물사고보고서 | `DAMAGE_REPORT` | T31 | 화물 손상/부족 보고 |
| 보험청구서 | `INSURANCE_CLAIM` | T31 | 적하보험 클레임 양식 |
| 회계전표 | `ACCOUNTING_SLIP` | T32 | 수입 관련 분개장 |

> 기존 8개(PI, CONTRACT, CI, PL, BL, BL_DRAFT, SI, CLP) + 신규 9개 = 총 17개 doc_type

---

## 결정사항 요약 (17개)

이전 논의에서 확정된 설계 결정:

| # | 항목 | 결정 | 상세 |
|---|---|---|---|
| 1 | trade_data 키 | 문서 단위 키 | 수출과 동일 패턴. 상기 21개 신규 키 |
| 2 | T22 결제조건 | Tier 기반 | NCS=L/C, 대기업=D/A, 중소=T/T |
| 3 | T23 L/C vs T/T | Tier 기반 분기 | L/C 3종(Tier별) + T/T 1종(중소 전용) = 4종 |
| 4 | T25 업종 | 3업종 | 식품+화학+전자 (2종→3종 확대) |
| 5 | T26 필드 수 | 45필드 완전판 | 관세청 기재요령 기반 전체 필드 |
| 6 | T26 과세가격 | 가산/공제 포함 | CIF 기본 + 가산요소(수수료/용기/로열티) + 공제요소(설치비/운임할인) |
| 7 | T28 UI | 타임라인+이벤트 | 화물추적 타임라인 UI + 지연/사고 이벤트 |
| 8 | T30 요율 | 3구간 고정요율 | Free 5일, 1-3일=$50, 4-7일=$100, 8일+=$150 |
| 9 | T31 사고유형 | 파손+수량부족 | 2가지 사고 유형 시나리오 |
| 10 | T34/T35 FX | Tier별 규모 차이 | NCS=소액, 대기업=대형, 중소=중간 |
| 11 | T37 클레임 | 3유형×2역할 | 수량/품질/지연 × 수출자/수입자 = 6종 |
| 12 | T39 전시회 | 3단계 순차 | 명함정리→이메일팔로업→보고서 |
| 13 | T40 레이아웃 | task_layouts 3레코드 | career_level 조건 분기 (DB 마이그레이션 필요) |
| 14 | T40 콘텐츠 | 연차별 완전 분리 | 사원=엑셀정리, 대리=이메일보고, 과장=전략보고서+차트 |
| 15 | T43 유형 | 수정신고+경정청구 | 2가지 별도 시나리오 |
| 16 | T44 구조 | 시장 기반 | 신시장진출 vs 기존시장확대 |
| 17 | 체인 간 흐름 | 풍부한 6개 | 메인 3개 + 추가 3개 데이터 흐름 |

---

## Step 목록

```
Step 5.0: 데이터 수집 + 스키마 확장 + DB 마이그레이션(T40용)

[수입 체인A: 계약·발주]
Step 5.1: T22 수입계약 + 결제조건 (3종) — seed_im_contract_scenarios.py
Step 5.2: T23 L/C 개설 / T/T 송금 (4종) — seed_lc_open_scenarios.py
Step 5.3: T24 구매확인서 (1종) — seed_purchase_cert_scenarios.py

[수입 체인B: 수입통관]
Step 5.4: T25 수입요건 확인 (3종) — seed_im_req_scenarios.py
Step 5.5: T26 수입신고서 + 과세가격 + 세액 (9종, 45필드) — seed_im_dec_scenarios.py
Step 5.6: T27 보세화물 관리 (1종) — seed_bonded_scenarios.py

[수입 체인C: 물류·입고]
Step 5.7: T28 화물 추적 + 이슈 (2종) — seed_cargo_track_scenarios.py
Step 5.8: T29 D/O 교환 + 내륙운송 (2종) — seed_do_scenarios.py
Step 5.9: T30 Demurrage 관리 (2종) — seed_demurrage_scenarios.py
Step 5.10: T31 화물 검수/보험청구 (2종) — seed_inspect_scenarios.py

[수입 체인D: 정산]
Step 5.11: T32 수입 회계처리 (2종) — seed_im_acct_scenarios.py
Step 5.12: T33 수입원가 분석 보고 (2종) — seed_im_cost_scenarios.py

[공통: 환율관리]
Step 5.13: T34 환노출 분석 (3종) — seed_fx_exposure_scenarios.py
Step 5.14: T35 선물환 헤지 (3종) — seed_fx_hedge_scenarios.py
Step 5.15: T36 외국환거래 신고 (1종) — seed_fx_report_scenarios.py

[공통: 이슈대응]
Step 5.16: T37 클레임 대응 (6종) — seed_claim_scenarios.py
Step 5.17: T38 원산지 검증 대응 (2종) — seed_origin_verify_scenarios.py

[공통: 보고서]
Step 5.18: T39 전시회 후속 업무 (3종) — seed_exhibition_scenarios.py
Step 5.19: T40 실적분석/보고 (6종) — seed_performance_scenarios.py
Step 5.20: T41 휴면 바이어 재활성화 (1종) — seed_dormant_scenarios.py

[심화 모듈]
Step 5.21: T42 인증수출자 자체평가 (1종) — seed_cert_exp_scenarios.py
Step 5.22: T43 수정신고/경정청구 (2종) — seed_amend_dec_scenarios.py
Step 5.23: T44 사업계획서 (2종) — seed_biz_plan_scenarios.py

[통합 테스트]
Step 5.24: 수입 체인A→B→C→D 플로우 테스트
Step 5.25: 공통/심화 모듈 테스트
Step 5.26: Phase 5 통합 + Git 커밋
```

---

## Step 5.0: 데이터 수집 + 스키마 확장

### 프롬프트

```
Phase 5 시작 전 준비 작업을 진행해줘.

■ 1. trade_data_schema.json 확장
기존 파일(backend/data/tasks/trade_data_schema.json)에 Phase 5 신규 키 추가.
기존 키(lc, import_declaration 등)는 수정하지 말고, 신규 키만 추가:
- import_contract, purchase_cert, import_req, bonded,
  cargo_tracking, do_exchange, demurrage, inspection,
  import_accounting, import_cost, fx_exposure, fx_hedge,
  fx_report, claim, origin_verify, exhibition, performance,
  dormant_buyer, certified_exporter, amended_dec, biz_plan

각 키에 fields 구조 포함 (Phase 3~4 기존 키 패턴 참조).
import_declaration은 기존 빈 객체를 45+ 필드로 확장.

■ 2. trade_data_manager.py 매핑 추가
backend/app/services/trade_data_manager.py의 _TASK_KEY_MAP에
Phase 5 태스크 23개의 task_id → trade_data 키 매핑 추가.
(기존 IM_DEC_001 → import_declaration 매핑이 있었으나 삭제됨. 재추가.)

■ 3. 수입신고서 45 필드 정의
backend/data/tasks/import_dec_fields.json 생성.
관세청 기재요령 기반 필드:
- 신고 정보: 신고번호, 신고일, 신고구분, 신고유형
- 수입자 정보: 납세의무자, 통관고유부호, 사업자등록번호, 주소
- 해외 정보: 해외거래처부호, 수출자, 원산지국, 적출국
- 물품 정보: HS코드(10자리), 품명, 규격, 수량, 단위, 중량
- 가격 정보: 결제금액, 결제통화, 환율, 과세가격(원화)
- 운송 정보: 운송수단, B/L번호, 적출항, 양륙항, 입항일
- 세액: 관세율, 관세액, 부가세액, 교육세, 농특세, 총납부세액
- 기타: 인코텀즈, 결제조건, FTA 협정, 원산지증명서번호, 감면여부
- 가산/공제: 수수료, 용기비용, 로열티, 운임할인, 설치비

■ 4. 과세가격 결정 로직 정리
backend/data/tasks/customs_valuation_logic.json 생성:
- 제1방법(거래가격): CIF = FOB + 운임 + 보험료
- 가산요소: 수수료(buying commission 제외), 용기비용, 로열티/라이선스
- 공제요소: 수입 후 설치/조립비, 내륙운임(별도 계약 시), 할인
- 과세가격 = CIF × 환율 + 가산요소 - 공제요소
- 관세 = 과세가격 × 관세율
- 부가세 = (과세가격 + 관세 + 개별소비세 + 교육세 + 농특세) × 10%

■ 5. ICC 보험약관 요약
backend/data/tasks/icc_clauses.json 생성:
- ICC(A): 전위험담보 (All Risks)
- ICC(B): 열거위험담보 (화재, 폭발, 좌초, 전복, 충돌, 투하 등)
- ICC(C): 최소담보 (화재, 폭발, 좌초, 전복, 충돌만)
- 각 조항별 면책사항, 보상범위

■ 6. DB 마이그레이션: task_layouts에 career_level 컬럼 추가
T40(실적분석)이 연차별 다른 레이아웃을 사용하므로:
- task_layouts 테이블에 career_level VARCHAR(20) NULL 컬럼 추가
- UNIQUE 제약조건: (task_id, career_level) — career_level=NULL은 기본 레이아웃
- Alembic 마이그레이션 생성 및 적용
- 기존 task_layouts 데이터는 career_level=NULL 유지 (전 연차 공통)

■ 7. DocViewerPanel 수입 문서 템플릿 설계
frontend/src/components/panels/DocViewerPanel.tsx에 추가할 9개 문서 유형 정의:
IMPORT_CONTRACT, LC_MT700, PURCHASE_CERT, IMPORT_DEC,
ARRIVAL_NOTICE, DO, DAMAGE_REPORT, INSURANCE_CLAIM, ACCOUNTING_SLIP
(이 Step에서는 설계만. 실제 코드는 각 태스크 Step에서 구현)

■ 8. 체인 간 데이터 흐름 6개 정의
task_data_flows에 넣을 매핑 설계:
1. 수입계약 → L/C 개설 (계약 정보 → L/C 신청서)
2. L/C 개설 → 수입신고서 (L/C 번호, 금액 → 신고서)
3. 수입신고서 → 수입회계 (과세가격, 세액 → 회계전표)
4. 수입계약 → 수입신고서 (거래처, 물품 정보 → 신고서)
5. 화물추적 → D/O 교환 (B/L 정보, 도착일 → D/O 신청)
6. 수입회계 → 수입원가 (Landed Cost 항목 → 원가분석)

결과를 알려줘.
docs/PROGRESS.md에서 Step 5.0 체크박스 업데이트.
Git 커밋: "Step 5.0: Phase 5 데이터 수집 + 스키마 확장 + DB 마이그레이션"
```

---

## Step 5.1: T22 수입계약 + 결제조건

### 설계

| 항목 | 값 |
|---|---|
| task_id | (seed.py 확인) |
| 패널 | DocViewerPanel(수입계약서) + FormPanel |
| 시나리오 | 3종: NCS=L/C, 대기업=D/A, 중소=T/T |
| 필드 수 | ~15개 (계약번호, 물품, 수량, 단가, 결제조건, 인코텀즈, 선적일 등) |
| 참조문서 | doc_type: IMPORT_CONTRACT |
| 피드백 | 결제조건별 주의사항 (L/C 조건 불일치, D/A 위험성 등) |

### 레이아웃
```json
{
  "layout_desktop": {
    "top": "ScenarioBar",
    "left": {"panel": "DocViewerPanel", "width": "40%"},
    "center": {"panel": "FormPanel", "width": "60%"},
    "bottom": "FeedbackPanel"
  },
  "layout_mobile": {
    "tabs": [
      {"name": "작성", "panel": "FormPanel"},
      {"name": "계약서", "panel": "DocViewerPanel"}
    ],
    "default_tab": "작성"
  }
}
```

### 시나리오별 핵심 차이

| Tier | 결제조건 | 핵심 포인트 |
|---|---|---|
| NCS | L/C (신용장) | L/C 조건과 계약서 일치 확인. 서류 요건 숙지 |
| 대기업 | D/A (인수인도) | 신용 위험 평가. D/A 기한 설정 |
| 중소 | T/T (전신환) | 선지급/후지급 비율. 송금 시점 확인 |

### 프롬프트

```
Step 5.1: T22 수입계약 시드를 구현해줘.

■ 시드 스크립트: backend/scripts/seed_im_contract_scenarios.py
Phase 3 패턴(seed_ci_scenarios.py)을 따라서:

1. task_fields (~15개)
   - section "basic": contract_no, contract_date, seller_name, seller_country
   - section "goods": product_name, hs_code, quantity, unit, unit_price, total_amount(calculated)
   - section "terms": payment_terms(select: L/C, D/A, D/P, T/T), incoterms(select), currency
   - section "shipping": port_of_loading, port_of_discharge, latest_shipment_date

2. task_layouts (1개, 상기 레이아웃 JSON)

3. scenarios (3종)
   - NCS + staff: L/C 결제. 베트남 식품원료 수입. 금액 $50,000
   - large_corp + staff: D/A 결제. 독일 산업기계 수입. 금액 $200,000
   - sme + staff: T/T 결제. 중국 소비재 수입. 금액 $15,000
   각 시나리오에 reference_docs(IMPORT_CONTRACT), answer_keys, feedbacks 포함

4. task_guide_texts (필드당 3레벨, 총 ~45개)
   - Lv1: 힌트만 ("계약서의 결제조건을 확인하세요")
   - Lv2: 구체적 안내 ("L/C 조건에서 Documents Required 항목을 확인하세요")
   - Lv3: 거의 정답 ("결제조건은 'Irrevocable L/C at sight'입니다")

5. task_field_mappings (DocViewerPanel 하이라이트용)
   - IMPORT_CONTRACT → FormPanel 필드 매핑

6. task_data_flows (1개)
   - IM_CONTRACT → LC_OPEN (reference): 계약 정보 전달

■ 시나리오 데이터 현실성
- 실제 한국 중소무역상사 관점
- 피드백은 한국어 직장 대화체 ("네, 계약서 잘 확인했어요" / "결제조건이 계약서랑 다른데요?")

docs/PROGRESS.md 업데이트. Git 커밋: "Step 5.1: T22 수입계약 시드"
```

---

## Step 5.2: T23 L/C 개설 / T/T 송금

### 설계

| 항목 | 값 |
|---|---|
| task_id | (seed.py 확인) |
| 패널 | DocViewerPanel(LC_MT700 or 송금신청서) + FormPanel |
| 시나리오 | 4종: L/C × 3 Tier + T/T × 1 (중소) |
| 필드 수 | L/C: ~18개 (MT700 기반) / T/T: ~10개 (송금 정보) |
| 참조문서 | L/C → doc_type: LC_MT700 / T/T → doc_type: IMPORT_CONTRACT |
| 특이사항 | Tier 기반 분기. L/C 시나리오는 기존 lc 키 재사용 |

### 시나리오 분기

| # | Tier | 유형 | 핵심 포인트 |
|---|---|---|---|
| 1 | NCS | L/C 개설 | SWIFT MT700 양식. 개설은행 선택. 서류조건 매칭 |
| 2 | 대기업 | L/C 개설 | 대금액 L/C. 분할선적/환적 조건. 유효기일 |
| 3 | 중소 | L/C 개설 | 소금액 L/C. 수수료 부담. 간이 조건 |
| 4 | 중소 | T/T 송금 | 송금신청서. 선지급 30%/후지급 70%. 수취은행 정보 |

### 프롬프트

```
Step 5.2: T23 L/C 개설 / T/T 송금 시드를 구현해줘.

■ 시드 스크립트: backend/scripts/seed_lc_open_scenarios.py

1. task_fields
   - L/C용 (~18개): lc_no, issuing_bank, applicant, beneficiary, amount, currency,
     expiry_date, latest_shipment_date, port_of_loading, port_of_discharge,
     partial_shipment, transshipment, description_of_goods, documents_required,
     additional_conditions, available_with, drafts_at, confirmation
   - T/T용 (~10개): remittance_type(select: advance/deferred/split), advance_ratio,
     beneficiary_bank, beneficiary_account, swift_code, remittance_amount,
     purpose_code, remittance_date, reference_no

   ※ task_specific_data에 {"payment_type": "lc" or "tt"}를 넣어서 프론트에서 분기

2. scenarios (4종) — 상기 표 참조
   - L/C 시나리오의 reference_docs에 doc_type: "LC_MT700" 사용
   - T/T 시나리오의 reference_docs에 doc_type: "IMPORT_CONTRACT" 사용
   - 이전 태스크(수입계약)의 데이터를 참조하는 task_specific_data 포함

3. task_guide_texts, task_field_mappings, feedbacks 포함

4. trade_data_schema.json의 기존 lc 키는 수정하지 않음 (수입 L/C도 같은 키 사용)

docs/PROGRESS.md 업데이트. Git 커밋: "Step 5.2: T23 L/C 개설 / T/T 송금 시드"
```

---

## Step 5.3: T24 구매확인서

### 설계

| 항목 | 값 |
|---|---|
| 시나리오 | 1종 (내국신용장 기반 구매확인서) |
| 패널 | DocViewerPanel(PURCHASE_CERT) + FormPanel |
| 필드 수 | ~10개 |
| 특이사항 | 내국신용장과 연계. 부가세 영세율 적용 근거 서류 |

### 프롬프트

```
Step 5.3: T24 구매확인서 시드를 구현해줘.

■ 시드 스크립트: backend/scripts/seed_purchase_cert_scenarios.py

1. task_fields (~10개)
   - 구매확인서번호, 발급일, 수출자(매도인), 공급자(매수인),
     물품명, 수량, 금액, 내국신용장번호, 영세율 근거, 유효기간

2. scenarios (1종)
   - NCS + staff: 수출용 원재료 구매. 내국신용장 기반 부가세 영세율 적용

3. 기본 패턴(가이드, 매핑, 피드백) 포함

docs/PROGRESS.md 업데이트. Git 커밋: "Step 5.3: T24 구매확인서 시드"
```

---

## Step 5.4: T25 수입요건 확인

### 설계

| 항목 | 값 |
|---|---|
| 시나리오 | 3종 (식품/화학/전자) |
| 패널 | FormPanel (업종별 요건 체크리스트) |
| 필드 수 | ~12개 (업종 공통 + 업종별 특수 필드) |
| 특이사항 | task_specific_data에 industry 값으로 분기 |

### 시나리오별 핵심

| 업종 | 관할기관 | 핵심 요건 |
|---|---|---|
| 식품 | 식약처 | 식품등수입신고, 검역, 한글라벨링 |
| 화학 | 환경부/화학물질관리법 | 유독물질확인, MSDS, 화학물질등록 |
| 전자 | KC인증(국립전파연구원) | 전자파적합성, 안전인증, 표시사항 |

### 프롬프트

```
Step 5.4: T25 수입요건 확인 시드를 구현해줘.

■ 시드 스크립트: backend/scripts/seed_im_req_scenarios.py

1. task_fields (~12개)
   - 공통: hs_code, product_name, industry_type(select), requirement_agency,
     requirement_type, approval_status, approval_doc_no, expiry_date
   - 업종별: labeling_required, msds_required, kc_cert_required, quarantine_required

2. scenarios (3종)
   - 식품(NCS/staff): 베트남산 냉동새우 수입. 식약처 수입신고 + 검역
   - 화학(large_corp/staff): 독일산 화학원료 수입. 화관법 사전확인 + MSDS
   - 전자(sme/staff): 중국산 전자부품 수입. KC인증 + 전자파적합성

3. 각 업종별 reference_docs에 해당 요건 가이드 문서 포함
4. feedbacks: 업종별 관할기관 담당자 관점 피드백

docs/PROGRESS.md 업데이트. Git 커밋: "Step 5.4: T25 수입요건 확인 시드"
```

---

## Step 5.5: T26 수입신고서 + 과세가격 + 세액 ⭐ (가장 복잡)

### 설계

| 항목 | 값 |
|---|---|
| 시나리오 | 9종 (3-Tier × 3-Career 완전 매트릭스) |
| 패널 | DocViewerPanel(IMPORT_DEC) + FormPanel + CalcPanel |
| 필드 수 | 45개 (관세청 기재요령 완전판) |
| CalcPanel | customs_valuation 확장 (가산/공제 포함) |
| EventBar | 세관 보완요구 이벤트 (senior/manager 시나리오) |
| 특이사항 | FTA 적용 시 관세율 비교, 이전 태스크(L/C, 계약) 참조 |

### 레이아웃
```json
{
  "layout_desktop": {
    "top": "ScenarioBar",
    "left": {"panel": "DocViewerPanel", "width": "25%"},
    "center": {"panel": "FormPanel", "width": "40%"},
    "right": {"panel": "CalcPanel", "width": "35%"},
    "bottom": "FeedbackPanel"
  }
}
```

### 과세가격 계산 로직 (CalcPanel customs_valuation)
```
[기본]
CIF = FOB + 운임(Freight) + 보험료(Insurance)
과세가격(KRW) = CIF × 환율

[가산요소] — senior/manager 시나리오
+ 수수료 (buying commission 제외, selling commission 포함)
+ 용기/포장비
+ 로열티/라이선스 비용

[공제요소] — manager 시나리오
- 수입 후 설치/조립비 (별도 계약)
- 내륙운송비 (도착항 이후, 별도 청구)

[세액 계산]
관세 = 과세가격 × 관세율
부가세 = (과세가격 + 관세 + 개별소비세 + 교육세 + 농특세) × 10%
총납부세액 = 관세 + 부가세 + 개별소비세 + 교육세 + 농특세

[FTA 적용] — manager 시나리오
FTA 관세율 vs 기본 관세율 비교 표시
절감액 = 과세가격 × (기본관세율 - FTA관세율)
```

### 연차별 난이도 차이

| Career | 필드 | 가산/공제 | 이벤트 | FTA |
|---|---|---|---|---|
| staff (사원) | 기본 30개 | 없음 | 없음 | 없음 |
| senior (대리) | 확장 38개 | 가산만 | 보완요구 1회 | 비교만 |
| manager (과장) | 전체 45개 | 가산+공제 | 보완요구+수정 | 적용+절감액 |

### 프롬프트

```
Step 5.5: T26 수입신고서 시드를 구현해줘. (Phase 5 최대 규모 태스크)

■ 시드 스크립트: backend/scripts/seed_im_dec_scenarios.py

1. task_fields (45개) — import_dec_fields.json 기반
   - section "declaration": 신고번호, 신고일, 신고구분, 세관
   - section "importer": 납세의무자, 통관고유부호, 사업자등록번호, 주소
   - section "overseas": 해외거래처부호, 수출자, 원산지국, 적출국
   - section "goods": HS코드, 품명, 규격, 수량, 단위, 중량, 성분
   - section "price": 결제금액, 결제통화, 환율, 과세가격(calculated), 인코텀즈
   - section "transport": 운송수단, BL번호, 적출항, 양륙항, 입항일, 하선일
   - section "tax": 관세율, 관세액(calculated), 부가세액(calculated),
     교육세, 농특세, 총납부세액(calculated)
   - section "addition": 수수료, 용기비용, 로열티 (senior+)
   - section "deduction": 설치비, 내륙운임할인 (manager only)
   - section "fta": FTA협정, 원산지증명서번호, FTA관세율, 감면여부 (manager only)

2. task_layouts (1개, 3-col: DocViewer+FormPanel+CalcPanel)

3. scenarios (9종, 3×3 완전 매트릭스)
   - NCS: 식품원료 수입 (HS 0306: 갑각류)
   - large_corp: 산업기계 수입 (HS 8458: 선반)
   - sme: 소비재 수입 (HS 6109: 티셔츠)
   - 연차별 필드 범위와 이벤트는 상기 표 참조
   - task_specific_data에 calc_config 포함:
     {"calc_type": "customs_valuation", "additions_enabled": true/false, ...}

4. CalcPanel customs_valuation 템플릿 확장
   frontend/src/components/panels/CalcPanel.tsx에
   기존 "customs" 템플릿을 확장하여 가산/공제 입력 필드 추가

5. EventBar 이벤트 (senior/manager)
   - "세관 보완요구: HS코드 확인 필요" 이벤트
   - events 배열에 {"trigger": "submit", "type": "supplement_request", ...}

6. task_data_flows (2개)
   - LC_OPEN → IM_DEC (reference): L/C 번호, 금액
   - IM_CONTRACT → IM_DEC (reference): 거래처, 물품 정보

docs/PROGRESS.md 업데이트. Git 커밋: "Step 5.5: T26 수입신고서 시드 (45필드, 9시나리오)"
```

---

## Step 5.6: T27 보세화물 관리

### 프롬프트

```
Step 5.6: T27 보세화물 관리 시드를 구현해줘.

■ 시드 스크립트: backend/scripts/seed_bonded_scenarios.py

1. task_fields (~8개)
   - 장치장소(CY/CFS), 반입일, 장치기간(calculated: 현재-반입일),
     장치기간만료일, 체화료여부, 반출신청여부, 보세운송번호, 비고

2. scenarios (1종)
   - NCS/staff: 보세구역 장치 후 통관 대기. 장치기간 3개월 관리

3. 피드백: 장치기간 초과 경고 ("장치기간 6개월 초과 시 매각 대상")

docs/PROGRESS.md 업데이트. Git 커밋: "Step 5.6: T27 보세화물 관리 시드"
```

---

## Step 5.7: T28 화물 추적 + 이슈

### 설계

| 항목 | 값 |
|---|---|
| 시나리오 | 2종 (정상 도착 / 지연+사고) |
| 패널 | FormPanel + EmailEditorPanel |
| UI | 타임라인 + 이벤트 방식 |
| 특이사항 | task_specific_data에 tracking_events 배열 |

### 프롬프트

```
Step 5.7: T28 화물 추적 + 이슈 시드를 구현해줘.

■ 시드 스크립트: backend/scripts/seed_cargo_track_scenarios.py

1. task_fields (~10개)
   - bl_no, vessel_name, etd, eta, current_status(select),
     delay_reason, delay_days, cargo_condition, action_taken, email_to_forwarder

2. scenarios (2종)
   - 정상 도착(NCS/staff): 부산항 도착. 타임라인 이벤트 5개
     (선적→출항→중간기항→입항→하역)
   - 지연+사고(sme/staff): 태풍으로 3일 지연. 포워더에게 상황확인 이메일 작성
     tracking_events에 {"type": "delay", "reason": "기상악화", ...}

3. EmailEditorPanel: 지연 시나리오에서 포워더에게 상황 확인 이메일 작성
   layout_desktop.right에 EmailEditorPanel 배치

docs/PROGRESS.md 업데이트. Git 커밋: "Step 5.7: T28 화물 추적 시드"
```

---

## Step 5.8: T29 D/O 교환 + 내륙운송

### 프롬프트

```
Step 5.8: T29 D/O 교환 + 내륙운송 시드를 구현해줘.

■ 시드 스크립트: backend/scripts/seed_do_scenarios.py

1. task_fields (~12개)
   - bl_no, shipping_line, do_fee, thc(Terminal Handling Charge),
     wharfage, doc_fee, total_charges(calculated),
     inland_transport_type(select: 트럭/철도), destination,
     transport_cost, delivery_date, remarks

2. scenarios (2종)
   - NCS/staff: 부산항 D/O 교환. 비용 명세 작성 (DO Fee + THC + Wharfage)
   - sme/staff: 인천항 D/O 교환 + 내륙운송(트럭) 수배

3. reference_docs: doc_type "ARRIVAL_NOTICE" (화물도착통지서)
4. task_data_flows: CARGO_TRACK → DO (reference): B/L 정보, 도착일 전달

docs/PROGRESS.md 업데이트. Git 커밋: "Step 5.8: T29 D/O 교환 시드"
```

---

## Step 5.9: T30 Demurrage 관리

### 설계

| 항목 | 값 |
|---|---|
| 시나리오 | 2종 (Free Time 내 반출 / 초과) |
| 패널 | CalcPanel + EmailEditorPanel |
| CalcPanel | demurrage 템플릿 사용 (이미 구현됨) |
| 요율 | Free 5일, 1-3일=$50, 4-7일=$100, 8일+=$150 |

### 프롬프트

```
Step 5.9: T30 Demurrage 관리 시드를 구현해줘.

■ 시드 스크립트: backend/scripts/seed_demurrage_scenarios.py

1. task_fields (~8개)
   - container_no, free_time_days, arrival_date, pickup_date,
     actual_days(calculated), over_days(calculated),
     demurrage_amount(calculated), email_to_carrier

2. scenarios (2종)
   - Free Time 내(NCS/staff): 5일 내 반출 성공. Demurrage 0
   - 초과(sme/staff): 12일 사용 (7일 초과).
     CalcPanel으로 계산: 3일×$50 + 4일×$100 = $550
     선사에게 Demurrage 감면 요청 이메일 작성

3. CalcPanel: 기존 "demurrage" 템플릿 활용
   task_specific_data에 {"calc_type": "demurrage", "calc_config": {"free_days": 5}}

docs/PROGRESS.md 업데이트. Git 커밋: "Step 5.9: T30 Demurrage 관리 시드"
```

---

## Step 5.10: T31 화물 검수/보험청구

### 설계

| 항목 | 값 |
|---|---|
| 시나리오 | 2종 (파손 / 수량부족) |
| 패널 | FormPanel + EmailEditorPanel |
| 참조문서 | DAMAGE_REPORT, INSURANCE_CLAIM |
| ICC 약관 | icc_clauses.json 참조 |

### 프롬프트

```
Step 5.10: T31 화물 검수/보험청구 시드를 구현해줘.

■ 시드 스크립트: backend/scripts/seed_inspect_scenarios.py

1. task_fields (~15개)
   - section "inspection": bl_no, container_no, inspection_date,
     damage_type(select: 파손/수량부족/변질), damage_description,
     damage_quantity, damage_amount
   - section "insurance": insurance_policy_no, icc_clause(select: A/B/C),
     insured_amount, claim_amount(calculated), claim_date
   - section "report": surveyor_name, survey_report_no, action_required

2. scenarios (2종)
   - 파손(NCS/staff): 컨테이너 내부 파손 발견. ICC(A) 전위험담보.
     사고보고서 작성 + 보험청구서 작성
   - 수량부족(sme/staff): 계약수량 대비 5% 부족. ICC(C) 적용.
     선사/수출자 클레임 이메일 + 보험사 통보

3. reference_docs: DAMAGE_REPORT 양식 + INSURANCE_CLAIM 양식
4. feedbacks: 보험 담당자 관점 ("ICC(A) 약관에 따라 보상 가능합니다" 등)

docs/PROGRESS.md 업데이트. Git 커밋: "Step 5.10: T31 화물 검수/보험청구 시드"
```

---

## Step 5.11: T32 수입 회계처리

### 프롬프트

```
Step 5.11: T32 수입 회계처리 시드를 구현해줘.

■ 시드 스크립트: backend/scripts/seed_im_acct_scenarios.py

1. task_fields (~12개)
   - section "entry": journal_date, account_debit(select), account_credit(select),
     amount_krw, description, reference_no
   - section "landed_cost": purchase_price, customs_duty, vat_amount, freight_cost,
     insurance_cost, thc, total_landed_cost(calculated)

2. scenarios (2종)
   - NCS/staff: 기본 수입 회계전표 작성 (차변: 원재료/대변: 외상매입금+미지급관세)
   - large_corp/senior: Landed Cost 계산 포함.
     총 수입원가 = 물품대금 + 관세 + 운임 + 보험 + THC + 통관비용

3. reference_docs: ACCOUNTING_SLIP 양식
4. CalcPanel: Landed Cost 항목별 합산
5. task_data_flows: IM_DEC → IM_ACCT (reference): 과세가격, 세액 전달

docs/PROGRESS.md 업데이트. Git 커밋: "Step 5.11: T32 수입 회계처리 시드"
```

---

## Step 5.12: T33 수입원가 분석 보고

### 프롬프트

```
Step 5.12: T33 수입원가 분석 보고 시드를 구현해줘.

■ 시드 스크립트: backend/scripts/seed_im_cost_scenarios.py

1. task_fields (~10개)
   - product_name, purchase_price_usd, exchange_rate, purchase_price_krw(calculated),
     duty_amount, logistics_cost, insurance_cost, other_costs,
     total_cost(calculated), cost_per_unit(calculated), margin_analysis

2. scenarios (2종)
   - NCS/senior: 단일 품목 원가분석 보고서
   - large_corp/manager: 복수 품목 비교 원가분석 + 개선 제안

3. 레이아웃: ReportPanel 중심
4. task_data_flows: IM_ACCT → IM_COST (reference): Landed Cost 데이터

docs/PROGRESS.md 업데이트. Git 커밋: "Step 5.12: T33 수입원가 분석 보고 시드"
```

---

## Step 5.13: T34 환노출 분석

### 설계

| 항목 | 값 |
|---|---|
| 시나리오 | 3종 (Tier별 규모 차이) |
| 패널 | CalcPanel + ChartPanel + ReportPanel |
| 특이사항 | Tier별: NCS=소액($50K), 대기업=대형($2M), 중소=중간($200K) |

### 프롬프트

```
Step 5.13: T34 환노출 분석 시드를 구현해줘.

■ 시드 스크립트: backend/scripts/seed_fx_exposure_scenarios.py

1. task_fields (~12개)
   - exposure_currency(select), exposure_amount, current_rate,
     budget_rate, rate_change_scenario(select: +5%/-5%/+10%/-10%),
     exposure_gain_loss(calculated), hedging_ratio, hedged_amount(calculated),
     unhedged_amount(calculated), risk_assessment, recommendation

2. scenarios (3종)
   - NCS/staff: $50,000 수출대금. 환율 1,350원 기준. ±5% 시나리오
   - large_corp/senior: $2,000,000 수입대금. 다통화 노출. ±10% 시나리오
   - sme/staff: $200,000 수출입 혼합. 자연헤지 검토

3. CalcPanel: "exchange" 템플릿 확장. 시나리오별 손익 계산
4. ChartPanel: 환율 변동 시나리오별 손익 차트
5. ReportPanel: 환위험 분석 보고서 양식

docs/PROGRESS.md 업데이트. Git 커밋: "Step 5.13: T34 환노출 분석 시드"
```

---

## Step 5.14: T35 선물환 헤지

### 프롬프트

```
Step 5.14: T35 선물환 헤지 시드를 구현해줘.

■ 시드 스크립트: backend/scripts/seed_fx_hedge_scenarios.py

1. task_fields (~10개)
   - hedge_type(select: 선물환매도/선물환매입), contract_amount,
     spot_rate, forward_rate, swap_point, maturity_date,
     settlement_amount_krw(calculated), hedge_cost(calculated),
     bank_name, remarks

2. scenarios (3종)
   - NCS/staff: 수출대금 선물환매도. 3개월 만기. 스왑포인트 -15원
   - large_corp/senior: 수입대금 선물환매입. 6개월 만기. 대금액 헤지 전략
   - sme/staff: 소금액 선물환. 은행 수수료 비교

3. CalcPanel: 선물환 손익 시뮬레이션
   현물환율 vs 선물환율 비교, 만기 시 실제 환율별 손익

docs/PROGRESS.md 업데이트. Git 커밋: "Step 5.14: T35 선물환 헤지 시드"
```

---

## Step 5.15: T36 외국환거래 신고

### 프롬프트

```
Step 5.15: T36 외국환거래 신고 시드를 구현해줘.

■ 시드 스크립트: backend/scripts/seed_fx_report_scenarios.py

1. task_fields (~10개)
   - report_type(select: 지급/수령), transaction_type(select),
     counterparty_name, counterparty_country, amount, currency,
     transaction_date, purpose_code, bank_name, report_deadline

2. scenarios (1종)
   - NCS/staff: $50,000 이상 외국환 지급 신고서 작성

3. 레이아웃: FormPanel 단일 (참조문서 없음)

docs/PROGRESS.md 업데이트. Git 커밋: "Step 5.15: T36 외국환거래 신고 시드"
```

---

## Step 5.16: T37 클레임 대응 ⭐ (6종 시나리오)

### 설계

| 항목 | 값 |
|---|---|
| 시나리오 | 6종 (3유형 × 2역할) |
| 패널 | FormPanel + ChatPanel + EmailEditorPanel |
| 유형 | 수량 클레임, 품질 클레임, 지연 클레임 |
| 역할 | 수출자 입장, 수입자 입장 |

### 시나리오 매트릭스

| # | 유형 | 역할 | Tier | 상황 |
|---|---|---|---|---|
| 1 | 수량 | 수출자 | NCS/staff | 바이어가 수량 부족 클레임. 사내보고 + 바이어 이메일 |
| 2 | 수량 | 수입자 | sme/staff | 수출자에게 수량 부족 통보. 증빙자료 첨부 |
| 3 | 품질 | 수출자 | NCS/senior | 바이어가 품질 불량 클레임. ChatPanel 협상 |
| 4 | 품질 | 수입자 | large_corp/senior | 수출자에게 품질 불량 통보 + 보상 요청 |
| 5 | 지연 | 수출자 | sme/staff | 선적 지연 사과 + 대안 제시 |
| 6 | 지연 | 수입자 | large_corp/staff | 수출자에게 지연 페널티 통보 |

### 프롬프트

```
Step 5.16: T37 클레임 대응 시드를 구현해줘.

■ 시드 스크립트: backend/scripts/seed_claim_scenarios.py

1. task_fields (~15개)
   - section "claim": claim_type(select), claim_role(select: exporter/importer),
     claim_date, product_name, order_no, claim_description
   - section "detail": claimed_amount, evidence_docs, damage_photos
   - section "response": response_type(select: 전액보상/일부보상/거절/재선적),
     response_amount, response_deadline
   - section "communication": internal_report, external_email

2. scenarios (6종) — 상기 매트릭스 참조
   - ChatPanel 사용 시나리오(품질 수출자): 바이어와 협상 채팅
     task_specific_data에 chat_config 포함
   - EmailEditorPanel: 모든 시나리오에서 클레임 관련 이메일 작성

3. 레이아웃: 3-col (FormPanel + ChatPanel/EmailEditorPanel)
4. feedbacks: 사내 상사 + 거래처 관점 이중 피드백

docs/PROGRESS.md 업데이트. Git 커밋: "Step 5.16: T37 클레임 대응 시드 (6종)"
```

---

## Step 5.17: T38 원산지 검증 대응

### 프롬프트

```
Step 5.17: T38 원산지 검증 대응 시드를 구현해줘.

■ 시드 스크립트: backend/scripts/seed_origin_verify_scenarios.py

1. task_fields (~12개)
   - verification_type(select: 직접검증/간접검증), requesting_country,
     fta_agreement, hs_code, product_name, origin_criteria,
     rvc_value, ctc_satisfied, bom_available,
     response_deadline, explanation_letter, supporting_docs

2. scenarios (2종)
   - NCS/senior: 한-아세안 FTA 직접검증 대응. RVC 기준 소명서 작성
   - large_corp/manager: 한-EU FTA 간접검증 대응. 공급자 확인서 수집 + 소명서

3. EmailEditorPanel: 세관/검증기관에 소명서 회신 이메일 작성
4. reference_docs: C/O 원본, BOM, 원산지확인서

docs/PROGRESS.md 업데이트. Git 커밋: "Step 5.17: T38 원산지 검증 대응 시드"
```

---

## Step 5.18: T39 전시회 후속 업무 (리디자인: 3단계 순차)

### 설계

| 단계 | 패널 | 내용 |
|---|---|---|
| 1. 명함 정리 | FormPanel | 전시회 수집 명함 데이터 입력. 유망도 평가(A/B/C) |
| 2. 이메일 팔로업 | EmailEditorPanel | 유망 바이어에게 팔로업 이메일 작성 |
| 3. 출장 보고서 | ReportPanel | 전시회 참가 결과 보고서 작성 |

### 프롬프트

```
Step 5.18: T39 전시회 후속 업무 시드를 구현해줘.

■ 시드 스크립트: backend/scripts/seed_exhibition_scenarios.py

1. task_fields (~15개)
   - section "card": company_name, contact_name, position, email, phone,
     country, product_interest, meeting_note, prospect_grade(select: A/B/C)
   - section "followup": email_subject, email_body, follow_up_date
   - section "report": exhibition_name, exhibition_date, total_contacts,
     grade_a_count, key_findings, action_plan

2. scenarios (3종)
   - NCS/staff: 명함 5장 정리 + A등급 바이어 이메일 팔로업
   - large_corp/senior: 명함 10장 정리 + 3건 팔로업 + 간단 보고
   - sme/manager: 명함 정리 + 팔로업 + 출장 보고서 작성

3. 3단계 순차 처리를 task_specific_data의 steps 배열로 구현
   {"steps": ["card_input", "email_followup", "report"]}

4. 유망도 판단 기준 (가이드에 포함):
   - A등급: 구체적 수량/가격 논의, 샘플 요청
   - B등급: 관심 표명, 카탈로그 요청
   - C등급: 인사 교환만, 구체적 관심 없음

docs/PROGRESS.md 업데이트. Git 커밋: "Step 5.18: T39 전시회 후속 업무 시드"
```

---

## Step 5.19: T40 실적분석/보고 ⭐ (연차별 다른 UI)

### 설계 — 3가지 완전히 다른 레이아웃

| Career | 레이아웃 | 핵심 패널 | 작업 내용 |
|---|---|---|---|
| staff (사원) | 엑셀형 | FormPanel (테이블 입력) | 수출입 실적 데이터 정리 |
| senior (대리) | 이메일형 | EmailEditorPanel | 간단 실적 보고 이메일 |
| manager (과장) | 보고서형 | ReportPanel + ChartPanel | 전략 실적분석 보고서 |

### DB 마이그레이션 (Step 5.0에서 처리)
task_layouts 테이블에 career_level 컬럼 추가.
T40은 3개의 task_layouts 레코드:
- (PERFORMANCE_001, career_level=staff) → 엑셀형 레이아웃
- (PERFORMANCE_001, career_level=senior) → 이메일형 레이아웃
- (PERFORMANCE_001, career_level=manager) → 보고서형 레이아웃

### 프롬프트

```
Step 5.19: T40 실적분석/보고 시드를 구현해줘. (연차별 다른 UI)

■ 시드 스크립트: backend/scripts/seed_performance_scenarios.py

1. task_fields — 연차별로 다른 필드 세트
   - staff용 (~10개): month, product_name, destination, quantity_export,
     amount_export_usd, quantity_import, amount_import_usd,
     balance(calculated), yoy_growth, remarks
   - senior용 (~8개): email_to, email_subject, period, summary,
     key_achievements, issues, next_steps, attachment_list
   - manager용 (~12개): report_title, period, total_export, total_import,
     trade_balance, top_products, top_markets, growth_analysis,
     risk_factors, strategic_recommendations, chart_data, conclusion

2. task_layouts (3개, career_level별)
   - staff: {"top":"ScenarioBar", "center":{"panel":"FormPanel","width":"100%"}, "bottom":"FeedbackPanel"}
   - senior: {"top":"ScenarioBar", "center":{"panel":"EmailEditorPanel","width":"100%"}, "bottom":"FeedbackPanel"}
   - manager: {"top":"ScenarioBar", "left":{"panel":"ChartPanel","width":"40%"}, "center":{"panel":"ReportPanel","width":"60%"}, "bottom":"FeedbackPanel"}

3. scenarios (6종, 3-Career × 2-Tier)
   - staff/NCS: 월간 수출입 실적 데이터 정리 (엑셀형 입력)
   - staff/sme: 분기 실적 데이터 정리
   - senior/NCS: 팀장에게 월간 실적 보고 이메일
   - senior/large_corp: 본부장에게 분기 실적 요약 이메일
   - manager/NCS: 반기 전략 실적분석 보고서 + 시장별 차트
   - manager/large_corp: 연간 종합 실적분석 보고서 + 전략 제안

4. 프론트엔드 레이아웃 로딩 로직 수정
   기존: GET /api/tasks/{task_id}/layout → 1개 레이아웃
   변경: career_level 쿼리 파라미터 추가
   GET /api/tasks/{task_id}/layout?career_level=staff
   career_level이 없으면 career_level=NULL (기본 레이아웃) 반환

5. 백엔드 라우터 수정
   routers/tasks.py의 get_task_layout에 career_level 파라미터 추가
   WHERE task_id=:id AND (career_level=:cl OR career_level IS NULL)
   ORDER BY career_level DESC NULLS LAST LIMIT 1

docs/PROGRESS.md 업데이트. Git 커밋: "Step 5.19: T40 실적분석/보고 시드 (3-UI)"
```

---

## Step 5.20: T41 휴면 바이어 재활성화

### 프롬프트

```
Step 5.20: T41 휴면 바이어 재활성화 시드를 구현해줘.

■ 시드 스크립트: backend/scripts/seed_dormant_scenarios.py

1. task_fields (~8개)
   - buyer_name, last_order_date, dormant_period, contact_email,
     reactivation_reason, email_subject, email_body, follow_up_plan

2. scenarios (1종)
   - NCS/staff: 6개월 미거래 바이어에게 재활성화 이메일.
     신제품/할인 오퍼 포함. 이메일 중심 레이아웃

3. 레이아웃: EmailEditorPanel 100% center
4. feedbacks: 바이어 반응 시뮬 ("관심 있습니다. 샘플 보내주세요" 등)

docs/PROGRESS.md 업데이트. Git 커밋: "Step 5.20: T41 휴면 바이어 재활성화 시드"
```

---

## Step 5.21: T42 인증수출자 자체평가

### 프롬프트

```
Step 5.21: T42 인증수출자 자체평가 시드를 구현해줘.

■ 시드 스크립트: backend/scripts/seed_cert_exp_scenarios.py

1. task_fields (20개 — 체크리스트 항목)
   - 원산지관리 체계(5개): 담당자지정, 교육이수, 원산지관리매뉴얼,
     원산지검증대비, 원산지확인서관리
   - 서류관리(5개): BOM관리, 제조공정도, 원자재구매기록,
     수출신고필증보관, C/O발급이력
   - 회계관리(5개): 원가계산체계, 재고관리, 회계장부정합성,
     세관감사대비, 내부통제
   - 법규준수(5개): 관세법위반이력, FTA특혜적용이력, 보정신고이력,
     수출입안전관리, 법규교육이수

2. scenarios (1종)
   - NCS/manager: 인증수출자 갱신 자체평가. 20항목 체크리스트 작성

3. 각 체크리스트 항목은 select (적합/부분적합/부적합/해당없음)

docs/PROGRESS.md 업데이트. Git 커밋: "Step 5.21: T42 인증수출자 자체평가 시드"
```

---

## Step 5.22: T43 수정신고/경정청구

### 설계

| 유형 | 상황 | 핵심 |
|---|---|---|
| 수정신고 | 과소신고 발견 → 자진 수정 | 세액 차이 + 가산세 계산 |
| 경정청구 | 과다납부 발견 → 환급 청구 | 환급액 계산 + 청구서 작성 |

### 프롬프트

```
Step 5.22: T43 수정신고/경정청구 시드를 구현해줘.

■ 시드 스크립트: backend/scripts/seed_amend_dec_scenarios.py

1. task_fields (~15개)
   - section "original": original_dec_no, original_tax_amount, original_hs_code,
     original_customs_value
   - section "amended": corrected_hs_code, corrected_customs_value,
     corrected_tax_amount, difference(calculated)
   - section "penalty": amendment_type(select: 수정신고/경정청구),
     additional_tax(calculated), penalty_rate, penalty_amount(calculated)
   - section "application": application_date, reason, supporting_docs

2. scenarios (2종)
   - 수정신고(NCS/senior): HS코드 오류 → 관세 과소납부 발견.
     세액 차이 + 가산세(10%) 계산. CalcPanel 사용
   - 경정청구(large_corp/manager): 관세율 과다적용 발견.
     환급액 계산 + 경정청구서 작성

3. CalcPanel: 세액 차이 계산 + 가산세 계산

docs/PROGRESS.md 업데이트. Git 커밋: "Step 5.22: T43 수정신고/경정청구 시드"
```

---

## Step 5.23: T44 사업계획서

### 설계

| 유형 | 시장 | 핵심 |
|---|---|---|
| 신시장 진출 | 신규 국가/품목 | 시장분석 + 진출전략 + 수익전망 |
| 기존시장 확대 | 기존 거래선 | 실적분석 + 확대전략 + 투자계획 |

### 프롬프트

```
Step 5.23: T44 사업계획서 시드를 구현해줘. (과장급 한정)

■ 시드 스크립트: backend/scripts/seed_biz_plan_scenarios.py

1. task_fields (~15개)
   - section "overview": plan_title, plan_period, target_market, target_product
   - section "analysis": market_size, market_growth, competitors,
     swot_strengths, swot_weaknesses, swot_opportunities, swot_threats
   - section "strategy": entry_strategy, pricing_strategy, marketing_plan,
     logistics_plan, risk_mitigation
   - section "financial": revenue_projection, cost_estimate, break_even,
     roi_estimate, budget_request

2. scenarios (2종, 과장급 한정)
   - 신시장 진출(NCS/manager): 인도네시아 화장품 시장 진출 사업계획서
   - 기존시장 확대(large_corp/manager): 베트남 기존 바이어 거래 확대 계획서

3. 레이아웃: ReportPanel 100% center
4. 피드백: 임원/부서장 관점 ("시장분석은 좋은데, 리스크 대응이 부족해요" 등)

docs/PROGRESS.md 업데이트. Git 커밋: "Step 5.23: T44 사업계획서 시드"
```

---

## Step 5.24: 수입 체인A→B→C→D 플로우 테스트

### 프롬프트

```
Step 5.24: 수입 체인 관통 테스트를 실행해줘.

■ 테스트 스크립트: backend/scripts/test_phase5_import_chain.py

1. 체인A 검증:
   - 수입계약(T22) 시나리오 로딩 → 정답 제출 → 평가 → trade_data에 import_contract 저장
   - L/C 개설(T23) 시나리오에서 수입계약 데이터 참조 확인
   - 구매확인서(T24) 로딩 확인

2. 체인B 검증:
   - 수입요건(T25) 시나리오 로딩 (3업종)
   - 수입신고서(T26) 시나리오에서 L/C 데이터 참조 확인
   - 과세가격 계산 정확성 검증
   - 보세화물(T27) 로딩 확인

3. 체인C 검증:
   - 화물추적(T28) → D/O 교환(T29) 데이터 흐름
   - Demurrage(T30) CalcPanel 계산 정확성
   - 화물검수(T31) 시나리오 로딩

4. 체인D 검증:
   - 수입회계(T32)에서 수입신고서 과세가격/세액 참조
   - 수입원가(T33)에서 Landed Cost 데이터 참조

5. 교차 체인:
   - 6개 task_data_flows 연결성 검증
   - 각 플로우의 field_mappings 키가 trade_data_schema.json에 존재하는지 확인

docs/PROGRESS.md 업데이트. Git 커밋: "Step 5.24: 수입 체인 관통 테스트"
```

---

## Step 5.25: 공통/심화 모듈 테스트

### 프롬프트

```
Step 5.25: 공통 모듈 + 심화 모듈 테스트를 실행해줘.

■ 테스트 스크립트: backend/scripts/test_phase5_common.py

1. 환율관리 (T34~T36):
   - 환노출 분석 시나리오 로딩 + CalcPanel 계산 검증
   - 선물환 헤지 시뮬레이션 정확성
   - 외환신고 양식 검증

2. 이슈대응 (T37~T38):
   - 클레임 6종 시나리오 모두 로딩 확인
   - ChatPanel/EmailEditorPanel 설정 확인
   - 원산지 검증 소명서 양식 확인

3. 보고서 (T39~T41):
   - 전시회 후속 3단계 순차 처리 확인
   - T40 연차별 레이아웃 분기 (career_level 쿼리) 검증
   - 휴면 바이어 이메일 시나리오 확인

4. 심화 (T42~T44):
   - 인증수출자 20항목 체크리스트 확인
   - 수정신고 세액 차이 계산 정확성
   - 사업계획서 과장급 한정 로딩 확인

5. 전체 시나리오 validator 통과 확인
   backend/scripts/validate_scenario.py 실행

docs/PROGRESS.md 업데이트. Git 커밋: "Step 5.25: 공통/심화 모듈 테스트"
```

---

## Step 5.26: Phase 5 통합 + Git 커밋

### 프롬프트

```
Step 5.26: Phase 5 최종 통합을 완료해줘.

1. 전체 시드 데이터 수량 확인:
   - tasks: 44개 (변경 없음)
   - scenarios: 114(기존) + 62(Phase 5) = 176개
   - task_fields: 228(기존) + Phase 5 추가분
   - task_layouts: 21(기존) + 23(Phase 5) + 2(T40 추가 레이아웃) = 46개
   - task_guide_texts: 684(기존) + Phase 5 추가분
   - task_data_flows: 24(기존) + 6(Phase 5) = 30개

2. 프론트엔드 빌드 확인:
   docker-compose exec frontend npx next build

3. 백엔드 import 확인:
   docker-compose exec backend python -c "from app.main import app; print('OK')"

4. docs/PROGRESS.md 최종 업데이트:
   - Phase 5 모든 Step 체크박스 완료
   - Phase 5 완료 기준 충족 여부 확인
   - Phase 6 다음 진행 준비

Git 커밋: "Phase 5 완료: 수입 전체 + 공통 + 심화 모듈 (23개 태스크, 62개 시나리오)"
```

---

## Phase 5 완료 기준

```
- ✅ T22~T44 (23개) 모두 시드 완료
- ✅ 수입 체인A→B→C→D 플로우 정상 (6개 data_flow)
- ✅ 공통 모듈 전체 동작 (환율 3개 + 이슈 2개 + 보고서 3개)
- ✅ 심화 모듈 전체 동작 (3개)
- ✅ Phase 5 모든 시나리오 validator 통과
- ✅ T40 연차별 레이아웃 분기 동작
- ✅ DocViewerPanel 수입 문서 9개 템플릿 추가
- ✅ CalcPanel customs_valuation 확장
- ✅ trade_data_schema.json 21개 키 추가
- ✅ trade_data_manager.py 23개 매핑 추가
```

---

## 시나리오 수량 총괄

| 그룹 | 태스크 수 | 시나리오 수 | 비고 |
|---|---|---|---|
| 수입 체인A | 3 | 8 | T22(3)+T23(4)+T24(1) |
| 수입 체인B | 3 | 13 | T25(3)+T26(9)+T27(1) |
| 수입 체인C | 4 | 8 | T28(2)+T29(2)+T30(2)+T31(2) |
| 수입 체인D | 2 | 4 | T32(2)+T33(2) |
| 공통 환율 | 3 | 7 | T34(3)+T35(3)+T36(1) |
| 공통 이슈 | 2 | 8 | T37(6)+T38(2) |
| 공통 보고서 | 3 | 10 | T39(3)+T40(6)+T41(1) |
| 심화 | 3 | 5 | T42(1)+T43(2)+T44(2) |
| **합계** | **23** | **63** | |
