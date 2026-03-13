"""
HS코드 시드 데이터 삽입 스크립트.
external_data_cache 테이블에 ~500건의 HS코드 레코드 삽입.

실행: docker-compose exec backend python -m scripts.seed_hs_data
"""
import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import delete
from app.database import engine, async_session
from app.models.external_data_cache import ExternalDataCache
from app.services.cache_manager import CacheManager

TTL_HOURS = 8760  # 365일


# ============================================================
# 1. 전체 97개 류 (Chapter) — 77류 제외
# ============================================================
CHAPTERS = [
    ("01", "살아 있는 동물", "Live animals"),
    ("02", "육과 식용 설육", "Meat and edible meat offal"),
    ("03", "어류·갑각류", "Fish and crustaceans"),
    ("04", "낙농품·새의 알·천연꿀", "Dairy produce, eggs, honey"),
    ("05", "기타 동물성 생산품", "Products of animal origin"),
    ("06", "살아 있는 수목", "Live trees"),
    ("07", "식용 채소", "Edible vegetables"),
    ("08", "식용 과실·견과류", "Edible fruit and nuts"),
    ("09", "커피·차·향신료", "Coffee, tea, spices"),
    ("10", "곡물", "Cereals"),
    ("11", "제분공업 생산품", "Milling industry products"),
    ("12", "채유용 종자", "Oil seeds"),
    ("13", "락·검·수지", "Lac, gums, resins"),
    ("14", "식물성 편조물", "Vegetable plaiting materials"),
    ("15", "동물성·식물성 유지", "Animal or vegetable fats"),
    ("16", "육·어류 조제품", "Preparations of meat, fish"),
    ("17", "당류", "Sugars"),
    ("18", "코코아", "Cocoa"),
    ("19", "곡물 조제품", "Preparations of cereals"),
    ("20", "채소·과실 조제품", "Preparations of vegetables, fruit"),
    ("21", "각종 조제 식료품", "Miscellaneous edible preparations"),
    ("22", "음료·알코올", "Beverages, spirits"),
    ("23", "사료", "Residues from food industries"),
    ("24", "담배", "Tobacco"),
    ("25", "소금·황·토석류", "Salt, sulphur, earths, stone"),
    ("26", "광", "Ores, slag, ash"),
    ("27", "광물성 연료", "Mineral fuels, oils"),
    ("28", "무기화학품", "Inorganic chemicals"),
    ("29", "유기화학품", "Organic chemicals"),
    ("30", "의료용품", "Pharmaceutical products"),
    ("31", "비료", "Fertilisers"),
    ("32", "염료·안료", "Tanning, dyeing extracts"),
    ("33", "정유·화장품류", "Essential oils, cosmetics"),
    ("34", "비누·윤활제", "Soap, waxes"),
    ("35", "단백질계 물질·효소", "Albuminoidal substances, enzymes"),
    ("36", "화약류", "Explosives"),
    ("37", "사진·영화용 재료", "Photographic goods"),
    ("38", "각종 화학공업 생산품", "Miscellaneous chemical products"),
    ("39", "플라스틱", "Plastics"),
    ("40", "고무", "Rubber"),
    ("41", "원피·가죽", "Raw hides, skins, leather"),
    ("42", "가죽제품·여행용품", "Articles of leather"),
    ("43", "모피", "Furskins"),
    ("44", "목재", "Wood"),
    ("45", "코르크", "Cork"),
    ("46", "짚·기타 편조물", "Manufactures of straw"),
    ("47", "펄프", "Pulp of wood"),
    ("48", "종이", "Paper"),
    ("49", "인쇄서적", "Printed books"),
    ("50", "견", "Silk"),
    ("51", "양모·동물의 모", "Wool, animal hair"),
    ("52", "면", "Cotton"),
    ("53", "기타 식물성 섬유", "Other vegetable textile fibres"),
    ("54", "인조필라멘트", "Man-made filaments"),
    ("55", "인조스테이플섬유", "Man-made staple fibres"),
    ("56", "워딩·부직포", "Wadding, felt, nonwovens"),
    ("57", "양탄자·기타 바닥깔개", "Carpets"),
    ("58", "특수직물", "Special woven fabrics"),
    ("59", "침투·도포 직물", "Impregnated textile fabrics"),
    ("60", "편물", "Knitted or crocheted fabrics"),
    ("61", "편물제 의류", "Articles of apparel, knitted"),
    ("62", "편물제 이외의 의류", "Articles of apparel, not knitted"),
    ("63", "기타 방직용 섬유제품", "Other made up textile articles"),
    ("64", "신발류", "Footwear"),
    ("65", "모자류", "Headgear"),
    ("66", "우산·지팡이", "Umbrellas, walking-sticks"),
    ("67", "조제 깃털", "Prepared feathers"),
    ("68", "석·시멘트·석면 제품", "Articles of stone, cement"),
    ("69", "도자제품", "Ceramic products"),
    ("70", "유리", "Glass"),
    ("71", "귀금속·보석", "Natural pearls, precious stones"),
    ("72", "철강", "Iron and steel"),
    ("73", "철강 제품", "Articles of iron or steel"),
    ("74", "동", "Copper"),
    ("75", "니켈", "Nickel"),
    ("76", "알루미늄", "Aluminium"),
    # 77류는 HS 체계에서 미사용 (reserved), 건너뜀
    ("78", "연", "Lead"),
    ("79", "아연", "Zinc"),
    ("80", "주석", "Tin"),
    ("81", "기타 비금속", "Other base metals"),
    ("82", "비금속제 공구", "Tools of base metal"),
    ("83", "비금속제 각종 제품", "Miscellaneous articles of base metal"),
    ("84", "원자로·보일러·기계류", "Nuclear reactors, boilers, machinery"),
    ("85", "전기기기", "Electrical machinery"),
    ("86", "철도차량", "Railway locomotives"),
    ("87", "차량", "Vehicles"),
    ("88", "항공기·우주선", "Aircraft, spacecraft"),
    ("89", "선박", "Ships, boats"),
    ("90", "광학·정밀기기", "Optical, measuring instruments"),
    ("91", "시계", "Clocks and watches"),
    ("92", "악기", "Musical instruments"),
    ("93", "무기·총포탄", "Arms and ammunition"),
    ("94", "가구·침구·조명", "Furniture, bedding, lighting"),
    ("95", "완구·운동용구", "Toys, games, sports"),
    ("96", "잡품", "Miscellaneous manufactured articles"),
    ("97", "예술품·골동품", "Works of art, antiques"),
]


# ============================================================
# 2. 류 03 수산물 상세 계층
# ============================================================
CHAPTER_03_HEADINGS = [
    # (code, name_ko, name_en, parent_code, tariff_rate, unit)
    ("0301", "살아 있는 어류", "Live fish", "03", 10.0, "KG"),
    ("0302", "신선·냉장 어류", "Fish, fresh or chilled", "03", 10.0, "KG"),
    ("0303", "냉동 어류", "Frozen fish", "03", 10.0, "KG"),
    ("0304", "어류 필레·기타 어육", "Fish fillets and other fish meat", "03", 10.0, "KG"),
    ("0305", "건조·염장·훈제 어류", "Fish, dried, salted or smoked", "03", 10.0, "KG"),
    ("0306", "갑각류", "Crustaceans", "03", 20.0, "KG"),
    ("0307", "연체동물", "Molluscs", "03", 20.0, "KG"),
    ("0308", "수생 무척추동물", "Aquatic invertebrates", "03", 20.0, "KG"),
    ("0309", "어류·갑각류 분 및 펠릿", "Flours, meals and pellets of fish", "03", 5.0, "KG"),
]

