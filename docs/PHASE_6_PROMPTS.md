# Phase 6: 마무리 통합 — 전체 프롬프트 마스터

> 외부 API 연동, AI 평가 완성, 크로스 체인 관통, 대시보드/포트폴리오 완전 교체,
> OAuth 소셜 로그인, 단위 테스트, CI/CD, 배포까지 — 프로젝트 최종 완성.

---

## ⚠️ Phase 6 공통 규칙

### 매 Step 완료 시 PROGRESS.md 업데이트 필수
- trade-sim/docs/PROGRESS.md에서 마지막 완료 Step, 다음 Step, 체크박스 업데이트
- Git 커밋이 있었으면 커밋 이력에 추가
- Step 실행 로그 형식 준수

### Phase 3~5에서 확립된 코드 패턴 준수

| 패턴 | 규칙 |
|---|---|
| **레이아웃** | layout_desktop: `{top, left, center, right, bottom}` 구조. top=ScenarioBar, bottom=FeedbackPanel 고정 |
| **시나리오** | answer_keys는 서버 전용 (프론트 노출 금지). feedbacks는 normal/minor_error/major_error 3종 |
| **시드 스크립트** | 멱등성 (DELETE→INSERT). `docker-compose exec backend python -m scripts.seed_xxx` |
| **데이터 흐름** | task_data_flows: mapping_type 4종(reference, compare, auto_fill, context) |
| **보안** | ScenarioPublic만 라우터 사용. answer_keys 프론트 전송 절대 금지 |
| **콘텐츠** | "학습/실습/훈련" 금지. "업무/확인/준비/처리" 사용. 피드백은 한국어 직장 대화체 |

---

## 참조 정보

|---|---|
| 목표 | 외부API + AI평가 + 크로스체인 + 대시보드/PDF + OAuth + 테스트 + 배포 |
| 참조 | IMPLEMENTATION_CHECKLIST Phase 6 / SYSTEM_ARCHITECTURE §8.1 배포 |
| 시나리오 총 수 | 177개 (Phase 5에서 167→177 증가) |
| PDF 라이브러리 | WeasyPrint (requirements.txt에 weasyprint==62.3 설치됨) |
| AI 평가 모델 | Claude Haiku (anthropic SDK) |
| OAuth | 직접 구현 (authlib). Google + Kakao |
| 관세청 API | 3개 (관세환율정보, 품목별 수출입실적, 세관장확인대상물품). XML 응답 |

---

## 결정사항 요약

| # | 항목 | 결정 | 근거 |
|---|---|---|---|
| 1 | PDF | WeasyPrint | HTML/CSS 기반 디자인, 이미 설치됨 |
| 2 | AI 모델 | Claude Haiku | 단일 벤더, 가성비 ($0.003/회), 루브릭 채점에 적합 |
| 3 | OAuth | 직접 구현 (authlib) | 이중인증 문제 없음. 기존 JWT 체계 유지 |
| 4 | HS코드 | ~500개 (6개 핵심 품목 계층 중심) | 12,462개 전체는 불필요. 시나리오에서 사용하는 6개 HSK 기준 |
| 5 | 환율 API | 관세청 관세환율정보 | 한국은행 API 대신 사용. 수입신고 공식 환율 |
| 6 | 대시보드 | 완전 교체 (상업적/전문적) | 기존 Step 2.27 기초 대시보드 교체 |
| 7 | v1.1 | 없음 | 모든 기능을 Phase 6에 포함 |

---

## Step 목록

```
[사전 준비]
Step 6.0: 사전 점검 + 관세청 API 연동 기반 설정

[외부 데이터]
Step 6.1: 관세청 API 3개 연동 (관세환율 + 수출입실적 + 세관장확인)
Step 6.2: HS코드 데이터 시드 (~500개) + FTA PSR 시드
Step 6.3: APScheduler 스케줄러 (관세환율 주간 동기화)

[핵심 기능 완성]
Step 6.4: 크로스 체인 field_mappings 보완 + default_data 생성
Step 6.5: AI 평가 완전 구현 (Claude Haiku — 이메일 + 보고서)
Step 6.6: reports 라우터 + portfolio_settings API + Pydantic 스키마
Step 6.7: 포트폴리오 PDF 생성 서비스 (WeasyPrint + matplotlib)

[프론트엔드 완성]
Step 6.8: 대시보드 데이터 API + UI 완전 교체 (Recharts)
Step 6.9: 포트폴리오 /portfolio + /settings 페이지
Step 6.10: 에러 처리 + 로딩/스켈레톤/빈 상태 + 자동저장 UX

[인증 확장]
Step 6.11: 소셜 로그인 — Google + Kakao OAuth (authlib)

[테스트 + 검증]
Step 6.12: 5개 서비스 단위 테스트 (pytest)
Step 6.13: 수출/수입 전체 관통 테스트
Step 6.14: 계산 검증 스크립트 + 전체 통합 테스트 (177개 시나리오)

[배포]
Step 6.15: Docker 최종 + CI/CD (GitHub Actions)
Step 6.16: 배포 (Vercel + Railway) + 수동 검증 체크리스트 + Git tag v1.0.0
```

---

## Step 6.0: 사전 점검 + 관세청 API 연동 기반 설정

### 설계

| 항목 | 값 |
|---|---|
| 목적 | Phase 6 시작 전 누락 확인 + 관세청 API 호출 기반 코드 준비 |
| 산출물 | config.py 확장, xml_parser.py, 누락 스키마 생성 |
| 수정 파일 | config.py, requirements.txt |
| 신규 파일 | backend/app/utils/xml_parser.py |

### 프롬프트

```
Phase 6 시작 전 사전 점검 + 기반 설정을 진행해줘.

■ 1. config.py 환경변수 확장
backend/app/config.py에 아래 환경변수 추가:

# 관세청 공공데이터 API
CUSTOMS_API_KEY: str = ""          # 공공데이터포털 발급 API 키
CUSTOMS_API_BASE_URL: str = "http://apis.data.go.kr"

# OAuth (Phase 6.11에서 사용)
GOOGLE_CLIENT_ID: str = ""
GOOGLE_CLIENT_SECRET: str = ""
KAKAO_CLIENT_ID: str = ""
KAKAO_CLIENT_SECRET: str = ""
OAUTH_REDIRECT_BASE: str = "http://localhost:8001"  # 배포 시 변경

기존 환경변수(DATABASE_URL, JWT_*, CLAUDE_API_KEY 등)는 수정하지 않음.

■ 2. requirements.txt 패키지 추가
backend/requirements.txt에 아래 추가 (기존 패키지 유지):
- authlib>=1.3.0        # OAuth 직접 구현
- anthropic>=0.39.0     # Claude Haiku API (AI 평가)
- matplotlib>=3.9.0     # 레이더 차트 (PDF용)

※ weasyprint==62.3, httpx==0.28.1, apscheduler==3.10.4는 이미 설치됨

■ 3. XML 파서 유틸리티
backend/app/utils/xml_parser.py 생성:
- 관세청 API는 XML 응답 → dict 변환이 필요
- xml.etree.ElementTree (표준 라이브러리) 사용
- parse_customs_xml(xml_string: str) → dict 함수
- 에러 시 빈 dict 반환 (Graceful Degradation)
- 관세청 XML 공통 구조: <response><header><resultCode/resultMsg></header><body><items><item>...</item></items></body></response>

■ 4. 누락 Pydantic 스키마 확인
Phase 5까지 모델은 있지만 스키마가 없는 것들 확인:
- ReportTemplate → ReportTemplateResponse 스키마 필요 (Step 6.6에서 생성)
- PortfolioSettings → PortfolioSettingsResponse 스키마 필요 (Step 6.6에서 생성)
- ExternalDataCache → 스키마 불필요 (CacheManager가 직접 dict 반환)
여기서는 확인만 하고, 실제 생성은 Step 6.6에서 진행.

■ 5. .env.example 업데이트
.env.example과 backend/.env.example에 신규 환경변수 추가.
값은 비워두되 주석으로 설명 포함:
# 관세청 공공데이터 API (https://www.data.go.kr 에서 발급)
CUSTOMS_API_KEY=
# Google OAuth (https://console.cloud.google.com)
GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_SECRET=
# Kakao OAuth (https://developers.kakao.com)
KAKAO_CLIENT_ID=
KAKAO_CLIENT_SECRET=

■ 6. docs/PROGRESS.md Phase 6 체크박스 세분화
현재 Phase 6 섹션이 한 줄(`- [ ] Step 6.1 ~ 6.8`)로 되어있음.
이것을 Step 6.0~6.16 개별 체크박스로 교체:
- [ ] Step 6.0: 사전 점검 + 관세청 API 연동 기반 설정
- [ ] Step 6.1: 관세청 API 3개 연동
- [ ] Step 6.2: HS코드 데이터 시드 + FTA PSR 시드
...
- [ ] Step 6.16: 배포 + 수동 검증 + Git tag v1.0.0

docs/PROGRESS.md 업데이트. Git 커밋: "Step 6.0: Phase 6 사전 점검 — config 확장, XML 파서, 패키지 추가"
```

### ✅ 검증
```
Step 6.0 검증:
0. 기존 코드 상충 없음 (config.py 기존 필드 유지 확인)
1. docker-compose exec backend python -c "from app.config import get_settings; s = get_settings(); print(s.CUSTOMS_API_KEY)"
2. docker-compose exec backend python -c "from app.utils.xml_parser import parse_customs_xml; print(parse_customs_xml('<response><header><resultCode>00</resultCode></header><body><items><item><a>1</a></item></items></body></response>'))"
3. requirements.txt에 authlib, anthropic, matplotlib 존재 확인
4. .env.example에 신규 환경변수 존재 확인
```

---

## Step 6.1: 관세청 API 3개 연동

### 설계

| 항목 | 값 |
|---|---|
| 목적 | 관세청 공공데이터 API 3개를 CacheManager 연동으로 구현 |
| 산출물 | backend/app/services/customs_api_client.py |
| 수정 파일 | backend/app/routers/external.py, backend/app/services/cache_manager.py |
| API 응답 | XML → xml_parser로 dict 변환 → CacheManager에 캐싱 |

### 3개 API 상세

| API | data_type (캐시 키) | 엔드포인트 | 용도 |
|---|---|---|---|
| 관세환율정보 | `customs_exchange_rate` | 관세청 관세환율 서비스 | T26 수입신고서 과세가격, T34~36 환율관리 |
| 품목별 국가별 수출입실적 | `trade_statistics` | 관세청 수출입실적 서비스 | T10 시장조사, T33 원가분석, T40 실적보고 |
| 세관장확인대상물품 | `customs_check_items` | 관세청 세관장확인 서비스 | T08 수출요건, T25 수입요건 |

### 프롬프트

