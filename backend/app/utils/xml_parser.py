"""관세청 공공데이터 API XML 응답 파서.

관세청 XML 공통 구조:
<response>
  <header>
    <resultCode>00</resultCode>
    <resultMsg>NORMAL SERVICE.</resultMsg>
  </header>
  <body>
    <items>
      <item><field1>value1</field1>...</item>
      <item><field2>value2</field2>...</item>
    </items>
    <numOfRows>10</numOfRows>
    <pageNo>1</pageNo>
    <totalCount>100</totalCount>
  </body>
</response>
"""

import xml.etree.ElementTree as ET
from typing import Any


def parse_customs_xml(xml_string: str) -> dict[str, Any]:
    """관세청 XML 응답을 파싱하여 dict로 변환.

    Args:
        xml_string: 관세청 API XML 응답 문자열

    Returns:
        파싱된 dict. 구조:
        {
            "result_code": "00",
            "result_msg": "NORMAL SERVICE.",
            "total_count": 100,
            "items": [{"field1": "value1", ...}, ...]
        }
        에러 시 빈 dict 반환.
    """
    try:
        root = ET.fromstring(xml_string)
    except ET.ParseError:
        return {}

    result: dict[str, Any] = {}

    # header
    header = root.find("header")
    if header is not None:
        code_el = header.find("resultCode")
        msg_el = header.find("resultMsg")
        result["result_code"] = code_el.text if code_el is not None else ""
        result["result_msg"] = msg_el.text if msg_el is not None else ""
    else:
        return {}

    # body
    body = root.find("body")
    if body is None:
        return result

    # totalCount, numOfRows, pageNo
    for tag in ("totalCount", "numOfRows", "pageNo"):
        el = body.find(tag)
        if el is not None and el.text is not None:
            try:
                result[tag] = int(el.text)
            except ValueError:
                result[tag] = el.text

    # items
    items_el = body.find("items")
    if items_el is not None:
        items = []
        for item_el in items_el.findall("item"):
            item = {}
            for child in item_el:
                item[child.tag] = child.text if child.text else ""
            items.append(item)
        result["items"] = items
    else:
        result["items"] = []

    return result