CHAPTER_03_SUBHEADINGS = [
    ("030611", "락 랍스터", "Rock lobster", "0306", 20.0, "KG"),
    ("030612", "집게발 랍스터", "Lobsters (Homarus)", "0306", 20.0, "KG"),
    ("030614", "게", "Crabs", "0306", 20.0, "KG"),
    ("030615", "노르웨이 랍스터", "Norway lobsters", "0306", 20.0, "KG"),
    ("030616", "냉동 새우(Coldwater)", "Cold-water shrimps and prawns", "0306", 20.0, "KG"),
    ("030617", "냉동 새우(기타)", "Other shrimps and prawns", "0306", 20.0, "KG"),
    ("030619", "기타 갑각류", "Other crustaceans", "0306", 20.0, "KG"),
    ("030711", "굴(살아 있는 것)", "Live oysters", "0307", 20.0, "KG"),
    ("030721", "가리비(살아 있는 것)", "Live scallops", "0307", 20.0, "KG"),
    ("030731", "홍합", "Mussels", "0307", 20.0, "KG"),
    ("030742", "오징어(살아 있는 것)", "Live cuttle fish and squid", "0307", 20.0, "KG"),
    ("030751", "문어", "Octopus", "0307", 20.0, "KG"),
    ("030760", "달팽이", "Snails", "0307", 8.0, "KG"),
    ("030191", "살아 있는 송어", "Live trout", "0301", 10.0, "KG"),
    ("030199", "기타 살아 있는 어류", "Other live fish", "0301", 10.0, "KG"),
    ("030214", "신선 연어", "Fresh Atlantic salmon", "0302", 10.0, "KG"),
    ("030231", "신선 참치(알바코어)", "Fresh albacore tuna", "0302", 10.0, "KG"),
    ("030271", "신선 틸라피아", "Fresh tilapia", "0302", 10.0, "KG"),
    ("030311", "냉동 연어(홍연어)", "Frozen sockeye salmon", "0303", 10.0, "KG"),
    ("030326", "냉동 장어", "Frozen eels", "0303", 10.0, "KG"),
    ("030341", "냉동 참치(알바코어)", "Frozen albacore tuna", "0303", 10.0, "KG"),
    ("030389", "기타 냉동 어류", "Other frozen fish", "0303", 10.0, "KG"),
    ("030410", "신선·냉장 어류 필레", "Fresh or chilled fish fillets", "0304", 10.0, "KG"),
    ("030490", "기타 어류의 육", "Other fish meat", "0304", 10.0, "KG"),
    ("030541", "훈제 태평양연어", "Smoked Pacific salmon", "0305", 10.0, "KG"),
    ("030810", "해삼", "Sea cucumbers", "0308", 20.0, "KG"),
    ("030890", "기타 수생 무척추동물", "Other aquatic invertebrates", "0308", 20.0, "KG"),
]

CHAPTER_03_HSK = [
    ("0306171000", "냉동 새우(Penaeus속)", "Frozen shrimps and prawns (Penaeus)", "030617", 20.0, "KG",
     "냉동 상태의 보리새우속(Penaeus)에 해당하는 새우. 주요 수출입 품목."),
    ("0306172000", "냉동 새우(Metapenaeus속)", "Frozen shrimps (Metapenaeus)", "030617", 20.0, "KG",
     "냉동 상태의 젓새우속(Metapenaeus)에 해당하는 새우."),
    ("0306179000", "냉동 새우(기타)", "Other frozen shrimps and prawns", "030617", 20.0, "KG",
     "기타 냉동 새우류. 분류되지 않는 냉동 새우."),
    ("0306161000", "냉동 냉수새우(Pandalus속)", "Frozen cold-water shrimps (Pandalus)", "030616", 20.0, "KG",
     "냉수 해역산 새우류. 북대서양 및 북태평양산."),
    ("0306141000", "냉동 대게", "Frozen snow crab", "030614", 20.0, "KG",
     "냉동 상태의 대게(snow crab). 한국 주요 수입 수산물."),
    ("0306149000", "기타 냉동 게", "Other frozen crabs", "030614", 20.0, "KG",
     "대게 외 기타 냉동 게류. 킹크랩, 털게 등."),
    ("0307421000", "냉동 오징어(전체)", "Frozen squid (whole)", "030742", 20.0, "KG",
     "냉동 상태의 오징어. 동남아 및 남미산 수입 주요 품목."),
    ("0307511000", "살아있는 문어(참문어)", "Live octopus (Octopus vulgaris)", "030751", 20.0, "KG",
     "참문어(Octopus vulgaris). 활어 상태 수입."),
    ("0307711000", "살아있는 굴", "Live oysters", "030711", 20.0, "KG",
     "살아있는 굴. 한국 양식 굴 수출 품목."),
    ("0308101000", "냉동 해삼", "Frozen sea cucumbers", "030810", 20.0, "KG",
     "냉동 상태의 해삼. 중국 수출 주요 수산물."),
    ("0302141000", "신선 대서양연어(양식)", "Fresh Atlantic salmon (farmed)", "030214", 10.0, "KG",
     "양식 대서양 연어. 노르웨이·칠레산 주요 수입 품목."),
    ("0303410000", "냉동 알바코어 참치", "Frozen albacore tuna", "030341", 10.0, "KG",
     "냉동 참치(알바코어). 참치캔 원료 수입."),
]


# ============================================================
# 3. 류 33 화장품 상세 계층
# ============================================================
CHAPTER_33_HEADINGS = [
    ("3301", "정유", "Essential oils", "33", 8.0, "KG"),
    ("3302", "혼합향료", "Mixtures of odoriferous substances", "33", 8.0, "KG"),
    ("3303", "향수·화장수", "Perfumes and toilet waters", "33", 8.0, "KG"),
    ("3304", "미용 또는 메이크업 제품", "Beauty or make-up preparations", "33", 6.5, "KG"),
    ("3305", "모발용 제품", "Preparations for use on the hair", "33", 6.5, "KG"),
    ("3306", "구강·치아 위생용 제품", "Preparations for oral or dental hygiene", "33", 8.0, "KG"),
    ("3307", "면도용 제품·체취방지제", "Pre-shave, shaving or after-shave preparations", "33", 8.0, "KG"),
]

CHAPTER_33_SUBHEADINGS = [
    ("330410", "입술 화장품", "Lip make-up preparations", "3304", 6.5, "KG"),
    ("330420", "눈 화장품", "Eye make-up preparations", "3304", 6.5, "KG"),
    ("330430", "매니큐어·페디큐어 제품", "Manicure or pedicure preparations", "3304", 6.5, "KG"),
    ("330491", "파우더(압축된 것 포함)", "Powders, whether or not compressed", "3304", 6.5, "KG"),
    ("330499", "기타 미용 또는 메이크업 제품", "Other beauty or make-up preparations", "3304", 6.5, "KG"),
    ("330510", "샴푸", "Shampoos", "3305", 6.5, "KG"),
    ("330520", "퍼머넌트 웨이빙·스트레이트닝용", "Preparations for permanent waving or straightening", "3305", 6.5, "KG"),
    ("330530", "헤어래커", "Hair lacquers", "3305", 6.5, "KG"),
    ("330590", "기타 모발용 제품", "Other hair preparations", "3305", 6.5, "KG"),
    ("330610", "치약류", "Dentifrices", "3306", 8.0, "KG"),
    ("330710", "면도용 제품", "Shaving preparations", "3307", 8.0, "KG"),
    ("330720", "체취방지제(데오도런트)", "Personal deodorants and antiperspirants", "3307", 8.0, "KG"),
    ("330790", "기타 방향·화장용 제품", "Other perfumery, cosmetic or toilet preparations", "3307", 8.0, "KG"),
    ("330300", "향수·화장수", "Perfumes and toilet waters", "3303", 8.0, "KG"),
    ("330210", "식품·음료 공업용 혼합향료", "Mixtures of odoriferous substances for food/drink", "3302", 8.0, "KG"),
    ("330290", "기타 혼합향료", "Other mixtures of odoriferous substances", "3302", 8.0, "KG"),
    ("330190", "기타 정유(테르펜 부산물 포함)", "Other essential oils (including terpeneless)", "3301", 8.0, "KG"),
]