```
관세청 공공데이터 API 3개를 연동해줘.

■ 1. backend/app/services/customs_api_client.py 신규 생성

class CustomsAPIClient:
    """관세청 공공데이터 API 클라이언트. XML 응답 → dict → CacheManager 저장."""

    def __init__(self, api_key: str, base_url: str):
        self.api_key = api_key
        self.base_url = base_url

    async def fetch_exchange_rate(self, search_date: str, currency: str = "USD") -> dict:
        """
        관세환율정보 조회.
        - URL: {base_url}/서비스경로?serviceKey={key}&aply_bgnDt={date}&imxprt_tp_cd=2
        - 응답에서 추출: 통화코드, 환율, 적용기간
        - CacheManager에 저장: data_type="customs_exchange_rate", data_key=currency
        - TTL: 168시간 (7일, 주간 고시)
        """

    async def fetch_trade_statistics(self, hs_code: str, year: str, country: str = "") -> dict:
        """
        품목별 국가별 수출입실적 조회.
        - URL: {base_url}/서비스경로?serviceKey={key}&strtYymm={year}01&endYymm={year}12&hsSgn={hs_code}
        - 응답에서 추출: 수출금액, 수입금액, 수출중량, 수입중량
        - CacheManager에 저장: data_type="trade_statistics", data_key="{hs_code}:{year}"
        - TTL: 720시간 (30일)
        """

    async def fetch_customs_check_items(self, hs_code: str) -> dict:
        """
        세관장확인대상물품 조회.
        - URL: {base_url}/서비스경로?serviceKey={key}&hsSgn={hs_code}
        - 응답에서 추출: 확인대상 여부, 확인기관, 관련법령
        - CacheManager에 저장: data_type="customs_check_items", data_key=hs_code
        - TTL: 2160시간 (90일)
        """

    async def _call_api(self, endpoint: str, params: dict) -> dict:
        """
        공통 API 호출 로직.
        - httpx.AsyncClient 사용 (이미 설치됨)
        - timeout 10초
        - XML 응답 → xml_parser.parse_customs_xml() 변환
        - 에러 시 빈 dict 반환 + 로그 출력
        """

※ 실제 API URL은 공공데이터포털 서비스 상세에서 확인.
  현재는 URL 구조만 설계하고, .env에 CUSTOMS_API_KEY가 비어있으면
  API 호출을 건너뛰고 캐시만 조회하도록 Graceful Degradation 적용.

■ 2. backend/app/routers/external.py 확장
기존 3개 엔드포인트 유지 + 3개 추가:

기존 (유지):
- GET /api/external/exchange-rate?currency=USD     ← 캐시 조회만
- GET /api/external/hs-code/{code}                 ← 캐시 조회만
- GET /api/external/fta-psr/{fta}/{hs}             ← 캐시 조회만

신규 추가:
- GET /api/external/customs-exchange-rate?currency=USD&date=20260313
  → CustomsAPIClient.fetch_exchange_rate() 호출
  → 캐시 없으면 API 호출, 있으면 캐시 반환
  → 기존 /exchange-rate와 별도 (관세환율 vs 시장환율 구분)

- GET /api/external/trade-statistics?hs_code=8542&year=2025&country=
  → CustomsAPIClient.fetch_trade_statistics() 호출

- GET /api/external/customs-check?hs_code=8542321010
  → CustomsAPIClient.fetch_customs_check_items() 호출

모든 엔드포인트에 인증 필수 (get_current_user).

■ 3. Graceful Degradation 전략
- CUSTOMS_API_KEY가 빈 문자열이면 API 호출 자체를 하지 않음
- 캐시에 데이터가 있으면 만료되었어도 반환 (expired=true 표시)
- 캐시도 없으면 {"error": "데이터 없음", "message": "관세청 API 키가 설정되지 않았습니다"} 반환
- HTTP 500 대신 200으로 에러 메시지 반환 (프론트에서 처리 용이)

docs/PROGRESS.md 업데이트. Git 커밋: "Step 6.1: 관세청 API 3개 연동 — 환율/실적/세관장확인"
```

### ✅ 검증
```
Step 6.1 검증:
0. 기존 /api/external/ 엔드포인트 3개 정상 동작 확인
1. docker-compose exec backend python -c "from app.services.customs_api_client import CustomsAPIClient; print('import OK')"
2. API 키 없이 호출 시 Graceful Degradation 동작: curl http://localhost:8001/api/external/customs-exchange-rate?currency=USD
3. xml_parser와 customs_api_client 연동: 샘플 XML로 파싱 테스트
4. 기존 코드(routers/external.py) 기존 3개 엔드포인트 무영향 확인
```

---

## Step 6.2: HS코드 데이터 시드 + FTA PSR 시드

### 설계

| 항목 | 값 |
|---|---|
| 목적 | TreePanel용 HS코드 계층 데이터 + FTA PSR 기초 데이터를 캐시에 시드 |
| HS코드 규모 | ~500개 (6개 핵심 품목의 류→호→소호→HSK 계층 + 주변 품목) |
| 산출물 | backend/scripts/seed_hs_data.py, backend/scripts/seed_fta_psr_data.py |
| 저장 위치 | external_data_cache 테이블 (CacheManager 경유) |

### 6개 핵심 품목 계층

| HSK 10자리 | 품목 | 류(2) | 호(4) | 소호(6) |
|---|---|---|---|---|
| 0306171000 | 냉동새우 | 03 수산물 | 0306 갑각류 | 030617 새우류 |
| 3304991000 | 시트마스크 | 33 화장품 | 3304 미용제품 | 330499 기타 |
| 6109100000 | 면 티셔츠 | 61 편물의류 | 6109 티셔츠 | 610910 면제 |
| 7323931000 | 프라이팬 | 73 철강제품 | 7323 식탁용품 | 732393 스테인리스 |
| 8458110000 | CNC 선반 | 84 기계류 | 8458 선반 | 845811 수치제어 |
| 8542321010 | DDR5 SDRAM | 85 전기기기 | 8542 집적회로 | 854232 메모리 |

### 프롬프트

```
HS코드 계층 데이터와 FTA PSR 기초 데이터를 시드해줘.

■ 1. backend/scripts/seed_hs_data.py
CacheManager를 사용하여 external_data_cache 테이블에 HS코드 데이터 삽입.

## 시드 데이터 구조
각 HS코드를 data_type="hs_code", data_key="{코드}"로 저장.

data_value 구조:
{
  "code": "0306171000",
  "level": "hsk",           // "chapter"(류), "heading"(호), "subheading"(소호), "hsk"(10자리)
  "parent_code": "030617",
  "name_ko": "냉동 새우(Penaeus속)",
  "name_en": "Frozen shrimps and prawns (Penaeus spp.)",
  "tariff_rate": 20.0,
  "unit": "KG",
  "description": "기타 냉동 새우류, 껍데기가 있는 것인지에 상관없이"
}

## 시드 범위 (~500개)
6개 핵심 품목이 속한 류(chapter)별로:

1. 류 03 (수산물): ~40개
   - 호 0301~0309 주요 호 + 0306 하위 소호/HSK 전체

2. 류 33 (화장품): ~30개
   - 호 3301~3307 주요 호 + 3304 하위 소호/HSK 전체

3. 류 61 (편물의류): ~40개
   - 호 6101~6117 주요 호 + 6109 하위 소호/HSK 전체

4. 류 73 (철강제품): ~40개
   - 호 7301~7326 주요 호 + 7323 하위 소호/HSK 전체

5. 류 84 (기계류): ~80개
   - 호 8401~8487 주요 호 + 8458 하위 소호/HSK 전체

6. 류 85 (전기기기): ~80개
   - 호 8501~8548 주요 호 + 8542 하위 소호/HSK 전체

7. 기타 주요 류 (류 레벨만): ~190개
   - 류 01~97 전체를 류(chapter) 레벨로 등록
   - 사용자가 TreePanel에서 전체 류 목록을 볼 수 있도록

합계: ~500개

## TTL
- 8760시간 (365일). HS코드는 연 1회 개정.

## 멱등성
- 실행 시 기존 data_type="hs_code" 데이터 전체 삭제 후 재삽입

■ 2. TreePanel 데이터 소스 연결
frontend/src/components/panels/TreePanel.tsx 수정:
- 기존 SAMPLE_HS_DATA (하드코딩 7개)를 API 호출로 교체
- GET /api/external/hs-code/{code} 로 류 레벨 목록 로딩
- 하위 레벨은 lazy loading (류 클릭 → 호 로딩 → 소호 로딩)
- API 호출 실패 시 기존 SAMPLE_HS_DATA를 fallback으로 유지

수정 내용:
1. useEffect에서 GET /api/external/hs-codes?level=chapter 호출 (신규 엔드포인트)
2. 노드 클릭 시 GET /api/external/hs-codes?parent={code} 호출
3. 검색: GET /api/external/hs-codes?search={keyword} 호출

■ 3. backend/app/routers/external.py에 HS 목록 엔드포인트 추가
- GET /api/external/hs-codes?level=chapter → 류 레벨 목록 반환
- GET /api/external/hs-codes?parent=03 → 류 03 하위 호 목록 반환
- GET /api/external/hs-codes?search=새우 → 이름 검색 (name_ko 포함)
- CacheManager에서 data_type="hs_code"로 조회, level/parent/search 필터링

■ 4. backend/scripts/seed_fta_psr_data.py
6개 핵심 품목에 대한 FTA PSR 기초 데이터 시드:
- 한-아세안 FTA (0306171000): CTC (CC) — 류 변경
- 한-EU FTA (3304991000): RVC 45% 이상
- 한-미 FTA (6109100000): Yarn Forward (원사 기준)
- 한-중 FTA (7323931000): CTC (CTH) — 호 변경
- RCEP (8458110000): RVC 40% 이상
- CPTPP (8542321010): CTC (CTSH) — 소호 변경

각각 data_type="fta_psr", data_key="{FTA}:{HSK}", TTL=2160시간(90일)

docker-compose exec backend python -m scripts.seed_hs_data
docker-compose exec backend python -m scripts.seed_fta_psr_data

docs/PROGRESS.md 업데이트. Git 커밋: "Step 6.2: HS코드 500개 시드 + FTA PSR 6개 시드 + TreePanel API 연동"
```

### ✅ 검증
```
Step 6.2 검증:
0. 기존 TreePanel 기능 유지 (SAMPLE_HS_DATA fallback)
1. external_data_cache에 hs_code 레코드 ~500개 존재:
   docker-compose exec db psql -U trade_sim -d trade_sim_db -c "SELECT count(*) FROM external_data_cache WHERE data_type='hs_code'"
2. 계층 구조 정상: 류 03 → 호 0306 → 소호 030617 → HSK 0306171000
3. 검색 동작: GET /api/external/hs-codes?search=새우 → 결과 반환
4. FTA PSR 6개 시드 확인
5. TreePanel에서 류 목록 로딩 → 클릭 시 하위 로딩 동작
```

---

## Step 6.3: APScheduler 스케줄러

### 설계

| 항목 | 값 |
|---|---|
| 목적 | 관세환율 주간 자동 동기화 + 만료 캐시 정리 |
| 산출물 | backend/app/services/scheduler.py 신규 생성 (현재 파일 미존재) |
| 스케줄 | 관세환율: 매주 월요일 00:30 KST / 캐시 정리: 매일 03:00 KST |
| 패키지 | apscheduler==3.10.4 (이미 설치됨) |

### 프롬프트

```
APScheduler 스케줄러를 구현해줘.

■ 1. backend/app/services/scheduler.py
기존 파일이 있으면 내용 교체, 없으면 신규 생성.

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

scheduler = AsyncIOScheduler(timezone="Asia/Seoul")

## 스케줄 작업 2개

1. sync_customs_exchange_rate (매주 월요일 00:30 KST)
   - CustomsAPIClient.fetch_exchange_rate() 호출
   - 주요 통화 6개: USD, EUR, JPY, CNY, GBP, AUD
   - 각각 CacheManager에 저장 (TTL 168시간)
   - CUSTOMS_API_KEY가 비어있으면 건너뜀
   - 실패 시 로그 출력, 예외 전파 안 함

2. cleanup_expired_cache (매일 03:00 KST)
   - CacheManager.delete_expired() 호출
   - 만료된 캐시 레코드 정리
   - 삭제 건수 로그 출력

## 설정
- job_defaults: max_instances=1, coalesce=True (중복 실행 방지)
- misfire_grace_time: 3600초 (서버 재시작 후 놓친 작업 처리)

■ 2. backend/app/main.py에 스케줄러 등록
lifespan 함수에서:

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    from app.services.scheduler import scheduler, register_jobs
    register_jobs()
    scheduler.start()
    yield
    # Shutdown
    scheduler.shutdown()

※ register_jobs() 함수: scheduler.add_job()으로 2개 작업 등록
※ APP_ENV="test" 일 때는 스케줄러 시작 안 함 (테스트 환경)

■ 3. 수동 실행 엔드포인트 (개발/관리용)
backend/app/routers/external.py에 추가:
- POST /api/external/sync-exchange-rates (관리자 전용)
  → sync_customs_exchange_rate() 수동 실행
  → 응답: {"synced_currencies": ["USD", "EUR", ...], "timestamp": "..."}

docs/PROGRESS.md 업데이트. Git 커밋: "Step 6.3: APScheduler — 관세환율 주간 동기화 + 캐시 정리"
```

### ✅ 검증
```
Step 6.3 검증:
0. 기존 main.py의 lifespan 함수 정상 동작 (서버 시작/종료)
1. docker-compose exec backend python -c "from app.services.scheduler import scheduler; print('scheduler OK')"
2. 서버 시작 시 "스케줄러 시작" 로그 확인
3. POST /api/external/sync-exchange-rates 호출 시 (API 키 없으면 건너뜀 확인)
4. APP_ENV=test 시 스케줄러 미시작 확인
```

---

## Step 6.4: 크로스 체인 field_mappings 보완 + default_data

