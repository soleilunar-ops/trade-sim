"""관세청 공공데이터 API 클라이언트.

3개 API 연동:
1. 관세환율정보 (customs_exchange_rate)
2. 품목별 국가별 수출입실적 (trade_statistics)
3. 세관장확인대상물품 (customs_check_items)

XML 응답 → xml_parser → dict → CacheManager 저장.
CUSTOMS_API_KEY가 비어있으면 API 호출 자체를 건너뜀 (Graceful Degradation).
"""

import logging
from datetime import datetime

import httpx

from app.utils.xml_parser import parse_customs_xml

logger = logging.getLogger(__name__)


class CustomsAPIClient:
    """관세청 공공데이터 API 클라이언트."""

    # 관세청 공공데이터포털 서비스 경로
    EXCHANGE_RATE_PATH = "/1220000/retrieveTrifFxrtInfo"
    TRADE_STATS_PATH = "/1220000/retrieveItemNationTradeStats"
    CUSTOMS_CHECK_PATH = "/1220000/retrieveCustHouseAgrgInfo"

    # 캐시 TTL (시간)
    TTL_EXCHANGE_RATE = 168    # 7일 (주간 고시)
    TTL_TRADE_STATS = 720      # 30일
    TTL_CUSTOMS_CHECK = 2160   # 90일

    def __init__(self, api_key: str, base_url: str):
        self.api_key = api_key
        self.base_url = base_url

    @property
    def is_configured(self) -> bool:
        """API 키가 설정되었는지 확인."""
        return bool(self.api_key)

    async def fetch_exchange_rate(self, search_date: str, currency: str = "USD") -> dict:
        """관세환율정보 조회.

        Args:
            search_date: 조회 기준일 (YYYYMMDD)
            currency: 통화코드 (USD, EUR, JPY 등)

        Returns:
            환율 정보 dict. 키 없으면 빈 dict.
        """
        if not self.is_configured:
            return {}

        params = {
            "serviceKey": self.api_key,
            "aply_bgnDt": search_date,
            "imxprt_tp_cd": "2",  # 수입
        }

        raw = await self._call_api(self.EXCHANGE_RATE_PATH, params)
        if not raw or not raw.get("items"):
            return {}

        # 통화 필터링
        for item in raw["items"]:
            cur_code = item.get("currSgn", "").strip()
            if cur_code.upper() == currency.upper():
                return {
                    "currency": cur_code,
                    "rate": _safe_float(item.get("fxrt", "")),
                    "apply_begin_date": item.get("aplyBgnDt", ""),
                    "apply_end_date": item.get("aplyEndDt", ""),
                    "country": item.get("cntryNm", ""),
                    "fetched_at": datetime.utcnow().isoformat(),
                }

        return {}

    async def fetch_trade_statistics(
        self, hs_code: str, year: str, country: str = ""
    ) -> dict:
        """품목별 국가별 수출입실적 조회.

        Args:
            hs_code: HS코드 (4~10자리)
            year: 조회 연도 (YYYY)
            country: 국가코드 (빈 문자열이면 전체)

        Returns:
            수출입 실적 dict.
        """
        if not self.is_configured:
            return {}

        params = {
            "serviceKey": self.api_key,
            "strtYymm": f"{year}01",
            "endYymm": f"{year}12",
            "hsSgn": hs_code,
        }
        if country:
            params["cntryNm"] = country

        raw = await self._call_api(self.TRADE_STATS_PATH, params)
        if not raw or not raw.get("items"):
            return {}

        # 집계
        total_export_amt = 0.0
        total_import_amt = 0.0
        total_export_wgt = 0.0
        total_import_wgt = 0.0
        items = []

        for item in raw["items"]:
            exp_amt = _safe_float(item.get("expDlr", "0"))
            imp_amt = _safe_float(item.get("impDlr", "0"))
            exp_wgt = _safe_float(item.get("expWgt", "0"))
            imp_wgt = _safe_float(item.get("impWgt", "0"))

            total_export_amt += exp_amt
            total_import_amt += imp_amt
            total_export_wgt += exp_wgt
            total_import_wgt += imp_wgt

            items.append({
                "hs_code": item.get("hsSgn", hs_code),
                "country": item.get("cntryNm", ""),
                "period": item.get("yymm", ""),
                "export_amount_usd": exp_amt,
                "import_amount_usd": imp_amt,
                "export_weight_kg": exp_wgt,
                "import_weight_kg": imp_wgt,
            })

        return {
            "hs_code": hs_code,
            "year": year,
            "total_export_amount_usd": total_export_amt,
            "total_import_amount_usd": total_import_amt,
            "total_export_weight_kg": total_export_wgt,
            "total_import_weight_kg": total_import_wgt,
            "item_count": len(items),
            "items": items[:50],  # 최대 50건
            "fetched_at": datetime.utcnow().isoformat(),
        }

    async def fetch_customs_check_items(self, hs_code: str) -> dict:
        """세관장확인대상물품 조회.

        Args:
            hs_code: HS코드 (10자리)

        Returns:
            세관장확인 정보 dict.
        """
        if not self.is_configured:
            return {}

        params = {
            "serviceKey": self.api_key,
            "hsSgn": hs_code,
        }

        raw = await self._call_api(self.CUSTOMS_CHECK_PATH, params)
        if not raw or not raw.get("items"):
            return {
                "hs_code": hs_code,
                "is_check_required": False,
                "agencies": [],
                "fetched_at": datetime.utcnow().isoformat(),
            }

        agencies = []
        for item in raw["items"]:
            agencies.append({
                "agency_name": item.get("cnfrmInsttNm", ""),
                "law_name": item.get("rlvnLawNm", ""),
                "check_type": item.get("cnfrmTpNm", ""),
                "hs_code": item.get("hsSgn", hs_code),
            })

        return {
            "hs_code": hs_code,
            "is_check_required": len(agencies) > 0,
            "agencies": agencies,
            "fetched_at": datetime.utcnow().isoformat(),
        }

    async def _call_api(self, endpoint: str, params: dict) -> dict:
        """공통 API 호출.

        Args:
            endpoint: API 경로 (base_url에 이어붙임)
            params: 쿼리 파라미터

        Returns:
            파싱된 dict. 에러 시 빈 dict.
        """
        url = f"{self.base_url}{endpoint}"

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url, params=params)
                response.raise_for_status()
                return parse_customs_xml(response.text)
        except httpx.TimeoutException:
            logger.warning("관세청 API 타임아웃: %s", endpoint)
            return {}
        except httpx.HTTPStatusError as e:
            logger.warning("관세청 API HTTP 오류: %s — %s", endpoint, e.response.status_code)
            return {}
        except Exception as e:
            logger.warning("관세청 API 호출 실패: %s — %s", endpoint, str(e))
            return {}


def _safe_float(value: str) -> float:
    """문자열을 float로 변환. 실패 시 0.0."""
    try:
        return float(value.replace(",", ""))
    except (ValueError, AttributeError):
        return 0.0