CHAPTER_33_HSK = [
    ("3304991000", "시트마스크(기타 미용제품)", "Sheet masks (other beauty preparations)", "330499", 6.5, "KG",
     "시트 형태의 얼굴 마스크팩. K-뷰티 대표 수출 품목."),
    ("3304999000", "기타 미용 제품", "Other beauty or make-up preparations", "330499", 6.5, "KG",
     "BB크림, CC크림, 쿠션 팩트 등 기타 미용 제품."),
    ("3304100000", "입술 화장품(립스틱 등)", "Lip cosmetics (lipstick etc.)", "330410", 6.5, "KG",
     "립스틱, 립글로스, 립틴트 등 입술용 화장품."),
    ("3304200000", "눈 화장품(아이섀도 등)", "Eye cosmetics (eye shadow etc.)", "330420", 6.5, "KG",
     "아이섀도, 아이라이너, 마스카라 등 눈용 화장품."),
    ("3304910000", "파우더(분첩 등)", "Powders (face powder etc.)", "330491", 6.5, "KG",
     "파우더, 팩트, 압축 파우더 등 분류. K-뷰티 쿠션 팩트 포함."),
    ("3305100000", "샴푸", "Shampoos", "330510", 6.5, "KG",
     "두발용 세정 제품. 한국산 샴푸 수출 증가 품목."),
    ("3305900000", "기타 모발용 제품(헤어에센스 등)", "Other hair preparations (hair essence etc.)", "330590", 6.5, "KG",
     "헤어에센스, 트리트먼트, 염모제 등 기타 모발 제품."),
    ("3303001000", "향수", "Perfumes", "3303", 8.0, "KG",
     "향수류. 알코올성 조제향료."),
]


# ============================================================
# 4. 류 61 편물의류 상세 계층
# ============================================================
CHAPTER_61_HEADINGS = [
    ("6101", "남성 오버코트(편물제)", "Men's overcoats, knitted", "61", 13.0, "KG"),
    ("6102", "여성 오버코트(편물제)", "Women's overcoats, knitted", "61", 13.0, "KG"),
    ("6103", "남성 수트·앙상블(편물제)", "Men's suits, ensembles, knitted", "61", 13.0, "KG"),
    ("6104", "여성 수트·앙상블(편물제)", "Women's suits, ensembles, knitted", "61", 13.0, "KG"),
    ("6105", "남성 셔츠(편물제)", "Men's shirts, knitted", "61", 13.0, "KG"),
    ("6106", "여성 블라우스·셔츠(편물제)", "Women's blouses and shirts, knitted", "61", 13.0, "KG"),
    ("6107", "남성 속옷(편물제)", "Men's underpants and briefs, knitted", "61", 13.0, "KG"),
    ("6108", "여성 속옷(편물제)", "Women's slips and petticoats, knitted", "61", 13.0, "KG"),
    ("6109", "티셔츠·싱글릿(편물제)", "T-shirts, singlets, knitted", "61", 13.0, "KG"),
    ("6110", "저지·풀오버·스웨터(편물제)", "Jerseys, pullovers, cardigans, knitted", "61", 13.0, "KG"),
    ("6111", "유아용 의류(편물제)", "Babies' garments, knitted", "61", 13.0, "KG"),
    ("6112", "트랙수트·스키수트(편물제)", "Track suits, ski suits, knitted", "61", 13.0, "KG"),
    ("6113", "방호복(편물제)", "Garments coated with plastics, knitted", "61", 13.0, "KG"),
    ("6114", "기타 의류(편물제)", "Other garments, knitted", "61", 13.0, "KG"),
    ("6115", "팬티스타킹·양말(편물제)", "Panty hose, stockings, socks, knitted", "61", 13.0, "KG"),
    ("6116", "장갑(편물제)", "Gloves, mittens, knitted", "61", 13.0, "KG"),
    ("6117", "기타 편물제 의류부속품", "Other knitted clothing accessories", "61", 13.0, "KG"),
]

CHAPTER_61_SUBHEADINGS = [
    ("610910", "면제 티셔츠", "T-shirts of cotton", "6109", 13.0, "KG"),
    ("610990", "기타 재질 티셔츠", "T-shirts of other textile materials", "6109", 13.0, "KG"),
    ("610510", "면제 남성 셔츠", "Men's shirts of cotton", "6105", 13.0, "KG"),
    ("610520", "인조섬유제 남성 셔츠", "Men's shirts of man-made fibres", "6105", 13.0, "KG"),
    ("611010", "양모제 풀오버", "Pullovers of wool or fine animal hair", "6110", 13.0, "KG"),
    ("611020", "면제 풀오버", "Pullovers of cotton", "6110", 13.0, "KG"),
    ("611030", "인조섬유제 풀오버", "Pullovers of man-made fibres", "6110", 13.0, "KG"),
    ("611120", "면제 유아복", "Babies' garments of cotton", "6111", 13.0, "KG"),
    ("611130", "합성섬유제 유아복", "Babies' garments of synthetic fibres", "6111", 13.0, "KG"),
    ("611241", "여성 수영복(합성섬유제)", "Women's swimwear of synthetic fibres", "6112", 13.0, "KG"),
    ("611420", "면제 기타 의류", "Other garments of cotton", "6114", 13.0, "KG"),
    ("611430", "인조섬유제 기타 의류", "Other garments of man-made fibres", "6114", 13.0, "KG"),
    ("611510", "압축 또는 졸임 탄성 스타킹", "Graduated compression hosiery", "6115", 13.0, "KG"),
    ("611521", "합성섬유제 팬티스타킹", "Panty hose of synthetic fibres", "6115", 13.0, "KG"),
    ("611596", "합성섬유제 양말", "Socks of synthetic fibres", "6115", 13.0, "KG"),
    ("611610", "플라스틱 침투 장갑", "Gloves impregnated with plastics", "6116", 13.0, "KG"),
    ("610110", "양모제 남성 오버코트", "Men's overcoats of wool", "6101", 13.0, "KG"),
    ("610210", "양모제 여성 오버코트", "Women's overcoats of wool", "6102", 13.0, "KG"),
    ("610331", "면제 남성 재킷", "Men's jackets of cotton, knitted", "6103", 13.0, "KG"),
    ("610431", "면제 여성 재킷", "Women's jackets of cotton, knitted", "6104", 13.0, "KG"),
    ("610610", "면제 여성 블라우스", "Women's blouses of cotton, knitted", "6106", 13.0, "KG"),
    ("610711", "면제 남성 팬티", "Men's underpants of cotton, knitted", "6107", 13.0, "KG"),
    ("610821", "면제 여성 팬티", "Women's briefs of cotton, knitted", "6108", 13.0, "KG"),
]

CHAPTER_61_HSK = [
    ("6109100000", "면제 티셔츠", "T-shirts of cotton, knitted", "610910", 13.0, "KG",
     "면으로 만든 편물제 티셔츠. 의류 수출 주요 품목."),
    ("6109901000", "합성섬유제 티셔츠", "T-shirts of synthetic fibres, knitted", "610990", 13.0, "KG",
     "합성섬유(폴리에스터 등)로 만든 편물제 티셔츠."),
    ("6110201000", "면제 풀오버(남성용)", "Pullovers of cotton, for men", "611020", 13.0, "KG",
     "면으로 만든 남성용 편물제 풀오버·스웨터."),
    ("6105100000", "면제 남성 셔츠(편물제)", "Men's shirts of cotton, knitted", "610510", 13.0, "KG",
     "면 편물제 남성용 셔츠. 폴로 셔츠 포함."),
    ("6110301000", "인조섬유제 풀오버(여성용)", "Pullovers of man-made fibres, for women", "611030", 13.0, "KG",
     "인조섬유(아크릴, 폴리에스터 등)로 만든 여성용 편물제 풀오버."),
    ("6111200000", "면제 유아복", "Babies' garments of cotton, knitted", "611120", 13.0, "KG",
     "면 편물제 유아용 의류. 아기 내의, 우주복 등."),
    ("6115961000", "합성섬유제 양말(스포츠용)", "Sports socks of synthetic fibres", "611596", 13.0, "KG",
     "합성섬유제 스포츠 양말. 기능성 양말류."),
    ("6110101000", "양모제 남성 풀오버", "Pullovers of wool, for men", "611010", 13.0, "KG",
     "양모(캐시미어 포함) 남성용 풀오버. 프리미엄 니트웨어."),
    ("6112410000", "합성섬유제 여성 수영복", "Women's swimwear of synthetic fibres", "611241", 13.0, "KG",
     "합성섬유 편물제 여성 수영복. 스포츠의류 품목."),
    ("6116101000", "플라스틱 침투 작업용 장갑", "Work gloves impregnated with plastics", "611610", 13.0, "KG",
     "플라스틱 침투 편물제 작업용 장갑. 산업용 소모품."),
]