### 설계

| 항목 | 값 |
|---|---|
| 목적 | 수출 체인1→2→3→4→5, 수입 체인A→B→C→D 간 field_mappings 완성 + 중간진입 default_data |
| 산출물 | backend/scripts/seed_cross_chain_mappings.py, backend/scripts/seed_default_data.py |
| 수정 파일 | backend/app/services/trade_data_manager.py |

### 크로스 체인 매핑 전체 목록

```
■ 수출 체인 간 (5개 크로스)
체인1→2: PI_001 → CI_001 (auto_fill: consignee, hs_code, quantity, unit_price, currency)
체인2→3: CI_001 → EX_DEC_001 (auto_fill: hs_code, fob_amount, consignee)
         BL_001 → EX_DEC_001 (reference: vessel, port_of_loading)
체인3→4: HS_001 → PSR_001 (context: hs_code → PSR 판정 기준)
체인4→5: CO_001 → DOC_SET_001 (reference: C/O를 서류세트에 포함)

■ 수입 체인 간 (6개 크로스 — Phase 5에서 이미 정의, 보완)
체인A→B: IM_CONTRACT_001 → LC_OPEN_001 (auto_fill: amount, beneficiary, goods)
         IM_CONTRACT_001 → IM_DEC_001 (auto_fill: seller, goods, hs_code)
체인A→B: LC_OPEN_001 → IM_DEC_001 (reference: lc_no, amount)
체인B→C: CARGO_TRACK_001 → DO_001 (context: bl_no, arrival_date)
체인B→C: IM_DEC_001 → DO_001 (reference: 수리번호)
체인C→D: IM_DEC_001 → IM_ACCT_001 (auto_fill: customs_value, duty_amount, vat_amount)
         IM_ACCT_001 → IM_COST_001 (reference: 관세/부가세 → 원가분석)
```

### 프롬프트

```
크로스 체인 매핑을 보완하고 중간진입 default_data를 생성해줘.

■ 1. backend/scripts/seed_cross_chain_mappings.py
task_data_flows 테이블에 크로스 체인 매핑 삽입.

## 기존 매핑 확인
먼저 기존 task_data_flows에 어떤 매핑이 있는지 확인:
docker-compose exec db psql -U trade_sim -d trade_sim_db -c "
SELECT from_task_id, to_task_id, mapping_type
FROM task_data_flows
WHERE from_task_id LIKE '%_001' AND to_task_id LIKE '%_001'
ORDER BY from_task_id"

## 누락된 매핑만 추가
위에서 없는 것만 INSERT. 멱등성: 중복 방지를 위해 (from_task_id, to_task_id) 조합 확인 후 INSERT (UniqueConstraint 존재).

각 매핑의 field_mappings JSONB 구조:
{
  "mappings": [
    {"source_field": "hs_code", "target_field": "hs_code", "type": "auto_fill"},
    {"source_field": "consignee", "target_field": "consignee", "type": "auto_fill"}
  ]
}

■ 2. backend/scripts/seed_default_data.py
중간진입 시 사용할 default_data 생성.
사용자가 체인 중간 태스크부터 시작할 때, 이전 태스크 데이터가 없으면
default_data를 trade_data에 주입.

## default_data 구조
trade_data_schema.json의 각 키에 대해 현실적인 기본값 설정:

예시 (CI 중간진입 시):
pi: {
  "pi_no": "PI-2026-DEFAULT",
  "buyer_name": "ABC Trading Co., Ltd.",
  "hs_code": "8542321010",
  "quantity": 10000,
  "unit_price": 3.50,
  "total_amount": 35000,
  "currency": "USD",
  "incoterms": "FOB"
}

## 저장 방식
trade_data_manager.py의 create_session() 수정:
- 세션 생성 시 이전 체인 데이터가 없으면 default_data에서 로드
- default_data는 JSON 파일로 관리: backend/data/tasks/default_trade_data.json
- 체인1(첫 번째)은 default_data 불필요 (시작점이므로)

■ 3. trade_data_manager.py 수정
_create_initial_trade_data() 또는 create_session()에서:
1. 세션의 체인 정보 확인
2. 해당 체인이 첫 번째가 아니면 이전 체인의 trade_data 확인
3. 이전 trade_data가 비어있으면 default_trade_data.json에서 해당 키 로드
4. auto_fill 매핑에 따라 현재 태스크 필드에 자동 주입

docs/PROGRESS.md 업데이트. Git 커밋: "Step 6.4: 크로스 체인 매핑 보완 + default_data 생성"
```

### ✅ 검증
```
Step 6.4 검증:
0. 기존 task_data_flows 데이터 무영향 (기존 매핑 유지)
1. 크로스 체인 매핑 존재 확인:
   docker-compose exec db psql -U trade_sim -d trade_sim_db -c "
   SELECT from_task_id, to_task_id, mapping_type FROM task_data_flows
   WHERE from_task_id IN ('PI_001','CI_001','HS_001','CO_001','IM_CONTRACT_001','IM_DEC_001')"
2. default_trade_data.json 유효한 JSON 확인
3. 중간진입 테스트: CI_001 세션 생성 시 PI default_data가 trade_data에 존재하는지
4. trade_data_manager.py import 에러 없음
```

---

## Step 6.5: AI 평가 완전 구현 (Claude Haiku)

### 설계

| 항목 | 값 |
|---|---|
| 목적 | ai_evaluator.py의 _call_ai_api() 스텁을 실제 Claude Haiku API 호출로 교체 + AI_EVAL_TASKS 등록 |
| 모델 | claude-3-5-haiku-latest (via anthropic SDK) |
| 대상 태스크 | T21 이메일 (20상황), T10/T40/T44 보고서 |
| 비용 | ~$0.003/회 (Haiku), 일 3회 제한 유지 |
| 산출물 | backend/app/services/ai_evaluator.py 부분 수정 (스텁→실제 구현) |

### AI 평가 루브릭

```
■ 이메일 (T21) — ai_rubric_email.json 기준
- 문법 30%: 영문 문법 정확성 (5점 만점)
- 용어 30%: 무역 전문용어 적절성 (5점 만점)
- 톤 20%: 비즈니스 톤 적절성 (5점 만점)
- 완성도 20%: 내용 완성도 (5점 만점)

■ 보고서 (T10, T40, T44)
- 논리성 30%: 논리 전개 (5점 만점)
- 데이터 활용 25%: 수치/근거 활용 (5점 만점)
- 형식 25%: 보고서 형식 준수 (5점 만점)
- 실행 가능성 20%: 제안의 실현 가능성 (5점 만점)
```

### 프롬프트

```
AI 평가를 Claude Haiku로 완전 구현해줘.

■ 1. backend/app/services/ai_evaluator.py 부분 수정
⚠️ 중요: 이 파일은 이미 135줄의 구현이 있음. 아래 메서드는 그대로 유지:
- can_use_ai(): 일일 사용량 체크 (KST, DB 쿼리) → 유지
- should_evaluate(): API 키 + 태스크 + 사용량 3중 확인 → 유지
- run_evaluation(): BackgroundTasks 3회 재시도 + 상태 관리 → 유지

수정 1: AI_EVAL_TASKS에 대상 태스크 등록
기존:
AI_EVAL_TASKS: set[str] = set()

변경:
AI_EVAL_TASKS: set[str] = {
    # 이메일 (T21 — 20개 하위 태스크, parent task_id로 판별)
    "EMAIL_001",
    # 보고서
    "MARKET_001",    # T10 시장조사 보고서
    "PERF_001",      # T40 실적보고서
    "BIZ_PLAN_001",  # T44 사업계획서
}
※ 실제 task_id는 tasks 테이블의 id 확인 후 정확한 값으로 조정.
※ sub_task가 있는 경우(이메일) parent task_id로 매칭되는지 should_evaluate() 로직 확인.

수정 2: _call_ai_api() 스텁을 실제 Claude Haiku 호출로 교체
기존 스텁 (return {"ai_comment": "아직 구현되지 않았습니다"})을 아래로 교체:

import anthropic
# (파일 상단 import에 추가)

class AIEvaluator 내부:

    # 기존 can_use_ai, should_evaluate, run_evaluation 유지

    async def _build_prompt(self, task_type: str, submission: dict, rubric: dict) -> str:
        """
        Claude에 보낼 프롬프트 생성.

        ■ 이메일용 시스템 프롬프트:
        "당신은 무역 실무 이메일 첨삭 전문가입니다.
         아래 루브릭에 따라 영문 무역 이메일을 평가하세요.
         각 항목을 1~5점으로 채점하고, 구체적인 개선점을 한국어로 알려주세요.
         반드시 JSON 형식으로 응답하세요."

        ■ 보고서용 시스템 프롬프트:
        "당신은 무역 실무 보고서 평가 전문가입니다.
         아래 루브릭에 따라 보고서를 평가하세요.
         각 항목을 1~5점으로 채점하고, 구체적인 피드백을 한국어 직장 대화체로 제공하세요.
         반드시 JSON 형식으로 응답하세요."

        ■ 응답 JSON 구조:
        {
          "scores": {
            "grammar": {"score": 4, "comment": "전반적으로 문법이 정확하나, 3번째 문장의 시제가..."},
            "terminology": {"score": 3, "comment": "L/C at sight는 적절하나, 'payment'보다 'settlement'가..."},
            ...
          },
          "total_score": 78,
          "overall_feedback": "전체적으로 양호한 이메일입니다. 다만...",
          "improvement_points": ["1. ...", "2. ...", "3. ..."]
        }
        """

    async def _call_claude(self, system_prompt: str, user_content: str) -> dict:
        """
        Claude API 호출.
        - anthropic.AsyncAnthropic 사용 (상단에서 초기화)
        - model: "claude-3-5-haiku-latest"
        - max_tokens: 1024
        - temperature: 0.3 (채점 일관성)
        - 응답 JSON 파싱 실패 시 기본 점수 반환
        ※ 재시도는 이미 run_evaluation()에 구현되어 있으므로 여기서는 1회만 호출.
        """

    # ※ _check_daily_limit 불필요 — 이미 can_use_ai()에서 동일 기능 구현됨. 추가하지 않음.

## 기존 로직 유지 확인
- BackgroundTasks로 비동기 실행 → submit.py:168에서 이미 연동됨 (수정 불필요)
- task_results.score_ai 컬럼에 결과 저장 (⚠️ 컬럼명 주의: ai_feedback 아님, score_ai임)
- 상태 추적: pending → processing → completed/failed → run_evaluation()에 이미 구현됨

■ 2. backend/app/routers/submit.py 연동 확인 (수정 불필요)
현재 submit.py에서 AIEvaluator 연동이 이미 완성되어 있음:
- L100: await AIEvaluator.should_evaluate(task_id, current_user.id) — AI 평가 대상 판정
- L167-168: background_tasks.add_task(AIEvaluator.run_evaluation, task_result.id) — 백그라운드 실행
- 판별 기준: AI_EVAL_TASKS에 task_id가 있는지 + API 키 존재 + 일일 한도 미초과
- ※ task.task_type 컬럼은 존재하지 않음. tasks 테이블의 ai_eval_required(Boolean) 컬럼 또는 AI_EVAL_TASKS 세트로 판별

■ 3. 보고서 루브릭 파일 추가
backend/data/tasks/ai_rubric_report.json 신규 생성:
{
  "type": "report",
  "criteria": [
    {"key": "logic", "label": "논리성", "weight": 30, "max_score": 5,
     "levels": {"1": "논리 전개 부재", "3": "기본적 논리 구조", "5": "탁월한 논리 전개"}},
    {"key": "data_usage", "label": "데이터 활용", "weight": 25, "max_score": 5, ...},
    {"key": "format", "label": "형식", "weight": 25, "max_score": 5, ...},
    {"key": "feasibility", "label": "실행가능성", "weight": 20, "max_score": 5, ...}
  ]
}

■ 4. CLAUDE_API_KEY 없을 때 Graceful Degradation
- API 키가 비어있으면 AI 평가를 건너뛰고 규칙 기반 채점만 수행
- task_results.score_ai에 {"status": "skipped", "reason": "API key not configured"} 저장
- ai_status = "skipped" (submit.py L101에서 이미 처리됨)
- 프론트에서 "AI 평가 미사용" 표시

docs/PROGRESS.md 업데이트. Git 커밋: "Step 6.5: AI 평가 완전 구현 — Claude Haiku, 이메일+보고서 루브릭"
```