# ============================================================
# 5. 류 73 철강제품 상세 계층
# ============================================================
CHAPTER_73_HEADINGS = [
    ("7301", "널말뚝", "Sheet piling of iron or steel", "73", 0.0, "KG"),
    ("7302", "철도용 레일", "Railway track construction material", "73", 0.0, "KG"),
    ("7303", "주철관", "Tubes, pipes of cast iron", "73", 8.0, "KG"),
    ("7304", "철강제 이음매 없는 관", "Seamless tubes and pipes of iron or steel", "73", 8.0, "KG"),
    ("7305", "기타 철강관(외경 406mm 초과)", "Other tubes and pipes (>406mm)", "73", 8.0, "KG"),
    ("7306", "기타 철강관", "Other tubes, pipes of iron or steel", "73", 8.0, "KG"),
    ("7307", "철강제 관 연결구류", "Tube or pipe fittings of iron or steel", "73", 8.0, "KG"),
    ("7308", "철강제 구조물", "Structures of iron or steel", "73", 8.0, "KG"),
    ("7309", "철강제 탱크·통", "Reservoirs, tanks, vats of iron or steel", "73", 8.0, "KG"),
    ("7310", "철강제 드럼·캔", "Tanks, casks, drums, cans of iron or steel", "73", 8.0, "KG"),
    ("7311", "압축·액화가스용 용기", "Containers for compressed or liquefied gas", "73", 8.0, "KG"),
    ("7312", "철강제 연선·케이블", "Stranded wire, ropes, cables", "73", 8.0, "KG"),
    ("7313", "철강제 가시철선·띠", "Barbed wire, twisted hoop", "73", 8.0, "KG"),
    ("7314", "철강제 직포·격자", "Cloth, grill, netting of iron wire", "73", 8.0, "KG"),
    ("7315", "체인", "Chain and parts thereof", "73", 8.0, "KG"),
    ("7316", "앵커·갈고리", "Anchors, grapnels", "73", 8.0, "KG"),
    ("7317", "못·핀·압정", "Nails, tacks, drawing pins", "73", 8.0, "KG"),
    ("7318", "나사·볼트·너트·와셔", "Screws, bolts, nuts, washers", "73", 8.0, "KG"),
    ("7319", "봉침·뜨개바늘·송곳", "Sewing needles, knitting needles", "73", 8.0, "EA"),
    ("7320", "스프링·판스프링", "Springs and leaves for springs", "73", 8.0, "KG"),
    ("7321", "철강제 난로·조리기구", "Stoves, ranges, cookers of iron or steel", "73", 8.0, "EA"),
    ("7322", "철강제 방열기", "Radiators for central heating", "73", 8.0, "KG"),
    ("7323", "철강제 식탁·주방·가정용품", "Table, kitchen or household articles", "73", 8.0, "EA"),
    ("7324", "위생용품(싱크·욕조)", "Sanitary ware of iron or steel", "73", 8.0, "KG"),
    ("7325", "철강제 주조물", "Other cast articles of iron or steel", "73", 8.0, "KG"),
    ("7326", "기타 철강제품", "Other articles of iron or steel", "73", 8.0, "KG"),
]

CHAPTER_73_SUBHEADINGS = [
    ("732391", "주철제 식탁·주방용품", "Table/kitchen articles of cast iron", "7323", 8.0, "EA"),
    ("732393", "스테인리스강제 식탁·주방용품", "Table/kitchen articles of stainless steel", "7323", 8.0, "EA"),
    ("732394", "철·비합금강(법랑) 식탁·주방용품", "Table/kitchen articles of iron, enamelled", "7323", 8.0, "EA"),
    ("732399", "기타 철강제 식탁·주방용품", "Other table/kitchen articles of iron or steel", "7323", 8.0, "EA"),
    ("730431", "냉간인발·압연 이음매없는 관", "Cold-drawn or cold-rolled seamless tubes", "7304", 8.0, "KG"),
    ("730441", "냉간인발·압연 스테인리스 관", "Cold-drawn seamless tubes of stainless steel", "7304", 8.0, "KG"),
    ("730890", "기타 철강 구조물", "Other structures of iron or steel", "7308", 8.0, "KG"),
    ("731811", "목나사", "Coach screws", "7318", 8.0, "KG"),
    ("731815", "기타 나사·볼트(머리 있는 것)", "Other screws and bolts with heads", "7318", 8.0, "KG"),
    ("731816", "너트", "Nuts", "7318", 8.0, "KG"),
    ("732111", "가스 조리기구(가스레인지)", "Cooking appliances using gas", "7321", 8.0, "EA"),
    ("732490", "기타 위생용품", "Other sanitary ware", "7324", 8.0, "KG"),
    ("730411", "이음매 없는 스테인리스 관(라인파이프)", "Seamless stainless steel line pipe", "7304", 8.0, "KG"),
    ("730610", "라인파이프(용접·관)", "Line pipe, welded of iron or steel", "7306", 8.0, "KG"),
    ("730711", "주철제 관 연결구", "Cast fittings of non-malleable cast iron", "7307", 8.0, "KG"),
    ("731210", "연선·로프(스트랜드 와이어)", "Stranded wire, ropes of iron or steel", "7312", 8.0, "KG"),
    ("730810", "교량·교량 부분", "Bridges and bridge-sections", "7308", 8.0, "KG"),
    ("732510", "비금형 주철 주조물", "Non-malleable cast iron articles", "7325", 8.0, "KG"),
    ("730110", "널말뚝(단면판 형상)", "Sheet piling (sections)", "7301", 0.0, "KG"),
    ("731519", "기타 체인", "Other chain of iron or steel", "7315", 8.0, "KG"),
]

CHAPTER_73_HSK = [
    ("7323931000", "스테인리스강 프라이팬", "Stainless steel frying pans", "732393", 8.0, "EA",
     "스테인리스강으로 만든 프라이팬. 주방용품 수출 주요 품목."),
    ("7323939000", "기타 스테인리스강 주방용품", "Other stainless steel kitchen articles", "732393", 8.0, "EA",
     "스테인리스강 냄비, 소스팬, 볼 등 기타 주방용품."),
    ("7323911000", "주철제 프라이팬", "Cast iron frying pans", "732391", 8.0, "EA",
     "주철(무쇠)로 만든 프라이팬. 캠핑·요리용."),
    ("7318151000", "육각볼트(강도 800MPa 이상)", "Hex bolts (tensile strength >= 800MPa)", "731815", 8.0, "KG",
     "고강도 육각볼트. 자동차·조선·건설 산업 필수 부품."),
    ("7318161000", "육각너트(강도 800MPa 이상)", "Hex nuts (tensile strength >= 800MPa)", "731816", 8.0, "KG",
     "고강도 육각너트. 볼트와 함께 체결에 사용."),
    ("7308900000", "기타 철강 구조물", "Other structures of iron or steel", "730890", 8.0, "KG",
     "교량, 타워, 플랜트용 철골 구조물."),
    ("7326909000", "기타 철강제품", "Other articles of iron or steel", "7326", 8.0, "KG",
     "분류되지 않는 기타 철강 제품."),
]


# ============================================================
# 6. 류 84 기계류 상세 계층
# ============================================================
CHAPTER_84_HEADINGS = [
    ("8401", "원자로·핵연료 요소", "Nuclear reactors, fuel elements", "84", 0.0, "EA"),
    ("8402", "증기보일러", "Steam or other vapour generating boilers", "84", 0.0, "EA"),
    ("8403", "중앙난방용 보일러", "Central heating boilers", "84", 8.0, "EA"),
    ("8404", "보일러 보조기기", "Auxiliary plant for boilers", "84", 8.0, "EA"),
    ("8407", "불꽃점화 왕복엔진", "Spark-ignition reciprocating engines", "84", 8.0, "EA"),
    ("8408", "압축점화 내연기관", "Compression-ignition engines (diesel)", "84", 8.0, "EA"),
    ("8409", "엔진 부분품", "Parts for engines", "84", 8.0, "EA"),
    ("8410", "수력터빈·물레방아", "Hydraulic turbines, water wheels", "84", 0.0, "EA"),
    ("8411", "터보제트·터보프롭 엔진", "Turbo-jets, turbo-propellers", "84", 0.0, "EA"),
    ("8412", "기타 엔진·원동기", "Other engines and motors", "84", 8.0, "EA"),
    ("8413", "펌프", "Pumps for liquids", "84", 8.0, "EA"),
    ("8414", "에어펌프·진공펌프·팬", "Air or vacuum pumps, fans", "84", 8.0, "EA"),
    ("8415", "에어컨", "Air conditioning machines", "84", 8.0, "EA"),
    ("8416", "버너", "Furnace burners", "84", 8.0, "EA"),
    ("8417", "공업용 노·오븐", "Industrial furnaces and ovens", "84", 8.0, "EA"),
    ("8418", "냉장고·냉동고", "Refrigerators, freezers", "84", 8.0, "EA"),
    ("8419", "가열·냉각 기기", "Machinery for treatment by temperature change", "84", 8.0, "EA"),
    ("8420", "캘린더·압연기", "Calendering or rolling machines", "84", 8.0, "EA"),
    ("8421", "원심분리기·필터", "Centrifuges, filtering machinery", "84", 8.0, "EA"),
    ("8422", "세척기·건조기·포장기", "Dish washing, filling, packing machinery", "84", 8.0, "EA"),
    ("8423", "중량측정기기(저울)", "Weighing machinery", "84", 8.0, "EA"),
    ("8424", "분사·살포기기", "Mechanical appliances for spraying", "84", 8.0, "EA"),
    ("8425", "풀리·윈치·캡스턴", "Pulley tackle, hoists, winches", "84", 8.0, "EA"),
    ("8426", "데릭·크레인·이동식 양하기", "Derricks, cranes, mobile lifting frames", "84", 8.0, "EA"),
    ("8427", "포크리프트", "Fork-lift trucks", "84", 8.0, "EA"),
    ("8428", "기타 하역기기", "Other lifting, handling machinery", "84", 8.0, "EA"),
    ("8429", "불도저·로더·그레이더", "Self-propelled bulldozers, graders", "84", 8.0, "EA"),
    ("8430", "기타 토목기계", "Other earth moving machinery", "84", 8.0, "EA"),
    ("8431", "토목·하역기계 부분품", "Parts for lifting/earth-moving machinery", "84", 8.0, "KG"),
    ("8432", "농업용 기기", "Agricultural machinery for soil preparation", "84", 0.0, "EA"),
    ("8433", "수확기·탈곡기", "Harvesting or threshing machinery", "84", 0.0, "EA"),
    ("8434", "착유기·낙농기기", "Milking machines, dairy machinery", "84", 0.0, "EA"),
    ("8436", "농·원예·양잠용 기기", "Other agricultural, horticultural machinery", "84", 0.0, "EA"),
    ("8437", "종자·곡물 정선기", "Machines for cleaning, sorting seeds/grain", "84", 0.0, "EA"),
    ("8438", "식품·음료 공업용 기기", "Machinery for food or drink preparation", "84", 8.0, "EA"),
    ("8439", "펄프·제지기", "Machinery for making pulp, paper", "84", 0.0, "EA"),
    ("8440", "제본기", "Book-binding machinery", "84", 8.0, "EA"),
    ("8441", "종이가공기", "Other machinery for making paper articles", "84", 8.0, "EA"),
    ("8443", "인쇄기·프린터", "Printing machinery, printers", "84", 0.0, "EA"),
    ("8444", "방사·권취기(인조섬유용)", "Machines for extruding man-made textiles", "84", 0.0, "EA"),
    ("8445", "방적기·연사기", "Machines for preparing textile fibres", "84", 0.0, "EA"),
    ("8447", "편물기", "Knitting machines", "84", 0.0, "EA"),
    ("8448", "방직기 보조기기·부분품", "Auxiliary machinery for weaving", "84", 0.0, "EA"),
    ("8450", "세탁기", "Household or laundry washing machines", "84", 8.0, "EA"),
    ("8451", "세정·건조·다림질 기기", "Machinery for washing, drying, ironing", "84", 8.0, "EA"),
    ("8452", "재봉틀", "Sewing machines", "84", 8.0, "EA"),
    ("8453", "피혁가공기", "Machinery for hides, skins, leather", "84", 8.0, "EA"),
    ("8455", "금속 압연기", "Metal-rolling mills", "84", 0.0, "EA"),
    ("8456", "레이저·초음파 가공기", "Machine-tools for working by laser", "84", 0.0, "EA"),
    ("8457", "머시닝센터", "Machining centres", "84", 0.0, "EA"),
    ("8458", "선반(금속 절삭용)", "Lathes for removing metal", "84", 0.0, "EA"),
    ("8459", "드릴링·밀링 머신", "Machine-tools for drilling, milling", "84", 0.0, "EA"),
    ("8460", "연삭기·연마기", "Machine-tools for deburring, grinding", "84", 0.0, "EA"),
    ("8461", "셰이퍼·기어커팅머신", "Machine-tools for planing, gear cutting", "84", 0.0, "EA"),
    ("8462", "프레스(금속 가공용)", "Machine-tools for forging, pressing", "84", 0.0, "EA"),
    ("8463", "기타 금속 가공기", "Other machine-tools for working metal", "84", 0.0, "EA"),
    ("8465", "목재 가공기", "Machine-tools for working wood", "84", 0.0, "EA"),
    ("8466", "공작기계 부분품·부속품", "Parts and accessories for machine-tools", "84", 0.0, "KG"),
    ("8467", "공압식·유압식 핸드공구", "Pneumatic or hydraulic hand tools", "84", 8.0, "EA"),
    ("8468", "납땜·용접기기", "Machinery for soldering, brazing, welding", "84", 8.0, "EA"),
    ("8470", "계산기·회계기·금전등록기", "Calculating machines, cash registers", "84", 0.0, "EA"),
    ("8471", "자동자료처리기계(컴퓨터)", "Automatic data processing machines", "84", 0.0, "EA"),
    ("8472", "기타 사무용 기기", "Other office machines", "84", 0.0, "EA"),
    ("8473", "컴퓨터·사무기기 부분품", "Parts for ADP machines, office machines", "84", 0.0, "KG"),
    ("8474", "선별·분쇄·혼합기기", "Machinery for sorting, crushing, mixing", "84", 8.0, "EA"),
    ("8475", "유리 제조기기", "Machines for assembling lamps, glass", "84", 0.0, "EA"),
    ("8476", "자동판매기", "Automatic goods-vending machines", "84", 8.0, "EA"),
    ("8477", "고무·플라스틱 가공기", "Machinery for working rubber or plastics", "84", 8.0, "EA"),
    ("8479", "기타 고유한 기능기기", "Machines with individual functions", "84", 8.0, "EA"),
    ("8480", "금형", "Moulding boxes, moulds", "84", 8.0, "EA"),
    ("8481", "밸브·콕(관용)", "Taps, cocks, valves for pipes", "84", 8.0, "EA"),
    ("8482", "볼베어링·롤러베어링", "Ball or roller bearings", "84", 8.0, "EA"),
    ("8483", "변속기·기어·풀리·클러치", "Transmission shafts, gears, clutches", "84", 8.0, "KG"),
    ("8484", "개스킷·패킹", "Gaskets and similar joints", "84", 8.0, "KG"),
    ("8486", "반도체·디스플레이 제조기기", "Machines for manufacturing semiconductors", "84", 0.0, "EA"),
    ("8487", "기계 부분품(전기접점 없는 것)", "Machinery parts not containing electrical connectors", "84", 8.0, "KG"),
]