### ✅ 검증
```
Step 6.5 검증:
0. 기존 submit 파이프라인 (auto_validate → rule_evaluate → calc_grade → feedback) 무영향
1. docker-compose exec backend python -c "from app.services.ai_evaluator import AIEvaluator; print('import OK')"
2. CLAUDE_API_KEY 없이 submit 시 Graceful Degradation 동작 확인
3. ai_rubric_report.json 유효한 JSON 확인
4. 기존 ai_rubric_email.json과 구조 일관성 확인
5. 일 3회 제한 로직 동작 확인
```

---

## Step 6.6: reports 라우터 + portfolio_settings API + 스키마

### 설계

| 항목 | 값 |
|---|---|
| 목적 | 누락된 reports 라우터 생성 + portfolio_settings CRUD + 스키마 2개 추가 |
| 산출물 | routers/reports.py, schemas/report.py, schemas/portfolio.py |
| 수정 파일 | main.py (라우터 등록), schemas/__init__.py |

### 프롬프트

```
reports 라우터와 portfolio_settings API를 구현해줘.

■ 1. backend/app/schemas/report.py 신규 생성
from pydantic import BaseModel
from datetime import datetime
from uuid import UUID
from typing import Any

class ReportTemplateResponse(BaseModel):
    id: UUID
    template_name: str
    template_type: str       # "monthly_report", "quarterly_report" 등
    template_data: dict | Any
    created_at: datetime

    class Config:
        from_attributes = True

■ 2. backend/app/schemas/portfolio.py 신규 생성
class PortfolioSettingsResponse(BaseModel):
    id: UUID
    user_id: UUID
    sections: list[dict] | Any   # 포트폴리오에 포함할 섹션 설정
    theme: str | None            # PDF 테마 (default/professional/minimal)
    created_at: datetime
    updated_at: datetime | None

    class Config:
        from_attributes = True

class PortfolioSettingsCreate(BaseModel):
    sections: list[dict] | None = None
    theme: str | None = "default"

class PortfolioSettingsUpdate(BaseModel):
    sections: list[dict] | None = None
    theme: str | None = None

■ 3. backend/app/routers/reports.py 신규 생성

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.utils.deps import get_current_user, get_db

router = APIRouter(prefix="/api/reports", tags=["reports"])

## 엔드포인트 4개

GET  /api/reports/templates
  → report_templates 테이블에서 전체 조회
  → response_model: list[ReportTemplateResponse]

GET  /api/reports/templates/{template_type}
  → template_type으로 필터 조회
  → 404: "해당 양식을 찾을 수 없습니다"

GET  /api/reports/portfolio-settings
  → 현재 사용자의 portfolio_settings 조회
  → 없으면 기본값으로 자동 생성 (sections: 전체 포함)

PUT  /api/reports/portfolio-settings
  → portfolio_settings 업데이트
  → request_body: PortfolioSettingsUpdate
  → 없으면 생성 (upsert)

POST /api/reports/portfolio-pdf
  → PDF 생성 + 다운로드 (Step 6.7에서 구현, 여기서는 501 반환)
  → 이 엔드포인트는 Step 6.7에서 실제 구현

■ 4. backend/app/main.py에 라우터 등록
from app.routers.reports import router as reports_router
app.include_router(reports_router)

■ 5. schemas/__init__.py 업데이트
report, portfolio 스키마 추가

docs/PROGRESS.md 업데이트. Git 커밋: "Step 6.6: reports 라우터 + portfolio_settings API + 스키마 2개"
```

### ✅ 검증
```
Step 6.6 검증:
0. 기존 9개 라우터 정상 동작 확인
1. docker-compose exec backend python -c "from app.routers.reports import router; print(f'routes: {len(router.routes)}')"
2. GET /api/reports/templates → 7개 양식 반환 확인
3. GET /api/reports/portfolio-settings → 기본값 자동 생성 확인
4. PUT /api/reports/portfolio-settings → 업데이트 정상
5. 스키마 import 에러 없음: python -c "from app.schemas.report import ReportTemplateResponse"
6. main.py에 reports_router 등록 확인 (총 10개 라우터)
```

---

## Step 6.7: 포트폴리오 PDF 생성 서비스

### 설계

| 항목 | 값 |
|---|---|
| 목적 | WeasyPrint 기반 포트폴리오 PDF 생성 + matplotlib 레이더 차트 |
| 산출물 | backend/app/services/pdf_generator.py, backend/templates/portfolio.html |
| 수정 파일 | backend/app/routers/reports.py (POST /portfolio-pdf 구현) |

### PDF 구성 (A4, 2~3페이지)

```
■ 1페이지: 업무 경험 요약
┌─────────────────────────────────────┐
│  [로고]  무역 실무 포트폴리오         │
│                                     │
│  이름: 홍길동                        │
│  프로필: NCS × 사원                  │
│  수행 태스크: 44개 중 32개 완료       │
│  평균 등급: B (78.5점)               │
│                                     │
│  ┌──────────────────────────────┐   │
│  │    역량 분포 레이더 차트       │   │
│  │    (matplotlib RadarChart)    │   │
│  │    [통관] [FTA] [서류]        │   │
│  │    [물류] [회계] [영업]        │   │
│  └──────────────────────────────┘   │
└─────────────────────────────────────┘

■ 2페이지: 수행 업무 목록
┌─────────────────────────────────────┐
│  수행 업무 상세                       │
│                                     │
│  No | 태스크명      | 등급 | 수행일   │
│  ─────────────────────────────────  │
│   1 | CI 작성       |  A  | 03/10   │
│   2 | PL 작성       |  B  | 03/10   │
│   3 | B/L 확인      |  A  | 03/11   │
│  ...                                │
│                                     │
│  등급 분포: A 12개 | B 8개 | C 7개   │
└─────────────────────────────────────┘

■ 3페이지: 우수 결과물 (선택, A등급 있을 때)
┌─────────────────────────────────────┐
│  우수 업무 결과물                     │
│                                     │
│  [1] CI 작성 — A등급 (95점)          │
│  제출 내용 요약 (주요 필드 5개)       │
│                                     │
│  [2] 영문 이메일 — A등급 (92점)       │
│  AI 평가: 문법 5/5, 용어 4/5 ...     │
│                                     │
│  [3] 수입신고서 — A등급 (90점)        │
│  과세가격 산출 정확                   │
└─────────────────────────────────────┘
```

### 프롬프트

```
포트폴리오 PDF 생성 서비스를 구현해줘.

■ 1. backend/app/services/pdf_generator.py 신규 생성

class PDFGenerator:
    """WeasyPrint 기반 포트폴리오 PDF 생성."""

    async def generate_portfolio(self, db: AsyncSession, user_id: UUID, profile_id: UUID) -> bytes:
        """
        포트폴리오 PDF 생성.
        1. task_results에서 해당 프로필의 결과 조회
        2. 등급 집계 (A/B/C/D 개수, 파트별 평균)
        3. 레이더 차트 생성 (matplotlib)
        4. HTML 템플릿 렌더링
        5. WeasyPrint로 PDF 변환
        6. bytes 반환
        """

    def _generate_radar_chart(self, part_scores: dict) -> str:
        """
        matplotlib로 레이더 차트 생성.
        - 6개 축: 통관, FTA, 서류, 물류, 회계, 영업
        - 각 축 값: 해당 파트 태스크들의 평균 점수 (0~100)
        - base64 인코딩된 PNG 이미지 반환 (HTML <img src="data:image/png;base64,...">)
        - 한글 폰트: matplotlib에서 기본 sans-serif 사용 (Docker에서 폰트 설치 필요 시 Dockerfile 수정)
        """

    def _render_html(self, data: dict) -> str:
        """
        HTML 템플릿에 데이터 주입.
        - Jinja2 또는 f-string 템플릿
        - CSS: A4 크기 (@page { size: A4; margin: 2cm; })
        - 색상: 프로페셔널 블루/그레이 톤
        - 폰트: Noto Sans KR (웹폰트)
        """

    def _convert_to_pdf(self, html: str) -> bytes:
        """WeasyPrint로 HTML → PDF 변환."""

■ 2. backend/templates/portfolio.html 신규 생성 (또는 pdf_generator.py 내 문자열)
HTML + CSS 인라인 스타일:
- @page { size: A4; margin: 2cm; }
- 헤더: 프로젝트명 + 프로필 정보
- 레이더 차트 이미지 (base64)
- 태스크 결과 테이블
- 우수 결과물 섹션

■ 3. backend/app/routers/reports.py의 POST /portfolio-pdf 구현
기존 Step 6.6에서 501을 반환하던 엔드포인트를 실제 구현:

@router.post("/portfolio-pdf")
async def generate_portfolio_pdf(
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    # 활성 프로필 조회
    # PDFGenerator.generate_portfolio() 호출
    # StreamingResponse로 PDF 반환
    # Content-Disposition: attachment; filename="portfolio_{name}.pdf"

■ 4. 테스트
더미 데이터(task_results 5개 정도)로 PDF 생성 테스트:
docker-compose exec backend python -c "
from app.services.pdf_generator import PDFGenerator
# ... 더미 데이터로 PDF 생성 → /tmp/test_portfolio.pdf 저장
"
파일 크기, 페이지 수, 차트 렌더링 확인.

docs/PROGRESS.md 업데이트. Git 커밋: "Step 6.7: 포트폴리오 PDF — WeasyPrint + matplotlib 레이더 차트"
```

### ✅ 검증
```
Step 6.7 검증:
0. 기존 reports 라우터 엔드포인트 정상 (Step 6.6 것들)
1. docker-compose exec backend python -c "from app.services.pdf_generator import PDFGenerator; print('import OK')"
2. POST /api/reports/portfolio-pdf → PDF 파일 다운로드 확인
3. PDF 내용: 프로필 정보 + 태스크 테이블 + 레이더 차트 존재
4. 한글 렌더링 정상 (깨지지 않음)
5. A4 크기 확인 (2~3페이지)
```

---

## Step 6.8: 대시보드 데이터 API + UI 완전 교체

### 설계

| 항목 | 값 |
|---|---|
| 목적 | 기존 기초 대시보드를 상업적/전문적 수준으로 완전 교체 |
| 교체 대상 | frontend/src/app/dashboard/page.tsx (Step 2.27 기초 버전) |
| 차트 | Recharts (이미 설치됨: recharts@2.14.1) |
| 신규 API | 백엔드 집계 엔드포인트 3개 추가 |

### 대시보드 UI 구성 (8개 섹션)

```
┌─────────────────────────────────────────────────────────┐
│  [1] 전체 현황 카드                                       │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐    │
│  │ 완료      │ │ 평균등급  │ │ A등급    │ │ 수행시간  │    │
│  │ 32/44    │ │   B      │ │  12개    │ │  48시간   │    │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘    │
├─────────────────────────────────────────────────────────┤
│  [2] 체인별 진행 상태              [3] 등급 분포          │
│  수출1 ████████░░ 4/5             ┌──────────┐          │
│  수출2 ██████████ 6/6             │ PieChart │          │
│  수출3 ██████░░░░ 2/3             │ A:12     │          │
│  수출4 ████░░░░░░ 1/3             │ B:8      │          │
│  수출5 ██████████ 3/3             │ C:7      │          │
│  수입A ████████░░ 2/3             │ D:5      │          │
│  수입B ██████░░░░ 3/6             └──────────┘          │
│  수입C ████████░░ 3/4                                    │
│  수입D ██████░░░░ 1/2                                    │
├─────────────────────────────────────────────────────────┤
│  [4] 파트별 역량 (RadarChart)     [5] 최근 수행 이력      │
│  ┌──────────────┐                 1. CI 작성 — A (03/10) │
│  │  RadarChart   │                 2. PL 작성 — B (03/10) │
│  │  통관/FTA/    │                 3. BL 확인 — A (03/11) │
│  │  서류/물류/   │                 4. 수출신고 — C (03/11) │
│  │  회계/영업    │                 5. PSR 판정 — B (03/12) │
│  └──────────────┘                                        │
├─────────────────────────────────────────────────────────┤
│  [6] 빠른 시작                    [7] 포트폴리오          │
│  ┌─────────────────────┐          ┌───────────────────┐  │
│  │ 다음 추천: T15 PSR  │          │ PDF 다운로드 버튼  │  │
│  │ [시작하기]           │          │ [다운로드]         │  │
│  └─────────────────────┘          └───────────────────┘  │
│                                                          │
│  [8] 수출/수입/공통 모드 바로가기                          │
│  [수출 플로우] [수입 플로우] [공통 업무]                    │
└─────────────────────────────────────────────────────────┘
```