CHAPTER_84_SUBHEADINGS = [
    ("845811", "수치제어식 수평선반", "Horizontal lathes, numerically controlled", "8458", 0.0, "EA"),
    ("845819", "기타 수평선반", "Other horizontal lathes", "8458", 0.0, "EA"),
    ("845891", "수치제어식 기타 선반", "Other lathes, numerically controlled", "8458", 0.0, "EA"),
    ("845899", "기타 선반", "Other lathes", "8458", 0.0, "EA"),
    ("847110", "자동자료처리기계(아날로그·하이브리드)", "Analogue or hybrid ADP machines", "8471", 0.0, "EA"),
    ("847130", "휴대용 자동자료처리기계(노트북)", "Portable ADP machines (laptops)", "8471", 0.0, "EA"),
    ("847141", "기타 자동자료처리기계(CPU+입출력 포함)", "Other ADP machines with CPU, I/O units", "8471", 0.0, "EA"),
    ("847149", "기타 자동자료처리기계(시스템형)", "Other ADP machines in systems", "8471", 0.0, "EA"),
    ("847150", "처리장치(기억·입출력 외)", "Processing units (other than storage/I-O)", "8471", 0.0, "EA"),
    ("847160", "입력·출력장치(모니터·키보드 등)", "Input or output units", "8471", 0.0, "EA"),
    ("847170", "기억장치(하드디스크·SSD 등)", "Storage units", "8471", 0.0, "EA"),
    ("847190", "기타 자동자료처리기계", "Other ADP machines", "8471", 0.0, "EA"),
    ("848610", "반도체 디바이스·IC 제조기", "Machines for manufacturing semiconductor devices", "8486", 0.0, "EA"),
    ("848620", "반도체 디바이스·IC 제조기 부분품", "Parts for semiconductor manufacturing machines", "8486", 0.0, "KG"),
    ("845710", "머시닝센터(수직형)", "Machining centres (vertical)", "8457", 0.0, "EA"),
    ("845720", "머시닝센터(수평형)", "Machining centres (horizontal)", "8457", 0.0, "EA"),
    ("841510", "창문형·벽걸이형 에어컨", "Window or wall type air conditioning machines", "8415", 8.0, "EA"),
    ("841520", "자동차용 에어컨", "Air conditioning machines for motor vehicles", "8415", 8.0, "EA"),
    ("841581", "냉방+난방 겸용 에어컨", "Air conditioning machines with refrigerating unit", "8415", 8.0, "EA"),
    ("841810", "냉장·냉동 겸용 냉장고", "Combined refrigerator-freezers", "8418", 8.0, "EA"),
    ("841821", "압축식 가정용 냉장고", "Household compression-type refrigerators", "8418", 8.0, "EA"),
    ("845010", "가정용 전자동 세탁기(10kg 이하)", "Fully-automatic household washing machines (<= 10kg)", "8450", 8.0, "EA"),
    ("840710", "항공기용 불꽃점화 엔진", "Spark-ignition engines for aircraft", "8407", 0.0, "EA"),
    ("840820", "차량용 디젤엔진", "Diesel engines for vehicles", "8408", 8.0, "EA"),
    ("841330", "연료펌프(주유기용)", "Fuel pumps for dispensing fuel", "8413", 8.0, "EA"),
    ("841391", "펌프 부분품", "Parts for pumps", "8413", 8.0, "KG"),
    ("842710", "자주식 포크리프트", "Self-propelled fork-lift trucks", "8427", 8.0, "EA"),
    ("843810", "제빵기기", "Bakery machinery", "8438", 8.0, "EA"),
    ("844310", "오프셋 인쇄기", "Offset printing machinery", "8443", 0.0, "EA"),
    ("848180", "기타 밸브(관용 콕 포함)", "Other taps, cocks, valves", "8481", 8.0, "EA"),
    ("848210", "볼 베어링", "Ball bearings", "8482", 8.0, "EA"),
    ("848220", "테이퍼 롤러베어링", "Tapered roller bearings", "8482", 8.0, "EA"),
]

CHAPTER_84_HSK = [
    ("8458110000", "CNC 수평선반", "CNC horizontal lathes", "845811", 0.0, "EA",
     "수치제어식(CNC) 수평선반. 자동차 부품·정밀기계 가공의 핵심 장비."),
    ("8458910000", "CNC 기타 선반", "CNC other lathes", "845891", 0.0, "EA",
     "수치제어식(CNC) 수직형 등 기타 선반."),
    ("8457100000", "수직형 머시닝센터", "Vertical machining centres", "845710", 0.0, "EA",
     "수직형 CNC 머시닝센터. 금형·부품 가공 핵심 장비."),
    ("8471300000", "휴대용 자동자료처리기계(노트북)", "Portable ADP machines (laptops)", "847130", 0.0, "EA",
     "노트북 컴퓨터. 한국 전자제품 수출 주요 품목."),
    ("8471410000", "기타 자동자료처리기계(데스크톱)", "Other ADP machines (desktops)", "847141", 0.0, "EA",
     "데스크톱 컴퓨터. CPU, 입출력장치 포함."),
    ("8471600000", "입력·출력장치(모니터·키보드 등)", "Input or output units (monitors, keyboards)", "847160", 0.0, "EA",
     "컴퓨터용 모니터, 키보드, 마우스, 프린터 등 입출력 장치."),
    ("8486100000", "반도체 디바이스·IC 제조용 기기", "Machines for manufacturing semiconductor devices/ICs", "848610", 0.0, "EA",
     "반도체 웨이퍼 가공·칩 제조용 장비. 한국 반도체 산업 핵심."),
    ("8486200000", "반도체 제조기기 부분품", "Parts for semiconductor manufacturing machines", "848620", 0.0, "KG",
     "반도체 제조 장비 부분품. 교체 부품 수입 수요 높음."),
    ("8471700010", "SSD(고체상태드라이브)", "Solid state drives (SSD)", "847170", 0.0, "EA",
     "솔리드스테이트드라이브. 데이터 저장장치."),
    ("8471700020", "HDD(하드디스크드라이브)", "Hard disk drives (HDD)", "847170", 0.0, "EA",
     "하드디스크드라이브. 대용량 데이터 저장장치."),
    ("8415810000", "냉난방 겸용 에어컨", "Air conditioning machines with heating", "841581", 8.0, "EA",
     "냉방과 난방 겸용 에어컨(히트펌프). 가전 주요 품목."),
    ("8418100000", "냉장·냉동 겸용 냉장고", "Combined refrigerator-freezers", "841810", 8.0, "EA",
     "가정용 냉장·냉동 겸용 냉장고. 한국 가전 주력 수출품."),
    ("8450101000", "전자동 세탁기(10kg 이하)", "Fully-automatic washing machines (<= 10kg)", "845010", 8.0, "EA",
     "가정용 전자동 세탁기. 한국 가전 수출 주요 품목."),
]


# ============================================================
# 7. 류 85 전기기기 상세 계층
# ============================================================
CHAPTER_85_HEADINGS = [
    ("8501", "전동기·발전기", "Electric motors and generators", "85", 8.0, "EA"),
    ("8502", "발전세트·회전변환기", "Electric generating sets, rotary converters", "85", 8.0, "EA"),
    ("8503", "전동기·발전기 부분품", "Parts for electric motors, generators", "85", 8.0, "KG"),
    ("8504", "변압기·정류기·인버터", "Transformers, static converters, inductors", "85", 8.0, "EA"),
    ("8505", "전자석·영구자석", "Electro-magnets, permanent magnets", "85", 8.0, "EA"),
    ("8506", "일차전지", "Primary cells and batteries", "85", 8.0, "EA"),
    ("8507", "축전지(이차전지·배터리)", "Electric accumulators (rechargeable batteries)", "85", 8.0, "EA"),
    ("8508", "진공청소기", "Vacuum cleaners", "85", 8.0, "EA"),
    ("8509", "전기기계식 가정용 기기", "Electro-mechanical domestic appliances", "85", 8.0, "EA"),
    ("8510", "면도기·이발기·제모기", "Shavers, hair clippers, hair-removing appliances", "85", 8.0, "EA"),
    ("8511", "전기식 점화·시동장치", "Electrical ignition or starting equipment", "85", 8.0, "EA"),
    ("8512", "전기식 조명·신호장치(차량용)", "Electrical lighting, signalling equipment for vehicles", "85", 8.0, "EA"),
    ("8513", "휴대용 전등", "Portable electric lamps", "85", 8.0, "EA"),
    ("8514", "공업용 전기로·가열기", "Industrial electric furnaces, ovens, heaters", "85", 8.0, "EA"),
    ("8515", "전기식 납땜·용접기", "Electric soldering or welding machines", "85", 8.0, "EA"),
    ("8516", "전열기기(전기온수기·다리미 등)", "Electric water heaters, irons, hair dryers", "85", 8.0, "EA"),
    ("8517", "유선·무선 통신기기(스마트폰 포함)", "Telephone sets, smartphones, communication apparatus", "85", 0.0, "EA"),
    ("8518", "마이크로폰·스피커·증폭기", "Microphones, loudspeakers, amplifiers", "85", 8.0, "EA"),
    ("8519", "음성 재생·녹음기기", "Sound recording or reproducing apparatus", "85", 8.0, "EA"),
    ("8521", "비디오 녹화·재생기기", "Video recording or reproducing apparatus", "85", 8.0, "EA"),
    ("8523", "기록매체(CD·DVD·플래시메모리)", "Discs, tapes, solid-state storage devices", "85", 0.0, "EA"),
    ("8525", "텔레비전 카메라·디지털 카메라", "Transmission apparatus, TV cameras, digital cameras", "85", 0.0, "EA"),
    ("8526", "레이더·항행용 무선기기", "Radar apparatus, radio navigational aids", "85", 0.0, "EA"),
    ("8527", "라디오 방송용 수신기기", "Reception apparatus for radio-broadcasting", "85", 8.0, "EA"),
    ("8528", "모니터·프로젝터·TV 수상기", "Monitors, projectors, TV receivers", "85", 8.0, "EA"),
    ("8529", "TV·라디오 부분품(안테나 등)", "Parts for TV, radio, radar apparatus", "85", 0.0, "KG"),
    ("8530", "전기식 신호·교통제어기기", "Electrical signalling, traffic control equipment", "85", 0.0, "EA"),
    ("8531", "전기식 음향·시각 신호기기(경보기)", "Electric sound or visual signalling apparatus", "85", 8.0, "EA"),
    ("8532", "전기콘덴서(커패시터)", "Electrical capacitors", "85", 0.0, "EA"),
    ("8533", "전기저항기(가변저항 포함)", "Electrical resistors", "85", 0.0, "EA"),
    ("8534", "인쇄회로(PCB)", "Printed circuits", "85", 0.0, "EA"),
    ("8535", "전기회로 개폐·보호장치(1000V 초과)", "Apparatus for switching circuits (>1000V)", "85", 8.0, "EA"),
    ("8536", "전기회로 개폐·보호장치(1000V 이하)", "Apparatus for switching circuits (<=1000V)", "85", 8.0, "EA"),
    ("8537", "전기제어·배전 보드(배전반)", "Boards, panels for electric control", "85", 8.0, "EA"),
    ("8538", "보드·패널·콘솔 부분품", "Parts for boards, panels, consoles", "85", 8.0, "KG"),
    ("8539", "전구·방전등(LED 포함)", "Electric filament or discharge lamps, LEDs", "85", 8.0, "EA"),
    ("8540", "열전자관·냉음극관", "Thermionic, cold cathode valves and tubes", "85", 0.0, "EA"),
    ("8541", "반도체 디바이스(다이오드·트랜지스터)", "Semiconductor devices (diodes, transistors)", "85", 0.0, "EA"),
    ("8542", "집적회로(IC)", "Electronic integrated circuits", "85", 0.0, "EA"),
    ("8543", "기타 전기기기(고유기능 가진 것)", "Electrical machines with individual functions", "85", 8.0, "EA"),
    ("8544", "절연전선·광섬유케이블", "Insulated wire, cable, optical fibre cables", "85", 8.0, "KG"),
    ("8545", "탄소전극·탄소브러시", "Carbon electrodes, carbon brushes", "85", 8.0, "KG"),
    ("8546", "전기절연체", "Electrical insulators", "85", 8.0, "KG"),
    ("8547", "전기기기용 절연부속품", "Insulating fittings for electrical machines", "85", 8.0, "KG"),
    ("8548", "일차전지·축전지 웨이스트", "Waste and scrap of primary cells, batteries", "85", 0.0, "KG"),
]

CHAPTER_85_SUBHEADINGS = [
    ("854231", "프로세서·컨트롤러", "Processors and controllers", "8542", 0.0, "EA"),
    ("854232", "메모리", "Memories", "8542", 0.0, "EA"),
    ("854233", "증폭기", "Amplifiers", "8542", 0.0, "EA"),
    ("854239", "기타 집적회로", "Other integrated circuits", "8542", 0.0, "EA"),
    ("854110", "다이오드(포토다이오드·LED 제외)", "Diodes, other than photosensitive or LED", "8541", 0.0, "EA"),
    ("854121", "트랜지스터(소신호용, 전력1W 미만)", "Transistors (< 1W dissipation)", "8541", 0.0, "EA"),
    ("854129", "기타 트랜지스터", "Other transistors", "8541", 0.0, "EA"),
    ("854140", "감광성 반도체 디바이스(태양전지 포함)", "Photosensitive semiconductor devices", "8541", 0.0, "EA"),
    ("854150", "기타 반도체 디바이스", "Other semiconductor devices", "8541", 0.0, "EA"),
    ("850710", "납축전지(자동차용)", "Lead-acid accumulators (for starting engines)", "8507", 8.0, "EA"),
    ("850720", "기타 납축전지", "Other lead-acid accumulators", "8507", 8.0, "EA"),
    ("850760", "리튬이온 축전지", "Lithium-ion accumulators", "8507", 8.0, "EA"),
    ("850790", "기타 축전지", "Other accumulators", "8507", 8.0, "EA"),
    ("851712", "다중회선 유선전화기(스마트폰용)", "Telephones for cellular networks (smartphones)", "8517", 0.0, "EA"),
    ("851762", "수신·변환·송신 기기(라우터·모뎀 등)", "Machines for reception/conversion/transmission", "8517", 0.0, "EA"),
    ("852812", "컬러 TV 수상기(모니터 겸용)", "Colour TV receivers (with monitor)", "8528", 8.0, "EA"),
    ("852821", "컬러 비디오 모니터", "Colour video monitors", "8528", 8.0, "EA"),
    ("852872", "기타 컬러 TV 수상기", "Other colour TV receivers", "8528", 8.0, "EA"),
    ("852580", "텔레비전 카메라·디지털 카메라", "Television cameras, digital cameras", "8525", 0.0, "EA"),
    ("852351", "플래시메모리(반도체 기록매체)", "Solid-state non-volatile storage devices (flash)", "8523", 0.0, "EA"),
    ("853400", "인쇄회로(PCB)", "Printed circuits", "8534", 0.0, "EA"),
    ("854430", "점화용 배선세트(자동차용 와이어링 하네스)", "Ignition wiring sets for vehicles", "8544", 8.0, "KG"),
    ("850110", "전동기(출력 37.5W 이하)", "Electric motors (output <= 37.5W)", "8501", 8.0, "EA"),
    ("850140", "단상 교류전동기", "Single-phase AC motors", "8501", 8.0, "EA"),
    ("850440", "정류기·인버터", "Static converters (inverters)", "8504", 8.0, "EA"),
    ("850490", "변압기·정류기 부분품", "Parts for transformers, static converters", "8504", 8.0, "KG"),
    ("853690", "기타 전기회로 개폐장치(1000V 이하)", "Other apparatus for switching circuits (<= 1000V)", "8536", 8.0, "EA"),
    ("853710", "수치제어 배전반(1000V 이하)", "Numerically controlled boards (<= 1000V)", "8537", 8.0, "EA"),
    ("853922", "LED 램프·조명기구", "LED lamps and lighting fittings", "8539", 8.0, "EA"),
    ("854190", "기타 반도체 디바이스", "Other semiconductor devices", "8541", 0.0, "EA"),
]