### 프롬프트

```
대시보드를 상업적/전문적 수준으로 완전 교체해줘.

■ 1. 백엔드 집계 API 추가
backend/app/routers/profile.py에 3개 엔드포인트 추가:

GET /api/profile/{profile_id}/stats
  → 응답:
  {
    "total_tasks": 44,
    "completed_tasks": 32,
    "average_score": 78.5,
    "average_grade": "B",
    "grade_distribution": {"A": 12, "B": 8, "C": 7, "D": 5},
    "total_time_spent": 2880,  // 분 단위
    "a_grade_count": 12
  }

GET /api/profile/{profile_id}/chain-progress
  → 응답:
  {
    "chains": [
      {"chain_id": "export_1", "chain_name": "수출 체인1: 영업·계약", "total": 5, "completed": 4},
      {"chain_id": "export_2", "chain_name": "수출 체인2: 서류·선적", "total": 6, "completed": 6},
      ...
    ]
  }

GET /api/profile/{profile_id}/part-scores
  → 응답:
  {
    "parts": [
      {"part_name": "통관", "average_score": 82, "task_count": 8},
      {"part_name": "FTA", "average_score": 75, "task_count": 5},
      {"part_name": "서류", "average_score": 88, "task_count": 10},
      {"part_name": "물류", "average_score": 70, "task_count": 6},
      {"part_name": "회계", "average_score": 65, "task_count": 5},
      {"part_name": "영업", "average_score": 80, "task_count": 7}
    ]
  }

각 엔드포인트에서 task_results + tasks + chains 테이블을 JOIN 집계.
파트 분류는 tasks 테이블의 part 컬럼(String(50)) 기준. (⚠️ part_name 아님)

■ 2. frontend/src/app/dashboard/page.tsx 완전 교체
기존 파일 전체를 교체 (기존 코드 백업 불필요).

### 컴포넌트 구조
DashboardPage
├── StatsCards (전체 현황 카드 4개)
├── ChainProgress (체인별 진행률 바)
├── GradeDistribution (Recharts PieChart)
├── PartRadar (Recharts RadarChart)
├── RecentHistory (최근 5개 결과 리스트)
├── QuickStart (다음 추천 태스크 + 시작 버튼)
├── PortfolioDownload (PDF 다운로드 버튼)
└── ModeLinks (수출/수입/공통 바로가기)

### Recharts 차트 2개
1. PieChart: 등급 분포 (A=녹색, B=파란, C=노랑, D=빨강)
   - <PieChart><Pie data={gradeData} dataKey="value" ... /></PieChart>

2. RadarChart: 파트별 역량
   - <RadarChart><PolarGrid /><PolarAngleAxis /><Radar dataKey="score" ... /></RadarChart>

### 스타일
- Tailwind CSS 기반
- 카드: rounded-xl shadow-sm border
- 색상: slate/blue/green 계열 (프로페셔널)
- 반응형: sm/md/lg 3단계 그리드
  - lg: 4열 카드 + 2열 차트
  - md: 2열 카드 + 1열 차트
  - sm: 1열 전체

### 데이터 로딩
- useEffect에서 3개 API 병렬 호출 (Promise.all)
- 로딩 중: 스켈레톤 UI (Step 6.10에서 상세 구현, 여기서는 "로딩 중..." 텍스트)
- 에러 시: "데이터를 불러올 수 없습니다" 메시지

### 다음 추천 태스크 로직
- 사용자 진행 데이터에서 미완료 태스크 중 체인 순서상 다음 것을 추천
- 모두 완료 시: "모든 업무를 완료했습니다!" 메시지

docs/PROGRESS.md 업데이트. Git 커밋: "Step 6.8: 대시보드 완전 교체 — 집계 API 3개 + Recharts 차트 + 8섹션 UI"
```

### ✅ 검증
```
Step 6.8 검증:
0. 기존 프로필 API (GET /api/profile, PUT /api/profile/{id}) 정상
1. GET /api/profile/{id}/stats → 집계 데이터 반환 확인
2. GET /api/profile/{id}/chain-progress → 14개 체인 데이터
3. GET /api/profile/{id}/part-scores → 6개 파트 점수
4. next build 성공 (프론트엔드 빌드 에러 0)
5. 대시보드 페이지 렌더링: PieChart + RadarChart 표시
6. 반응형: 모바일 크기에서도 레이아웃 정상
```

---

## Step 6.9: 포트폴리오 /portfolio + /settings 페이지

### 설계

| 항목 | 값 |
|---|---|
| 목적 | 포트폴리오 미리보기/다운로드 페이지 + 사용자 설정 페이지 |
| 산출물 | frontend/src/app/portfolio/page.tsx, frontend/src/app/settings/page.tsx |
| 참조 | SYSTEM_ARCHITECTURE §7 라우트 맵: /portfolio, /settings |

### 프롬프트

```
/portfolio 페이지와 /settings 페이지를 구현해줘.

■ 1. frontend/src/app/portfolio/page.tsx 신규 생성

### 포트폴리오 페이지 구성
┌─────────────────────────────────────────┐
│  나의 무역 실무 포트폴리오               │
│                                         │
│  [섹션 설정]                             │
│  ☑ 업무 경험 요약    ☑ 수행 업무 목록    │
│  ☑ 역량 분포 차트    ☑ 우수 결과물      │
│                                         │
│  [미리보기]                              │
│  ┌─────────────────────────────────┐   │
│  │  PDF 미리보기 영역               │   │
│  │  (HTML로 렌더링, PDF와 유사)     │   │
│  │  프로필 정보 / 태스크 테이블 /   │   │
│  │  레이더 차트 / 우수 결과물       │   │
│  └─────────────────────────────────┘   │
│                                         │
│  [PDF 다운로드] [섹션 저장]              │
└─────────────────────────────────────────┘

### 기능
1. 포트폴리오 섹션 선택 (체크박스 4개)
   - GET /api/reports/portfolio-settings에서 현재 설정 로드
   - PUT /api/reports/portfolio-settings로 설정 저장

2. HTML 미리보기
   - 대시보드 API (stats, chain-progress, part-scores)에서 데이터 가져와서
   - 프론트에서 PDF와 유사한 HTML 렌더링
   - Recharts RadarChart 포함

3. PDF 다운로드 버튼
   - POST /api/reports/portfolio-pdf 호출
   - 응답 blob을 다운로드 링크로 변환
   - 파일명: "portfolio_{프로필명}_{날짜}.pdf"

■ 2. frontend/src/app/settings/page.tsx 신규 생성

### 설정 페이지 구성
┌─────────────────────────────────────────┐
│  설정                                    │
│                                         │
│  [프로필 관리]                            │
│  활성 프로필: NCS × 사원                  │
│  [프로필 변경] [새 프로필 만들기]          │
│                                         │
│  [계정 정보]                              │
│  이메일: user@example.com                │
│  로그인 방식: 이메일 / Google / Kakao     │
│  [비밀번호 변경] (이메일 로그인만)         │
│                                         │
│  [앱 설정]                               │
│  가이드 기본값: [ON ○ / ● OFF]           │
│  자동저장 간격: [30초 v]                  │
│                                         │
│  [데이터]                                │
│  포트폴리오 PDF 테마: [기본 v]            │
│  [진행 데이터 초기화] (확인 다이얼로그)    │
│                                         │
│  [로그아웃]                              │
└─────────────────────────────────────────┘

### API 호출
- GET /api/auth/me → 계정 정보
- GET /api/profile → 프로필 목록
- PUT /api/profile/{id}/activate → 프로필 전환
- GET /api/reports/portfolio-settings → PDF 테마
- PUT /api/reports/portfolio-settings → PDF 테마 변경

### 라우팅
- 대시보드 헤더에 설정 아이콘 (⚙️) 링크 추가
- 대시보드 헤더에 포트폴리오 링크 추가

■ 3. 네비게이션 업데이트
대시보드 페이지 또는 공통 레이아웃에서:
- 상단 네비게이션에 "포트폴리오", "설정" 링크 추가
- 현재 페이지 활성 표시

docs/PROGRESS.md 업데이트. Git 커밋: "Step 6.9: /portfolio 미리보기+다운로드 + /settings 페이지"
```

### ✅ 검증
```
Step 6.9 검증:
0. 기존 페이지(dashboard, flow, task) 정상
1. next build 성공
2. /portfolio 접근 → 미리보기 렌더링 + PDF 다운로드 동작
3. /settings 접근 → 프로필 목록 + 계정 정보 표시
4. 프로필 전환 → 대시보드 데이터 변경 확인
5. 네비게이션 링크 동작 (대시보드 ↔ 포트폴리오 ↔ 설정)
```

---

## Step 6.10: 에러 처리 + 로딩/스켈레톤/빈 상태 + 자동저장 UX

### 설계

| 항목 | 값 |
|---|---|
| 목적 | 전체 앱의 UX 마무리 — 에러, 로딩, 빈 상태, 자동저장 상태 표시 |
| 수정 대상 | lib/api.ts, 주요 페이지 5개, 공통 컴포넌트 |
| 산출물 | components/common/Skeleton.tsx, Toast.tsx, EmptyState.tsx, AutoSaveIndicator.tsx |

### 프롬프트

```
전체 앱의 에러 처리와 UX를 마무리해줘.

■ 1. frontend/src/components/common/ 공통 컴포넌트 4개

### Skeleton.tsx
- 로딩 중 표시용 스켈레톤 UI
- props: width, height, variant ("text" | "card" | "chart")
- Tailwind: animate-pulse bg-slate-200 rounded
- 사용처: 대시보드 카드, 태스크 목록, 차트 영역

### Toast.tsx
- 토스트 알림 컴포넌트
- props: message, type ("success" | "error" | "warning" | "info"), duration
- 화면 우상단에 표시, duration(ms) 후 자동 소멸
- type별 색상: success=green, error=red, warning=yellow, info=blue
- 사용처: API 에러, 제출 성공, 저장 완료

### EmptyState.tsx
- 데이터 없을 때 표시용
- props: icon, title, description, actionLabel, onAction
- 사용처:
  - 프로필 없음: icon=UserPlus, "프로필을 만들어 업무를 시작하세요", [만들기]
  - 수행 이력 없음: icon=ClipboardList, "아직 수행한 업무가 없습니다", [시작하기]
  - 검색 결과 없음: icon=Search, "해당하는 태스크가 없습니다"

### AutoSaveIndicator.tsx
- 자동저장 상태 표시 (태스크 작업 화면 상단)
- props: status ("saved" | "saving" | "error"), lastSaved (Date)
- 표시:
  - saved: "✓ 자동 저장됨 (30초 전)" (회색)
  - saving: "저장 중..." (파란, 스피너)
  - error: "저장 실패 — 다시 시도" (빨간)

■ 2. lib/api.ts 에러 처리 강화
기존 api.ts에 글로벌 에러 핸들링 추가:

- 401 Unauthorized → authStore.logout() + /auth/login 리다이렉트
- 403 Forbidden → Toast "접근 권한이 없습니다"
- 404 Not Found → Toast "요청한 데이터를 찾을 수 없습니다"
- 500 Server Error → Toast "서버 오류. 잠시 후 다시 시도해주세요"
- Network Error (fetch 실패) → Toast "네트워크 오류. 연결을 확인해주세요"
- 제출 실패 시 → localStorage에 임시 저장 + Toast "오프라인 저장됨. 연결 복구 시 재시도"

■ 3. 주요 페이지에 Skeleton/EmptyState 적용

### dashboard/page.tsx
- 로딩 중: StatsCards → Skeleton(variant="card") × 4
- 차트 로딩: Skeleton(variant="chart")
- 데이터 없음: EmptyState("프로필을 선택하세요")

### task/[taskId]/work/page.tsx
- 시나리오 로딩 중: Skeleton(variant="text") 전체 영역
- 제출 후 채점 중: 로딩 스피너 + "채점 중..."
- AI 평가 대기: "AI 평가 중..." 표시 (BackgroundTasks 결과 폴링)

### flow/export/page.tsx, flow/import/page.tsx
- 체인 데이터 로딩 중: Skeleton
- 데이터 없음: EmptyState

■ 4. 태스크 작업 화면에 AutoSaveIndicator 추가
frontend/src/app/task/[taskId]/work/page.tsx 또는 TaskLayout에:
- 상단에 <AutoSaveIndicator status={saveStatus} lastSaved={lastSaved} />
- formStore의 자동저장 이벤트와 연동
- 30초 간격 자동저장 (기존 로직) + 상태 표시

docs/PROGRESS.md 업데이트. Git 커밋: "Step 6.10: UX 마무리 — Skeleton/Toast/EmptyState/AutoSave + 에러 처리"
```