CHAPTER_85_HSK = [
    ("8542321010", "DDR5 SDRAM", "DDR5 SDRAM memories", "854232", 0.0, "EA",
     "DDR5 SDRAM 메모리 반도체. 한국 반도체 수출의 핵심 품목."),
    ("8542321020", "DDR4 SDRAM", "DDR4 SDRAM memories", "854232", 0.0, "EA",
     "DDR4 SDRAM 메모리 반도체. 서버 및 PC용 주력 메모리."),
    ("8542310000", "프로세서·컨트롤러(IC)", "Processors and controllers (IC)", "854231", 0.0, "EA",
     "프로세서 및 컨트롤러 집적회로. AP(Application Processor) 포함."),
    ("8542329000", "기타 메모리(IC)", "Other memory integrated circuits", "854232", 0.0, "EA",
     "NAND Flash, NOR Flash, SRAM 등 기타 메모리 반도체."),
    ("8542330000", "증폭기(IC)", "Amplifier integrated circuits", "854233", 0.0, "EA",
     "증폭기 집적회로. 통신·음향 장비에 사용."),
    ("8542390000", "기타 집적회로", "Other integrated circuits", "854239", 0.0, "EA",
     "ASIC, FPGA, 센서 IC 등 기타 집적회로."),
    ("8517120000", "스마트폰", "Smartphones", "851712", 0.0, "EA",
     "셀룰러 네트워크용 스마트폰. 한국 전자산업 대표 수출 품목."),
    ("8517620000", "수신·변환·송신 기기(라우터 등)", "Routers, modems, network equipment", "851762", 0.0, "EA",
     "라우터, 모뎀, 네트워크 스위치 등 통신 장비."),
    ("8507600000", "리튬이온 축전지", "Lithium-ion accumulators (batteries)", "850760", 8.0, "EA",
     "리튬이온 이차전지. 전기차·ESS용 배터리. 한국 배터리 산업 핵심."),
    ("8507901000", "축전지 부분품(분리막 등)", "Parts for accumulators (separators etc.)", "850790", 8.0, "EA",
     "배터리 분리막, 양극재, 음극재 등 이차전지 소재."),
    ("8541401000", "태양전지(태양광 모듈)", "Solar cells", "854140", 0.0, "EA",
     "태양전지(photovoltaic cells). 재생에너지 관련 주요 수출입 품목."),
    ("8541100000", "다이오드", "Diodes", "854110", 0.0, "EA",
     "다이오드(포토다이오드, LED 제외). 전자 부품 기초 소자."),
    ("8534000000", "인쇄회로(PCB)", "Printed circuit boards (PCB)", "853400", 0.0, "EA",
     "인쇄회로기판. 전자기기 핵심 부품. 다층 PCB 수출 주력."),
    ("8523510000", "플래시메모리(USB 등)", "Flash memory storage devices", "852351", 0.0, "EA",
     "USB 메모리, SD카드 등 플래시 메모리 기반 기록매체."),
    ("8528721000", "LCD TV 수상기", "LCD television receivers", "852872", 8.0, "EA",
     "LCD 텔레비전 수상기. 한국 디스플레이 산업 주요 제품."),
    ("8528721090", "OLED TV 수상기", "OLED television receivers", "852872", 8.0, "EA",
     "OLED 텔레비전 수상기. 프리미엄 TV 시장 주력 제품."),
    ("8525801000", "디지털 카메라", "Digital cameras", "852580", 0.0, "EA",
     "디지털 카메라. 이미지 센서 기술 탑재."),
    ("8544300000", "자동차용 와이어링 하네스", "Wiring harnesses for vehicles", "854430", 8.0, "KG",
     "자동차용 점화·배선 하네스. 한국 자동차 부품 수출 품목."),
    ("8501400000", "단상 교류전동기", "Single-phase AC electric motors", "850140", 8.0, "EA",
     "단상 교류 전동기. 가전·소형 기기에 사용."),
    ("8504400000", "정류기·인버터", "Static converters (inverters)", "850440", 8.0, "EA",
     "정류기·인버터. 태양광, ESS, 산업용 전력 변환 장치."),
    ("8539220000", "LED 램프(일반 조명용)", "LED lamps for general lighting", "853922", 8.0, "EA",
     "LED 조명 램프. 에너지 효율 조명으로 전환 가속."),
]


# ============================================================
# 데이터 빌드 함수
# ============================================================
def build_hs_items() -> list[dict]:
    """모든 HS코드 레코드를 딕셔너리 리스트로 빌드."""
    items = []

    # --- 1) 97개 류 (chapter) ---
    for code, name_ko, name_en in CHAPTERS:
        items.append({
            "data_key": code,
            "data_value": {
                "code": code,
                "level": "chapter",
                "parent_code": None,
                "name_ko": name_ko,
                "name_en": name_en,
                "tariff_rate": None,
                "unit": None,
                "description": f"제{code}류: {name_ko} ({name_en})",
            },
        })

    # --- 2) heading 레벨 ---
    all_headings = (
        CHAPTER_03_HEADINGS
        + CHAPTER_33_HEADINGS
        + CHAPTER_61_HEADINGS
        + CHAPTER_73_HEADINGS
        + CHAPTER_84_HEADINGS
        + CHAPTER_85_HEADINGS
    )
    for code, name_ko, name_en, parent, tariff, unit in all_headings:
        items.append({
            "data_key": code,
            "data_value": {
                "code": code,
                "level": "heading",
                "parent_code": parent,
                "name_ko": name_ko,
                "name_en": name_en,
                "tariff_rate": tariff,
                "unit": unit,
                "description": f"{code} {name_ko} ({name_en})",
            },
        })

    # --- 3) subheading 레벨 ---
    all_subheadings = (
        CHAPTER_03_SUBHEADINGS
        + CHAPTER_33_SUBHEADINGS
        + CHAPTER_61_SUBHEADINGS
        + CHAPTER_73_SUBHEADINGS
        + CHAPTER_84_SUBHEADINGS
        + CHAPTER_85_SUBHEADINGS
    )
    for code, name_ko, name_en, parent, tariff, unit in all_subheadings:
        items.append({
            "data_key": code,
            "data_value": {
                "code": code,
                "level": "subheading",
                "parent_code": parent,
                "name_ko": name_ko,
                "name_en": name_en,
                "tariff_rate": tariff,
                "unit": unit,
                "description": f"{code} {name_ko} ({name_en})",
            },
        })

    # --- 4) hsk 레벨 (10자리) ---
    all_hsk = (
        CHAPTER_03_HSK
        + CHAPTER_33_HSK
        + CHAPTER_61_HSK
        + CHAPTER_73_HSK
        + CHAPTER_84_HSK
        + CHAPTER_85_HSK
    )
    for code, name_ko, name_en, parent, tariff, unit, desc in all_hsk:
        items.append({
            "data_key": code,
            "data_value": {
                "code": code,
                "level": "hsk",
                "parent_code": parent,
                "name_ko": name_ko,
                "name_en": name_en,
                "tariff_rate": tariff,
                "unit": unit,
                "description": desc,
            },
        })

    return items


# ============================================================
# 메인 시드 함수
# ============================================================
async def seed_hs_data():
    """HS코드 시드 데이터를 external_data_cache에 삽입."""
    async with async_session() as session:
        # 멱등성: 기존 hs_code 데이터 전체 삭제
        result = await session.execute(
            delete(ExternalDataCache).where(
                ExternalDataCache.data_type == "hs_code"
            )
        )
        deleted_count = result.rowcount or 0
        print(f"기존 hs_code 레코드 삭제: {deleted_count}건")

        # HS코드 데이터 빌드
        items = build_hs_items()

        # CacheManager.set()으로 삽입
        for item in items:
            await CacheManager.set(
                db=session,
                data_type="hs_code",
                data_key=item["data_key"],
                data_value=item["data_value"],
                ttl_hours=TTL_HOURS,
                source_url=None,
            )

        await session.commit()

        # 레벨별 통계
        level_counts = {}
        for item in items:
            level = item["data_value"]["level"]
            level_counts[level] = level_counts.get(level, 0) + 1

        print(f"\n=== HS코드 시드 데이터 삽입 완료 ===")
        print(f"총 삽입 건수: {len(items)}건")
        print(f"  - chapter (류): {level_counts.get('chapter', 0)}건")
        print(f"  - heading (호): {level_counts.get('heading', 0)}건")
        print(f"  - subheading (소호): {level_counts.get('subheading', 0)}건")
        print(f"  - hsk (10자리): {level_counts.get('hsk', 0)}건")
        print(f"TTL: {TTL_HOURS}시간 (365일)")


if __name__ == "__main__":
    asyncio.run(seed_hs_data())