### ✅ 검증
```
Step 6.10 검증:
0. 기존 페이지 기능 무영향
1. next build 성공
2. 대시보드 로딩 시 Skeleton UI 표시 → 데이터 로드 후 실제 UI
3. 프로필 없는 사용자 → EmptyState 표시
4. API 서버 중지 후 대시보드 접근 → Toast "네트워크 오류" 표시
5. 태스크 작업 중 AutoSaveIndicator "자동 저장됨" 표시
6. 401 응답 시 로그인 페이지 리다이렉트
```

---

## Step 6.11: 소셜 로그인 — Google + Kakao OAuth

### 설계

| 항목 | 값 |
|---|---|
| 목적 | 기존 JWT 체계 유지 + Google/Kakao OAuth 추가 (이중인증 없음) |
| 방식 | 직접 OAuth 구현 (authlib) — 소셜 로그인 후 기존 JWT 발급 |
| 수정 파일 | auth.py, users 모델, deps.py(변경 없음), login/page.tsx |
| 신규 파일 | frontend/src/app/auth/callback/page.tsx |

### OAuth 흐름

```
[Google/Kakao 로그인 흐름]

1. 사용자가 "Google로 시작하기" 클릭
2. 프론트 → GET /api/auth/google (백엔드)
3. 백엔드 → Google OAuth URL 생성 → 302 Redirect
4. 사용자 → Google 로그인 + 동의
5. Google → GET /api/auth/google/callback?code=xxx (백엔드)
6. 백엔드 → code로 Google에 토큰 교환 → 사용자 정보(email, name) 획득
7. 백엔드 → users 테이블에서 oauth_id로 조회
   - 있으면: 기존 사용자 → JWT 발급
   - 없으면: 신규 생성 (password=null) → JWT 발급
8. 백엔드 → /auth/callback?token={JWT} 로 Redirect
9. 프론트 → authStore에 JWT 저장 → 대시보드로 이동
```

### 프롬프트

```
Google + Kakao 소셜 로그인을 구현해줘.

■ 1. Alembic 마이그레이션: users 테이블 컬럼 추가
backend/alembic/versions/ 에 새 마이그레이션 파일 생성:

- oauth_provider: VARCHAR(20), nullable=True   # "google" | "kakao" | null
- oauth_id: VARCHAR(200), nullable=True         # 프로바이더별 고유 ID
- UNIQUE 제약조건: (oauth_provider, oauth_id) — 중복 방지
- 기존 사용자 데이터 무영향 (nullable이므로)

backend/app/models/user.py에도 컬럼 추가:
oauth_provider = Column(String(20), nullable=True)
oauth_id = Column(String(200), nullable=True)

password_hash 컬럼을 nullable=True로 변경 (OAuth 사용자는 비밀번호 없음)

■ 2. backend/app/routers/auth.py에 OAuth 엔드포인트 4개 추가

from authlib.integrations.starlette_client import OAuth

oauth = OAuth()
oauth.register(name='google', ...)
oauth.register(name='kakao', ...)

### Google OAuth
GET /api/auth/google
  → Google 인증 URL 생성 → Redirect
  → scope: openid email profile
  → redirect_uri: {OAUTH_REDIRECT_BASE}/api/auth/google/callback

GET /api/auth/google/callback?code=xxx
  → Google에 code 교환 → access_token 획득
  → Google userinfo 엔드포인트 호출 → email, name 획득
  → users 테이블에서 (oauth_provider="google", oauth_id=google_sub) 조회
  → 없으면 INSERT (email, username=name, oauth_provider, oauth_id, password_hash=null)
  → 기존 JWT 발급 (create_access_token — 기존 함수 재사용)
  → Redirect: {FRONTEND_URL}/auth/callback?token={jwt}

### Kakao OAuth
GET /api/auth/kakao
  → Kakao 인증 URL 생성 → Redirect
  → redirect_uri: {OAUTH_REDIRECT_BASE}/api/auth/kakao/callback

GET /api/auth/kakao/callback?code=xxx
  → Kakao에 code 교환 → access_token 획득
  → Kakao /v2/user/me 엔드포인트 호출 → email, nickname 획득
  → 동일 로직 (조회 → 없으면 생성 → JWT 발급 → Redirect)

### 핵심: 기존 엔드포인트 유지 (단, login에 가드 추가)
POST /api/auth/register  — 그대로 (이메일/비밀번호 가입)
POST /api/auth/login     — password_hash null 가드 추가 (아래 참조)
GET  /api/auth/me        — 그대로 (JWT 검증)

⚠️ login 엔드포인트 수정 필수:
현재 auth.py L38:
  if not user or not verify_password(req.password, user.password_hash):
OAuth 사용자는 password_hash=None이므로, verify_password(password, None) 호출 시 passlib 에러 발생.
수정:
  if not user or not user.password_hash or not verify_password(req.password, user.password_hash):
      raise HTTPException(status_code=401, detail="Invalid email or password")
이렇게 하면 OAuth 사용자가 이메일/비밀번호로 로그인 시도하면 "Invalid email or password" 반환 (500 에러 대신).

■ 3. backend/app/utils/deps.py — 변경 없음!
get_current_user()는 JWT만 검증하므로 OAuth든 이메일이든 동일하게 동작.
OAuth 사용자도 같은 JWT를 받으므로 deps.py를 수정할 이유가 없음.

■ 4. frontend/src/app/auth/login/page.tsx 수정
기존 이메일/비밀번호 폼 아래에 소셜 로그인 버튼 추가:

### 레이아웃
┌─────────────────────────────┐
│  로그인                      │
│                             │
│  이메일: [______________]   │
│  비밀번호: [______________] │
│  [로그인]                   │
│                             │
│  ───── 또는 ─────          │
│                             │
│  [G  Google로 시작하기]     │
│  [K  카카오로 시작하기]     │
│                             │
│  계정이 없으시면? [회원가입]  │
└─────────────────────────────┘

버튼 클릭 시:
- Google: window.location.href = `${API_URL}/api/auth/google`
- Kakao: window.location.href = `${API_URL}/api/auth/kakao`

스타일:
- Google 버튼: 흰색 배경 + 검정 테두리 + Google 로고 색상
- Kakao 버튼: #FEE500 배경 + 검정 텍스트

■ 5. frontend/src/app/auth/callback/page.tsx 신규 생성
OAuth 콜백 처리 페이지:

'use client';
export default function AuthCallbackPage() {
  // URL에서 token 파라미터 추출
  // authStore.setToken(token)
  // router.push('/dashboard')
  // 에러 시: router.push('/auth/login?error=oauth_failed')
}

■ 6. frontend/src/app/auth/register/page.tsx 수정
로그인 페이지와 동일하게 소셜 가입 버튼 추가.
(OAuth 가입과 로그인은 동일 흐름 — 없으면 자동 생성)

docs/PROGRESS.md 업데이트. Git 커밋: "Step 6.11: Google + Kakao OAuth — authlib 직접 구현, 기존 JWT 유지"
```

### ✅ 검증
```
Step 6.11 검증:
0. 기존 이메일/비밀번호 로그인 정상 동작 확인 (가장 중요!)
1. Alembic 마이그레이션 성공:
   docker-compose exec backend alembic upgrade head
2. users 테이블에 oauth_provider, oauth_id 컬럼 존재 확인
3. GET /api/auth/google → Google 인증 페이지로 리다이렉트 (API 키 설정 시)
4. GET /api/auth/kakao → Kakao 인증 페이지로 리다이렉트 (API 키 설정 시)
5. OAuth 키 미설정 시 → "OAuth가 설정되지 않았습니다" 에러 메시지 (500 아님)
6. /auth/callback?token=xxx → authStore에 토큰 저장 + 대시보드 이동
7. deps.py의 get_current_user 수정 없음 확인
8. next build 성공
```

---

## Step 6.12: 5개 서비스 단위 테스트 (pytest)

### 설계

| 항목 | 값 |
|---|---|
| 목적 | 핵심 서비스 5개의 단위 테스트 작성 (채점 로직 회귀 방지) |
| 산출물 | backend/tests/ 디렉토리 + 5개 테스트 파일 |
| 프레임워크 | pytest + pytest-asyncio (이미 설치됨) |

### 테스트 대상 + 우선순위

| 서비스 | 위험도 | 테스트 케이스 수 |
|---|---|---|
| evaluation_engine.py | **최상** — 채점 틀리면 프로젝트 가치 무너짐 | ~15개 |
| feedback_generator.py | 높음 — 틀린 피드백은 사용자 혼란 | ~8개 |
| scenario_engine.py | 높음 — 틀린 시나리오 노출은 치명적 | ~8개 |
| guide_engine.py | 중간 — 가이드 레벨 오류는 UX 저하 | ~6개 |
| trade_data_manager.py | 높음 — 데이터 누락 시 다음 태스크 오류 | ~8개 |

### 프롬프트

```
5개 핵심 서비스의 단위 테스트를 작성해줘.

■ 1. 테스트 디렉토리 구조
backend/tests/
├── __init__.py
├── conftest.py              # 공통 fixture (DB 세션, 샘플 데이터)
├── test_evaluation_engine.py
├── test_feedback_generator.py
├── test_scenario_engine.py
├── test_guide_engine.py
└── test_trade_data_manager.py

■ 2. conftest.py — 공통 fixture

@pytest.fixture
async def db_session():
    """테스트용 DB 세션 (트랜잭션 롤백)."""

@pytest.fixture
def sample_scenario():
    """테스트용 시나리오 데이터."""
    return {
        "task_id": "CI_001",
        "answer_keys": {"invoice_no": "INV-2026-001", "quantity": "10000", ...},
        "feedbacks": {"normal": "잘 작성했어요", "minor_error": "일부 수정 필요", ...}
    }

@pytest.fixture
def sample_submission():
    """테스트용 사용자 제출 데이터."""

■ 3. test_evaluation_engine.py (~15 케이스)

### auto_validate 테스트 (1단계)
- test_auto_validate_all_required_present: 필수 필드 전체 입력 → passed=True
- test_auto_validate_missing_required: 필수 필드 누락 → passed=False, missing_fields 목록
- test_auto_validate_empty_string: 빈 문자열 → 누락으로 처리
- test_auto_validate_format_date: 날짜 형식 오류 → format_errors

### rule_evaluate 테스트 (2단계)
- test_rule_evaluate_exact_match: 정답 일치 → 100점
- test_rule_evaluate_partial_text: 부분 일치 텍스트 → 부분점수
- test_rule_evaluate_number_tolerance: 숫자 허용오차 내 → 정답 처리
- test_rule_evaluate_number_out_of_tolerance: 허용오차 밖 → 0점
- test_rule_evaluate_select_correct: 선택지 정답 → 100점
- test_rule_evaluate_calculated_field: 계산 필드 검증

### calc_grade 테스트 (등급 결정)
- test_calc_grade_A: 90+ → "A"
- test_calc_grade_B: 75~89 → "B"
- test_calc_grade_C: 60~74 → "C"
- test_calc_grade_D: 0~59 → "D"
- test_calc_grade_override_missing_required: 필수 누락 → D 강제
- test_calc_grade_override_critical_errors: 중대오류 2+ → C 상한

■ 4. test_feedback_generator.py (~8 케이스)
- test_feedback_normal: A등급 → normal 피드백
- test_feedback_minor_error: B등급 → minor_error 피드백
- test_feedback_major_error_C: C등급 → major_error 피드백
- test_feedback_major_error_D: D등급 → major_error 피드백
- test_feedback_with_error_summary: 오류 필드 요약 포함
- test_feedback_korean_tone: 한국어 직장 대화체 확인
- test_feedback_missing_feedbacks: feedbacks 비어있으면 기본 메시지
- test_feedback_multiple_errors: 여러 오류 시 오류 목록 포함

■ 5. test_scenario_engine.py (~8 케이스)
- test_match_scenario_ncs_staff: NCS+사원 → 해당 시나리오 매칭
- test_match_scenario_large_corp: 대기업 → 해당 시나리오 매칭
- test_match_scenario_no_match: 매칭 없으면 기본 시나리오
- test_load_scenario_with_reference_docs: reference_docs 포함 확인
- test_scenario_excludes_answer_keys: 프론트용 응답에 answer_keys 미포함
- test_inject_trade_data: 이전 태스크 데이터 주입 확인
- test_scenario_events_structure: events 구조 유효성
- test_scenario_feedbacks_structure: feedbacks 3종 존재

■ 6. test_guide_engine.py (~6 케이스)
- test_get_guide_level_default: 기본 레벨 = 2
- test_adjust_level_down_on_correct: 정답 → 레벨 -1
- test_adjust_level_up_on_error: 오답 → 레벨 +1
- test_level_min_bound: 레벨 0 이하 안 됨
- test_level_max_bound: 레벨 3 초과 안 됨
- test_guide_text_by_level: 레벨별 다른 텍스트 반환

■ 7. test_trade_data_manager.py (~8 케이스)
- test_create_session: 세션 생성 → trade_data 초기 구조 확인
- test_save_draft: draft 저장 → 복원 일치
- test_update_trade_data: task 완료 시 trade_data 업데이트
- test_task_key_mapping: task_id → trade_data 키 매핑 정확
- test_cross_chain_data_flow: 체인1 데이터 → 체인2에서 조회 가능
- test_default_data_injection: 중간진입 시 default_data 주입
- test_auto_fill: auto_fill 매핑에 따른 필드 자동 채움
- test_session_isolation: 다른 세션 데이터 간섭 없음

■ 8. 실행
docker-compose exec backend pytest tests/ -v --tb=short
→ 전체 ~45개 테스트 PASS 확인

docs/PROGRESS.md 업데이트. Git 커밋: "Step 6.12: 5개 서비스 단위 테스트 — pytest 45케이스"
```

### ✅ 검증
```
Step 6.12 검증:
0. 기존 코드 수정 없음 (테스트 추가만)
1. docker-compose exec backend pytest tests/ -v → ALL PASS
2. 테스트 커버리지: evaluation_engine 15개, feedback 8개, scenario 8개, guide 6개, trade_data 8개
3. 실패하는 테스트 없음
4. conftest.py의 DB fixture가 테스트 후 롤백되는지 확인
```

---

## Step 6.13: 수출/수입 전체 관통 테스트

### 설계

| 항목 | 값 |
|---|---|
| 목적 | Phase 3~5에서 각각 테스트한 체인을 전체 크로스 체인으로 관통 |
| 차이점 | 이전: 체인별 독립 테스트. 이번: 전체 연결 (1→2→3→4→5, A→B→C→D) |
| 산출물 | backend/scripts/test_full_flow.py |

### 프롬프트

```
수출/수입 전체 플로우 관통 테스트를 실행해줘.

■ 1. backend/scripts/test_full_flow.py 신규 생성

### 수출 전체 관통 (체인1→2→3→4→5)
async def test_export_full_flow():
    """
    1개 세션에서 수출 21개 태스크를 순차 실행.
    NCS × 사원 프로필 기준.
    """
    # 1. 세션 생성
    session = await create_test_session(tier="ncs", career_level="staff", flow_type="export")

    # 2. 체인1: 시장조사→바이어→PI→계약→오더
    for task_id in ["MARKET_001", "BUYER_001", "PI_001", "CONTRACT_001", "ORDER_001"]:
        result = await submit_correct_answer(session, task_id)
        assert result["grade"] in ["A", "B"], f"{task_id} failed: {result}"
        # trade_data 스냅샷 확인
        trade_data = await get_trade_data(session)
        assert task_key_map[task_id] in trade_data, f"{task_id} trade_data 미저장"

    # 3. 체인2: CI→PL→SI→CLP→BL→선적통지
    for task_id in ["CI_001", "PL_001", "SI_001", "CLP_001", "BL_001", "SHIP_NOTICE_001"]:
        # CI는 PI 데이터 auto_fill 확인
        if task_id == "CI_001":
            scenario = await get_scenario(session, task_id)
            assert "consignee" in str(scenario.get("task_specific_data", {})) or True
        result = await submit_correct_answer(session, task_id)
        assert result["grade"] in ["A", "B"]

    # 4. 체인3: HS코드→요건→수출신고서
    for task_id in ["HS_001", "EX_REQ_001", "EX_DEC_001"]:
        result = await submit_correct_answer(session, task_id)
        assert result["grade"] in ["A", "B"]

    # 5. 체인4: PSR→원산지확인서→CO (크로스체인: HS→PSR)
    trade_data = await get_trade_data(session)
    assert "hs" in trade_data, "체인3의 HS 데이터가 체인4에서 참조 가능해야 함"
    for task_id in ["PSR_001", "OC_001", "CO_001"]:
        result = await submit_correct_answer(session, task_id)
        assert result["grade"] in ["A", "B"]

    # 6. 체인5: 서류세트→대금→환급
    for task_id in ["DOC_SET_001", "PAYMENT_001", "DRAWBACK_001"]:
        result = await submit_correct_answer(session, task_id)
        assert result["grade"] in ["A", "B"]

    # 7. 최종 trade_data 검증
    final_trade_data = await get_trade_data(session)
    expected_keys = ["pi", "contract", "ci", "pl", "bl", "export_declaration", "co", ...]
    for key in expected_keys:
        assert key in final_trade_data, f"trade_data에 {key} 없음"

    print("✅ 수출 전체 관통 테스트 PASS — 21개 태스크 완료")

### 수입 전체 관통 (체인A→B→C→D)
async def test_import_full_flow():
    """동일 패턴으로 수입 12개 태스크 순차 실행."""
    # 체인A: 수입계약→LC→구매확인서
    # 체인B: 수입요건→수입신고서→보세화물
    # 체인C: 화물추적→DO→Demurrage→검수
    # 체인D: 수입회계→수입원가
    # 각 단계에서 trade_data 전달 확인
    print("✅ 수입 전체 관통 테스트 PASS — 12개 태스크 완료")

### 공통 태스크 테스트
async def test_common_tasks():
    """공통 11개 + 심화 3개 태스크 독립 실행."""
    # T34~T36 환율관리
    # T37~T38 이슈대응
    # T39~T41 보고서
    # T42~T44 심화
    print("✅ 공통/심화 테스트 PASS — 14개 태스크 완료")

■ 2. 실행
docker-compose exec backend python -m scripts.test_full_flow

docs/PROGRESS.md 업데이트. Git 커밋: "Step 6.13: 수출/수입 전체 관통 테스트 — 44개 태스크 크로스체인"
```

### ✅ 검증
```
Step 6.13 검증:
1. 수출 관통: 21개 태스크 순차 완료 + trade_data 전달 확인
2. 수입 관통: 12개 태스크 순차 완료 + trade_data 전달 확인
3. 공통/심화: 14개 태스크 독립 실행 PASS
4. 크로스체인 데이터 흐름: PI→CI, CI→수출신고서, HS→PSR, 수입계약→LC→수입신고서
5. 전체 44개 태스크 ALL PASS
```

---

## Step 6.14: 계산 검증 스크립트 + 전체 통합 테스트

### 설계

| 항목 | 값 |
|---|---|
| 목적 | 시나리오 answer_keys의 계산 정확성 검증 + 177개 시나리오 validator + 보안 테스트 |
| 산출물 | backend/scripts/verify_calculations.py |
| 수정 파일 | 기존 validate_scenario.py 확장 |

### 프롬프트

```
계산 검증 스크립트와 전체 통합 테스트를 실행해줘.

■ 1. backend/scripts/verify_calculations.py 신규 생성
시나리오 answer_keys의 계산 필드를 자동 역검증.

### 검증 대상
1. T26 수입신고서 (9시나리오)
   - 과세가격 = CIF × 환율 + 가산요소 - 공제요소
   - 관세 = floor(과세가격 × 관세율 / 100, -1) (10원 미만 절사)
   - 부가세 = (과세가격 + 관세) × 10%
   - customs_valuation_logic.json의 공식과 answer_keys의 값 비교

2. T09 수출신고서 (9시나리오)
   - FOB 금액 계산 확인
   - HS코드와 trade_data의 hs_code 일치 확인

3. T15 PSR 판정 (6시나리오)
   - RVC 계산: (물품가격 - 비원산지재료가격) / 물품가격 × 100
   - CTC 판정: HS코드 변경 여부

4. T20 관세환급 (3시나리오)
   - 간이정액환급 계산 확인

5. T30 Demurrage (2시나리오)
   - Free Time 후 요율 계산 확인

### 검증 로직
for scenario in calculated_scenarios:
    for field_key, expected_value in scenario.answer_keys.items():
        if field_type == "calculated":
            actual = evaluate_formula(formula, input_values)
            assert abs(actual - float(expected_value)) < 0.01, \
                f"계산 불일치: {scenario.id}.{field_key} 예상={expected_value} 실제={actual}"

■ 2. 시나리오 validator 일괄 실행 (177개)
기존 validate_scenario.py 확장:
docker-compose exec backend python -m scripts.validate_scenario --all
→ 177개 전체 통과 확인 (기존 167개 → 177개로 수정)

■ 3. 보안 테스트
docker-compose exec backend python -c "
import httpx, asyncio

async def security_test():
    async with httpx.AsyncClient(base_url='http://localhost:8001') as client:
        # 1. 인증 없이 시나리오 접근 → 401
        r = await client.get('/api/scenarios/CI_001')
        assert r.status_code == 401, f'인증 없이 접근 가능: {r.status_code}'

        # 2. 로그인
        r = await client.post('/api/auth/login', json={'email':'test@test.com','password':'test1234'})
        token = r.json().get('access_token', '')

        # 3. 시나리오 응답에 answer_keys 미포함 확인
        headers = {'Authorization': f'Bearer {token}'}
        r = await client.get('/api/scenarios/CI_001', headers=headers)
        if r.status_code == 200:
            data = r.json()
            for scenario in (data if isinstance(data, list) else [data]):
                assert 'answer_keys' not in scenario, f'answer_keys 노출!'
            print('✅ 보안 테스트 PASS: answer_keys 미노출')

asyncio.run(security_test())
"

■ 4. 프론트엔드 빌드 확인
docker-compose exec frontend npm run build
→ 빌드 에러 0건

■ 5. 전체 테이블 데이터 정합성
docker-compose exec db psql -U trade_sim -d trade_sim_db -c "
SELECT 'tasks' as tbl, count(*) FROM tasks
UNION ALL SELECT 'chains', count(*) FROM chains
UNION ALL SELECT 'scenarios', count(*) FROM scenarios
UNION ALL SELECT 'task_fields', count(*) FROM task_fields
UNION ALL SELECT 'task_layouts', count(*) FROM task_layouts
UNION ALL SELECT 'task_data_flows', count(*) FROM task_data_flows
UNION ALL SELECT 'task_guide_texts', count(*) FROM task_guide_texts
ORDER BY tbl;
"
→ tasks=44, chains=14, scenarios=177 확인

■ 6. pytest 전체 실행
docker-compose exec backend pytest tests/ -v
→ 45개 전체 PASS

docs/PROGRESS.md 업데이트. Git 커밋: "Step 6.14: 계산 검증 + 177개 validator + 보안 + 빌드 + pytest"
```

### ✅ 검증
```
Step 6.14 검증:
1. 계산 검증: T26/T09/T15/T20/T30 계산 필드 전체 일치
2. 시나리오 validator: 177개 ALL PASS
3. 보안: answer_keys 미노출 확인
4. 프론트 빌드: 에러 0건
5. DB 정합성: 44 tasks, 14 chains, 177 scenarios
6. pytest: 45개 ALL PASS
```

---

## Step 6.15: Docker 최종 + CI/CD (GitHub Actions)

### 설계

| 항목 | 값 |
|---|---|
| 목적 | Docker 최종 설정 + GitHub Actions CI/CD 파이프라인 |
| 산출물 | .github/workflows/ci.yml, .github/workflows/deploy.yml |
| 수정 파일 | docker-compose.yml (필요 시), Dockerfile (필요 시) |

### 프롬프트

```
Docker 최종 설정과 CI/CD를 구현해줘.

■ 1. Docker 최종 점검
### backend/Dockerfile 확인/수정
- weasyprint 의존성 (pango, cairo, gdk-pixbuf) 설치 확인
  apt-get install -y libpango-1.0-0 libpangocairo-1.0-0 libgdk-pixbuf2.0-0 libffi-dev
- matplotlib 한글 폰트 설치
  apt-get install -y fonts-noto-cjk
- 최종 이미지 크기 최적화 (불필요한 빌드 도구 제거)

### docker-compose.yml 확인
- 환경변수 주입: CUSTOMS_API_KEY, GOOGLE_CLIENT_ID 등 추가
- 헬스체크 설정 확인
- 볼륨 마운트 확인 (data/ 디렉토리)

■ 2. .github/workflows/ci.yml (지속적 통합)

name: CI
on:
  push:
    branches: [main, master]
  pull_request:
    branches: [main, master]

jobs:
  backend-test:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:16
        env:
          POSTGRES_USER: trade_sim
          POSTGRES_PASSWORD: trade_sim_dev_2024
          POSTGRES_DB: trade_sim_db
        ports: ["5432:5432"]
        options: --health-cmd pg_isready --health-interval 10s
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: '3.12' }
      - run: pip install -r backend/requirements.txt
      - run: cd backend && python -c "from app.main import app; print('Backend import OK')"
      - run: cd backend && pytest tests/ -v --tb=short
        env:
          DATABASE_URL: postgresql+asyncpg://trade_sim:trade_sim_dev_2024@localhost/trade_sim_db

  frontend-build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: '20' }
      - run: cd frontend && npm ci
      - run: cd frontend && npx tsc --noEmit
      - run: cd frontend && npm run build
        env:
          NEXT_PUBLIC_API_URL: http://localhost:8001

  security-check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Check answer_keys not in public schemas
        run: |
          if grep -r "answer_keys" backend/app/schemas/ | grep -v "ScenarioFull" | grep -v "#"; then
            echo "❌ answer_keys가 public 스키마에 노출됨!"
            exit 1
          fi
          echo "✅ 보안 검증 통과"

■ 3. .github/workflows/deploy.yml (지속적 배포)

name: Deploy
on:
  push:
    branches: [main]

jobs:
  deploy-frontend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: amondnet/vercel-action@v25
        with:
          vercel-token: ${{ secrets.VERCEL_TOKEN }}
          vercel-org-id: ${{ secrets.VERCEL_ORG_ID }}
          vercel-project-id: ${{ secrets.VERCEL_PROJECT_ID }}
          working-directory: frontend

  deploy-backend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Deploy to Railway
        uses: berviantoleo/railway-deploy@main
        with:
          railway-token: ${{ secrets.RAILWAY_TOKEN }}
          service: backend

■ 4. .env.example 최종 업데이트
모든 환경변수를 정리하여 .env.example에 반영:
# Database
DATABASE_URL=postgresql+asyncpg://trade_sim:trade_sim_dev_2024@db:5432/trade_sim_db
# JWT
JWT_SECRET_KEY=change-this-in-production
# AI
CLAUDE_API_KEY=
# Customs API
CUSTOMS_API_KEY=
# OAuth
GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_SECRET=
KAKAO_CLIENT_ID=
KAKAO_CLIENT_SECRET=
OAUTH_REDIRECT_BASE=http://localhost:8001
# CORS
ALLOWED_ORIGINS=http://localhost:3000
# App
APP_ENV=development
FRONTEND_URL=http://localhost:3000
BACKEND_URL=http://localhost:8001

docs/PROGRESS.md 업데이트. Git 커밋: "Step 6.15: Docker 최종 + CI/CD — GitHub Actions ci.yml + deploy.yml"
```

### ✅ 검증
```
Step 6.15 검증:
1. docker-compose up -d → 3개 컨테이너 정상 실행
2. docker-compose exec backend python -c "from app.main import app"
3. docker-compose exec frontend npm run build
4. .github/workflows/ci.yml YAML 문법 유효
5. .github/workflows/deploy.yml YAML 문법 유효
6. .env.example에 모든 환경변수 포함
```

---

## Step 6.16: 배포 + 수동 검증 체크리스트 + Git tag v1.0.0

### 설계

| 항목 | 값 |
|---|---|
| 목적 | 실제 배포 + 수동 검증 + 최종 커밋/태그 |
| 배포 대상 | Vercel (프론트) + Railway (백엔드+DB) |
| 최종 산출물 | 배포된 URL + Git tag v1.0.0 |

### 프롬프트

```
배포를 진행하고 수동 검증 체크리스트를 실행해줘.

■ 1. GitHub 리포지토리 설정
- git remote add origin {GITHUB_URL}
- git push -u origin master

■ 2. Vercel 배포 (프론트엔드)
- Vercel에 GitHub 리포지토리 연결
- Root Directory: frontend
- Framework Preset: Next.js
- 환경변수 설정:
  NEXT_PUBLIC_API_URL = https://{railway-backend-url}
  NEXT_PUBLIC_APP_NAME = 무역 실무 시뮬레이터
- 빌드 명령: npm run build
- 출력 디렉토리: .next

■ 3. Railway 배포 (백엔드 + DB)
- Railway에 GitHub 리포지토리 연결
- Root Directory: backend
- PostgreSQL 서비스 추가
- 환경변수 설정:
  DATABASE_URL = {Railway PostgreSQL URL}
  JWT_SECRET_KEY = {생성한 시크릿}
  CLAUDE_API_KEY = {API 키}
  CUSTOMS_API_KEY = {관세청 API 키}
  ALLOWED_ORIGINS = https://{vercel-url}
  FRONTEND_URL = https://{vercel-url}
  BACKEND_URL = https://{railway-url}
  APP_ENV = production
  GOOGLE_CLIENT_ID = {있으면}
  GOOGLE_CLIENT_SECRET = {있으면}
  KAKAO_CLIENT_ID = {있으면}
  KAKAO_CLIENT_SECRET = {있으면}
  OAUTH_REDIRECT_BASE = https://{railway-url}

■ 4. 배포 후 초기 설정
- Alembic 마이그레이션 실행: railway run alembic upgrade head
- 기초 데이터 시딩: railway run python -m scripts.seed
- HS코드 시드: railway run python -m scripts.seed_hs_data
- 시나리오 시드: 각 Phase의 시드 스크립트 순차 실행

■ 5. 수동 검증 체크리스트
배포된 프로덕션 환경에서 실제 브라우저로 확인:

### 인증
- [ ] 이메일 회원가입 → 로그인 → 대시보드 이동
- [ ] Google OAuth (설정된 경우) → 로그인 성공
- [ ] Kakao OAuth (설정된 경우) → 로그인 성공
- [ ] 로그아웃 → 로그인 페이지 이동

### 프로필
- [ ] 프로필 생성 (NCS × 사원)
- [ ] 프로필 전환
- [ ] 대시보드에 프로필 정보 반영

### 태스크 수행 (핵심 5개 샘플)
- [ ] T01 CI 작성: 시나리오 로딩 → 양식 기입 → 제출 → A등급 확인
- [ ] T09 수출신고서: 40필드 기입 → 계산 필드 자동 계산 → 등급 확인
- [ ] T21 이메일: 이메일 작성 → AI 첨삭 결과 확인 (CLAUDE_API_KEY 설정 시)
- [ ] T26 수입신고서: 45필드 → 과세가격 계산 → 세액 확인
- [ ] T37 클레임: 선택지 대화 → 이메일 작성 → 등급

### 데이터 흐름
- [ ] PI 작성 후 CI에서 auto_fill 확인
- [ ] 수입계약 후 LC 개설에서 데이터 참조 확인

### 대시보드
- [ ] 전체 현황 카드 표시
- [ ] 체인별 진행률 바
- [ ] PieChart 등급 분포
- [ ] RadarChart 파트별 역량
- [ ] 다음 추천 태스크

### 포트폴리오
- [ ] /portfolio 페이지 접근
- [ ] PDF 다운로드 → 파일 열기 → 한글 정상, 차트 정상

### UX
- [ ] 로딩 시 Skeleton UI 표시
- [ ] 프로필 없을 때 EmptyState 표시
- [ ] 자동저장 상태 표시
- [ ] 모바일 반응형 (크롬 DevTools)

### 보안
- [ ] 브라우저 DevTools Network 탭에서 scenarios 응답에 answer_keys 없음

■ 6. 최종 Git
git add .
git commit -m "Phase 6: 프로젝트 완성 — API연동, AI평가, 대시보드, PDF, OAuth, CI/CD, 배포"
git tag v1.0.0
git push origin master --tags

docs/PROGRESS.md 최종 업데이트:
- 현재 Phase: Phase 6 완료
- 마지막 완료 Step: Step 6.16
- 다음 진행할 Step: — (프로젝트 완료)
```

---

## Phase 6 완료 기준 (= 프로젝트 완료 기준)

```
[기능]
- ✅ 44개 태스크 모두 구현 + 시나리오 존재
- ✅ 177개 시나리오 전체 validator 통과
- ✅ 수출 전체 플로우 (체인1→2→3→4→5) 관통 성공
- ✅ 수입 전체 플로우 (체인A→B→C→D) 관통 성공
- ✅ 관세청 API 3개 연동 (관세환율/수출입실적/세관장확인)
- ✅ AI 평가 완전 동작 (Claude Haiku — 이메일+보고서)
- ✅ 포트폴리오 PDF 생성 정상 (WeasyPrint + 레이더 차트)
- ✅ 대시보드 완전 교체 (8섹션, Recharts 차트)
- ✅ /portfolio, /settings 페이지 동작
- ✅ Google + Kakao OAuth 소셜 로그인 동작

[품질]
- ✅ 5개 서비스 단위 테스트 (~45개 pytest 케이스) PASS
- ✅ 계산 필드 역검증 (T26/T09/T15/T20/T30)
- ✅ 에러 처리 + 로딩/빈 상태 UI 완비
- ✅ 자동저장 상태 표시

[보안]
- ✅ 모든 /scenarios/* 응답에 answer_keys 미포함
- ✅ OAuth 사용자 기존 JWT 체계 통합 (이중인증 없음)

[인프라]
- ✅ APScheduler 스케줄러 동작 (관세환율 주간 동기화)
- ✅ HS코드 ~500개 + FTA PSR 6개 시드
- ✅ CI/CD (GitHub Actions ci.yml + deploy.yml)
- ✅ ALLOWED_ORIGINS에 배포 도메인 포함
- ✅ 배포 완료 (Vercel + Railway)
- ✅ Git tag v1.0.0
```

---

## 전체 프로젝트 산출물 최종 목록

| 영역 | 산출물 | 수량 |
|---|---|---|
| DB | 19개 테이블 + 11개 인덱스 + 5개 마이그레이션 | 35 |
| API | 11개 라우터 (기존 9 + reports + reports확장), 40+ 엔드포인트 | 40+ |
| 패널 | 13개 프론트 패널 컴포넌트 | 13 |
| 서비스 | 9개 백엔드 서비스 (기존 7 + customs_api_client + pdf_generator) | 9 |
| 시나리오 | 177개 JSON | 177 |
| 태스크 | 44개 (메인 41 + 심화 3) | 44 |
| 체인 | 14개 | 14 |
| 이메일 | 20개 하위 태스크 | 20 |
| 보고서 | 7종 양식 | 7 |
| 규칙 | scoring_rules + grade_rules + trade_data_schema + ai_rubric ×2 | 5 |
| 테스트 | pytest 45케이스 + 관통 테스트 + 계산 검증 + 시나리오 validator | 4 |
| PDF | 포트폴리오 생성기 (WeasyPrint) | 1 |
| 외부 API | 관세청 3개 + CacheManager + Scheduler | 5 |
| OAuth | Google + Kakao (authlib) | 2 |
| CI/CD | GitHub Actions 2개 워크플로우 | 2 |
| 페이지 | 프론트 10개 (대시보드, 포트폴리오, 설정, 로그인, 회원가입, OAuth콜백, 태스크작업, 결과, 수출플로우, 수입플로우) | 10 |
| 공통 컴포넌트 | Skeleton, Toast, EmptyState, AutoSaveIndicator | 4 |
