import os
import re
import sys
import html
import hmac
import json
import time
import hashlib
import argparse
import requests
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.parse import urlencode, urlparse, parse_qs

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

# 로컬 실행 시 중앙 금고 master.env 로드 (GitHub Actions에서는 Secrets 환경변수 사용)
if not os.getenv("GITHUB_ACTIONS"):
    try:
        from dotenv import load_dotenv
        vault_path = Path.home() / ".secrets" / "master.env"
        if vault_path.exists():
            load_dotenv(vault_path)
    except Exception:
        pass

BASE_DIR = Path(__file__).resolve().parent
# 로컬(coupang_partners/site)과 GitHub Actions 저장소 루트 모두 자동 지원
SITE_DIR = BASE_DIR / "site" if (BASE_DIR / "site").exists() else BASE_DIR
DATA_JSON_PATH = SITE_DIR / "data" / "deals.json"
DATA_JS_PATH = SITE_DIR / "data" / "deals.js"
LAST_SEND_PATH = SITE_DIR / "data" / "last_send.json"

DOMAIN = "https://api-gateway.coupang.com"
KST = timezone(timedelta(hours=9))

# 가정·육아·펫 대표 실속 슬롯 (4개)
CORE_LIVING_SLOTS = [
    {
        "category": "생활·육아·펫",
        "slot_name": "물티슈",
        "cat_id": "1011",
        "includes": ["물티슈"],
        "excludes": ["기저귀", "삼다수"],
    },
    {
        "category": "생활·육아·펫",
        "slot_name": "키친타월",
        "cat_id": "1013",
        "includes": ["키친타월", "키친타올"],
        "excludes": ["종이컵", "삼다수"],
    },
    {
        "category": "생활·육아·펫",
        "slot_name": "육아 필수템",
        "cat_id": "1014",
        "includes": ["손수건", "가제", "턱받이", "천기저귀"],
        "excludes": ["봉투", "리필", "매직캔", "이지캔", "쓰레기", "휴지통"],
    },
    {
        "category": "생활·육아·펫",
        "slot_name": "반려동물 특가",
        "cat_id": "1022",
        "includes": ["배변패드", "패드", "사료", "간식", "츄"],
        "excludes": ["삼다수", "생수", "워터"],
    },
]


def get_season_slots(month: int) -> list[dict]:
    """현재 월(계절)에 맞춰 클릭률이 높은 시즌 인기 키워드 4종을 반환합니다."""
    if month in (11, 12, 1, 2):
        return [
            {"keyword": "가습기", "slot_name": "겨울 가습기", "min_price": 15000, "max_price": 90000},
            {"keyword": "탄소 전기요", "slot_name": "온열 전기요", "min_price": 25000, "max_price": 120000},
            {"keyword": "포켓형 핫팩", "slot_name": "대용량 핫팩", "min_price": 7000, "max_price": 30000},
            {"keyword": "맥세이프 보조배터리", "slot_name": "고속 보조배터리", "min_price": 15000, "max_price": 65000},
        ]
    if month in (3, 4, 5):
        return [
            {"keyword": "공기청정기 필터", "slot_name": "봄 환절기 필터", "min_price": 10000, "max_price": 60000},
            {"keyword": "선크림", "slot_name": "데일리 선크림", "min_price": 8000, "max_price": 40000},
            {"keyword": "피크닉 매트", "slot_name": "나들이 매트", "min_price": 12000, "max_price": 50000},
            {"keyword": "종합비타민", "slot_name": "활력 비타민", "min_price": 10000, "max_price": 50000},
        ]
    if month in (6, 7, 8):
        return [
            {"keyword": "저소음 써큘레이터", "slot_name": "여름 써큘레이터", "min_price": 20000, "max_price": 90000},
            {"keyword": "원룸 제습기", "slot_name": "장마철 제습기", "min_price": 30000, "max_price": 150000},
            {"keyword": "냉감 쿨매트", "slot_name": "시원한 쿨매트", "min_price": 15000, "max_price": 60000},
            {"keyword": "손풍기 휴대용 선풍기", "slot_name": "휴대용 손풍기", "min_price": 9000, "max_price": 35000},
        ]
    return [
        {"keyword": "무선 전기포트", "slot_name": "가을 전기포트", "min_price": 15000, "max_price": 70000},
        {"keyword": "보습 바디로션", "slot_name": "환절기 바디로션", "min_price": 8000, "max_price": 40000},
        {"keyword": "경량 캠핑의자", "slot_name": "가을 캠핑의자", "min_price": 15000, "max_price": 60000},
        {"keyword": "홍삼 스틱", "slot_name": "면역력 홍삼", "min_price": 15000, "max_price": 70000},
    ]


def generate_hmac(method: str, url_path: str, secret_key: str, access_key: str) -> str:
    """쿠팡 파트너스 Open API 규격의 HMAC-SHA256 인증 헤더를 생성합니다."""
    parts = url_path.split("?")
    path = parts[0]
    query = parts[1] if len(parts) > 1 else ""

    dt_str = datetime.now(timezone.utc).strftime("%y%m%dT%H%M%SZ")
    message = dt_str + method + path + query

    signature = hmac.new(
        secret_key.encode("utf-8"),
        message.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()

    return f"CEA algorithm=HmacSHA256, access-key={access_key}, signed-date={dt_str}, signature={signature}"


def api_get(access_key: str, secret_key: str, url_path: str) -> dict:
    """공통 쿠팡 파트너스 GET 요청 헬퍼."""
    auth_header = generate_hmac("GET", url_path, secret_key, access_key)
    headers = {
        "Authorization": auth_header,
        "Content-Type": "application/json;charset=UTF-8",
    }
    resp = requests.get(DOMAIN + url_path, headers=headers, timeout=15)
    resp.raise_for_status()
    return resp.json()


def fetch_goldbox(access_key: str, secret_key: str) -> list:
    """오늘 하루만 진행되는 쿠팡 골드박스 타임특가 목록을 조회합니다."""
    body = api_get(access_key, secret_key, "/v2/providers/affiliate_open_api/apis/openapi/v1/products/goldbox")
    return body.get("data", [])


def fetch_keyword_search(access_key: str, secret_key: str, keyword: str, limit: int = 8) -> list:
    """키워드 검색 API로 현재 인기 있는 시즌/트렌드 상품을 조회합니다."""
    url_path = "/v2/providers/affiliate_open_api/apis/openapi/v1/products/search?" + urlencode(
        {"keyword": keyword, "limit": limit}
    )
    body = api_get(access_key, secret_key, url_path)
    return body.get("data", {}).get("productData", [])


def fetch_category_best(access_key: str, secret_key: str, category_id: str, limit: int = 20) -> list:
    """쿠팡 파트너스 카테고리별 베스트 상품을 조회합니다."""
    url_path = f"/v2/providers/affiliate_open_api/apis/openapi/products/bestcategories/{category_id}?" + urlencode(
        {"limit": limit}
    )
    body = api_get(access_key, secret_key, url_path)
    return body.get("data", [])


def clean_title_for_grouping(title: str) -> str:
    """수량, 옵션, 규격 단어를 제거하고 순수 상품 핵심명을 추출하여 중복 그룹화 기준을 만듭니다."""
    cleaned = re.sub(r"\b\d+\s*(?:개|팩|매|p|P|입|롤|통|구|ml|g|kg|L|포)\b", "", title, flags=re.IGNORECASE)
    cleaned = re.sub(r"\b(?:1\+1|2\+1|대용량|소용량|리필)\b", "", cleaned)
    cleaned = re.sub(r"\b\d{2,4}\b", "", cleaned)
    cleaned = re.sub(r"[^\w\s가-힣]", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    words = cleaned.split()
    return " ".join(words[:3]) if len(words) >= 3 else cleaned


def deduplicate_and_pick_cheapest(products: list) -> list:
    """동일 상품군 내에서 수량/옵션 차이로 여러 개가 있을 때 가장 저렴한 1개만 선별합니다."""
    groups = {}
    for p in products:
        name = p.get("productName", "")
        group_key = clean_title_for_grouping(name)
        price = float(p.get("productPrice", 9999999))
        if group_key not in groups or price < float(groups[group_key].get("productPrice", 9999999)):
            groups[group_key] = p
    return list(groups.values())


def extract_item_id(affiliate_url: str, fallback_id: str = "") -> str:
    """쿠팡 파트너스 URL에서 itemId 파라미터를 추출합니다."""
    try:
        qs = parse_qs(urlparse(affiliate_url).query)
        if "itemId" in qs and qs["itemId"]:
            return str(qs["itemId"][0])
    except Exception:
        pass
    return str(fallback_id)


def extract_unit_price_and_spec(title: str, sale_price: int) -> tuple[str, str]:
    """
    상품명과 판매가에서 실제 계산 가능한 단위당 가격과 핵심 스펙만 추출합니다.
    - 단가 오계산(예: 30개입 박스 가격을 1개 무게 100g으로 나누는 함정)을 막기 위해
      곱셈형(예: 100매 x 10팩) 또는 총량·세트 구성이 명확히 표기된 경우에만 단가를 계산합니다.
    - 단일 중량/용량 표기만 있는 경우는 단가를 계산하지 않습니다.
    """
    if sale_price <= 0:
        return "", ""

    unit_price_text = ""

    # 1. 곱셈형 총량/수량 (예: 100매 x 10팩, 500ml*20, 100g x 30개)
    mult_match = re.search(
        r"(\d+(?:\.\d+)?)\s*(매|개입|개|p|P|팩|롤|포|종|정|구|봉|병|캔|ml|mL|L|g|kg)\s*[xX*×]\s*(\d+)\s*(팩|개|입|박스|세트|봉|병|캔|p|P)?",
        title,
    )
    if mult_match:
        val1 = float(mult_match.group(1))
        unit1 = mult_match.group(2)
        val2 = float(mult_match.group(3))
        total = val1 * val2
        if unit1 in ("ml", "mL", "L"):
            total_ml = total * (1000 if unit1 == "L" else 1)
            if total_ml >= 100:
                per_100 = round(sale_price / (total_ml / 100))
                unit_price_text = f"100ml당 약 {per_100:,}원"
        elif unit1 in ("g", "kg"):
            total_g = total * (1000 if unit1 == "kg" else 1)
            if total_g >= 100:
                per_100 = round(sale_price / (total_g / 100))
                unit_price_text = f"100g당 약 {per_100:,}원"
        elif total >= 2:
            unit_label = "매" if unit1 == "매" else ("롤" if unit1 == "롤" else ("포" if unit1 == "포" else "개"))
            per_one = round(sale_price / total)
            unit_price_text = f"1{unit_label}당 약 {per_one:,}원"

    # 2. 총량/세트가 명시된 경우 (예: '총 1000매', '총 2kg', '14종 세트', '10p 세트', '20개입 세트')
    if not unit_price_text:
        explicit_total = re.search(r"총\s*(\d+(?:\.\d+)?)\s*(매|롤|포|개|p|P|kg|g|L|ml|mL)", title)
        if explicit_total:
            val = float(explicit_total.group(1))
            unit = explicit_total.group(2)
            if unit in ("kg", "g"):
                total_g = val * (1000 if unit == "kg" else 1)
                if total_g >= 100:
                    unit_price_text = f"100g당 약 {round(sale_price / (total_g / 100)):,}원"
            elif unit in ("L", "ml", "mL"):
                total_ml = val * (1000 if unit == "L" else 1)
                if total_ml >= 100:
                    unit_price_text = f"100ml당 약 {round(sale_price / (total_ml / 100)):,}원"
            elif val >= 2:
                unit_label = "매" if unit == "매" else ("롤" if unit == "롤" else ("포" if unit == "포" else "개"))
                unit_price_text = f"1{unit_label}당 약 {round(sale_price / val):,}원"

    if not unit_price_text:
        set_match = re.search(r"(\d+)\s*(종|p|P|개입|개|팩|롤)\s*세트", title)
        if set_match:
            cnt = int(set_match.group(1))
            unit = set_match.group(2)
            if 2 <= cnt <= 2000:
                unit_label = "종" if unit == "종" else ("롤" if unit == "롤" else "개")
                unit_price_text = f"1{unit_label}당 약 {round(sale_price / cnt):,}원"

    # 3. 핵심 스펙 추출 (제목이 잘릴 때 누락 방지용)
    spec_parts = []
    cap_match = re.search(r"(\d+(?:,\d+)?\s*(?:mAh|ml|mL|L|W))", title, re.IGNORECASE)
    if cap_match:
        spec_parts.append(cap_match.group(1))
    if "UV" in title.upper():
        spec_parts.append("UV 살균")
    if "올스텐" in title:
        spec_parts.append("올스텐")
    if "탄소" in title:
        spec_parts.append("탄소열선")

    return unit_price_text, " · ".join(spec_parts)


def resolve_direct_image_url(img_url: str) -> str:
    """ads-partners.coupang.com 리다이렉트 이미지(광고차단기 차단 원인)를 순수 coupangcdn.com 직링크로 변환합니다."""
    if not img_url or "ads-partners.coupang.com" not in img_url:
        return img_url
    try:
        resp = requests.get(img_url, allow_redirects=False, timeout=5)
        loc = resp.headers.get("Location", "").strip()
        if loc and loc.startswith("http"):
            return loc
    except Exception:
        pass
    return img_url


def build_item(
    idx: int,
    category: str,
    prod: dict,
    collected_at_iso: str,
    prev_prices: dict[str, int],
) -> dict:
    title = prod.get("productName", "추천 특가 상품").strip()
    sale_price = int(float(prod.get("productPrice", 0)))
    affiliate_url = prod.get("productUrl", "https://www.coupang.com")
    item_id = extract_item_id(affiliate_url, str(prod.get("productId", idx)))

    # 직전 스냅샷 대비 ±30% 이상 급변 체크 로그
    if item_id in prev_prices and prev_prices[item_id] > 0:
        old_p = prev_prices[item_id]
        diff_ratio = abs(sale_price - old_p) / old_p
        if diff_ratio >= 0.30:
            print(f"  ⚠️ [가격 급변 감지] {title[:22]}... ({old_p:,}원 -> {sale_price:,}원)")

    unit_price_text, spec_summary = extract_unit_price_and_spec(title, sale_price)
    direct_img = resolve_direct_image_url(prod.get("productImage", ""))

    return {
        "id": f"deal-{idx:03d}",
        "item_id": item_id,
        "category": category,
        "title": title,
        "sale_price": sale_price,
        "unit_price_text": unit_price_text,
        "spec_summary": spec_summary,
        "is_rocket": bool(prod.get("isRocket", False)),
        "is_free_shipping": bool(prod.get("isFreeShipping", False)),
        "image_url": direct_img,
        "affiliate_url": affiliate_url,
        "collected_at": collected_at_iso,
    }


def load_previous_prices() -> dict[str, int]:
    """직전 deals.json에서 item_id별 판매가를 로드합니다."""
    if not DATA_JSON_PATH.exists():
        return {}
    try:
        data = json.loads(DATA_JSON_PATH.read_text(encoding="utf-8"))
        return {
            str(i.get("item_id")): int(i.get("sale_price", 0))
            for i in data.get("items", [])
            if i.get("item_id") and i.get("sale_price")
        }
    except Exception:
        return {}


def notify_telegram(msg: str) -> None:
    """로컬 notifier.py 또는 직접 Telegram API로 알림을 발송합니다."""
    try:
        from notifier import send_telegram_message
        send_telegram_message(msg)
        return
    except ImportError:
        pass

    bot_token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if not bot_token or not chat_id:
        return
    try:
        requests.post(
            f"https://api.telegram.org/bot{bot_token}/sendMessage",
            json={
                "chat_id": chat_id,
                "text": msg,
                "disable_web_page_preview": True,
                "link_preview_options": {"is_disabled": True},
            },
            timeout=10,
        )
        print("  ✅ 텔레그램 알림 발송 완료")
    except Exception as e:
        print(f"  ⚠️ 텔레그램 발송 생략: {e}")


def format_clean_title(raw_title: str, max_len: int = 26) -> str:
    """앞쪽 [접두어] 홍보 문구를 제거하고, 단어 경계 기준으로 자연스럽게 축약합니다."""
    cleaned = re.sub(r"^(?:\[[^\]]+\]\s*)+", "", raw_title.strip()).strip()
    if len(cleaned) <= max_len:
        return cleaned
    words = cleaned.split()
    acc = ""
    for w in words:
        candidate = f"{acc} {w}".strip() if acc else w
        if len(candidate) <= max_len:
            acc = candidate
        else:
            break
    if not acc:
        acc = cleaned[:max_len]
    return acc + "…"


def read_last_send_date() -> str:
    """마지막 공개 채널 발송 성공 날짜(KST, YYYY-MM-DD)를 읽습니다."""
    try:
        return json.loads(LAST_SEND_PATH.read_text(encoding="utf-8")).get("date", "")
    except Exception:
        return ""


def write_last_send_record() -> None:
    """텔레그램 발송이 실제로 성공했을 때만 호출합니다."""
    now = datetime.now(KST)
    LAST_SEND_PATH.parent.mkdir(parents=True, exist_ok=True)
    LAST_SEND_PATH.write_text(
        json.dumps(
            {"date": now.strftime("%Y-%m-%d"), "sent_at": now.isoformat(timespec="seconds")},
            ensure_ascii=False,
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )


def publish_to_public_channel(items: list[dict], live_url: str, display_time: str) -> bool:
    """공개 채널(@smart_hotdeal_kr)로 최종 모바일 최적화 다이제스트 1건을 통합 발행합니다.
    (4,096자 한도 안전장치: HTML 길이 3,800자 초과 시 카테고리 단위로 자동 분할 발송)
    """
    bot_token = (os.getenv("TELEGRAM_BOT_TOKEN") or os.getenv("R2_BOT_TOKEN") or "").strip()
    channel_id = (os.getenv("TELEGRAM_PUBLIC_CHANNEL") or "@smart_hotdeal_kr").strip()
    if not bot_token or not channel_id or not items:
        return False

    category_order = [
        ("오늘의 골드박스", "골드박스", "▍<b>오늘의 골드박스</b>"),
        ("시즌·인기 특가", "시즌", "▍<b>시즌·인기 특가</b>"),
        ("생활·육아·펫", "생활", "▍<b>생활·육아·펫</b>"),
    ]

    all_rocket = all(bool(i.get("is_rocket")) for i in items)
    min_price = min(int(i.get("sale_price", 0)) for i in items if int(i.get("sale_price", 0)) > 0)

    count_parts = []
    for cat_key, short_name, _ in category_order:
        cnt = sum(1 for i in items if i.get("category") == cat_key)
        if cnt:
            count_parts.append(f"{short_name} {cnt}")

    summary_line = f"{' · '.join(count_parts)}  |  최저 {min_price:,}원부터"
    header = f"⚡️ <b>스마트핫딜 · {display_time}</b>\n{summary_line}\n"

    rocket_footer = "전 상품 로켓배송 · " if all_rocket else ""
    footer = (
        f"\n\n🌐 <a href=\"{live_url}\">카테고리별 전체 보기 (스마트 핫딜)</a>\n\n"
        f"<i>{rocket_footer}※ 쿠팡 파트너스 활동으로 일정액의 수수료를 받습니다.</i>"
    )

    sections = []
    for cat_key, _, cat_header in category_order:
        cat_items = [i for i in items if i.get("category") == cat_key]
        if not cat_items:
            continue
        lines = [f"\n{cat_header}"]
        for item in cat_items:
            raw_short = format_clean_title(item.get("title", ""), max_len=26)
            spec_raw = item.get("spec_summary", "").strip()
            # 잘린 제목에 핵심 스펙이 누락된 경우에만 제목 뒤 괄호로 복원 (이미 제목에 있으면 생략)
            missing_specs = [
                tok.strip() for tok in spec_raw.split("·")
                if tok.strip() and tok.strip().lower() not in raw_short.lower()
            ]
            if missing_specs:
                raw_short = f"{raw_short} ({' · '.join(missing_specs)})"

            title = html.escape(raw_short)
            price = int(item.get("sale_price", 0))
            unit_text = html.escape(item.get("unit_price_text", ""))
            url = item.get("affiliate_url", live_url)

            # 가격 줄에는 오직 가격 + (계산된 단가가 있을 때만) 단가만 표시 (일반 스펙 혼동 방지)
            price_extra = [x for x in (unit_text,) if x]
            if not all_rocket and item.get("is_rocket"):
                price_extra.append("로켓")
            extra_str = f" ({' · '.join(price_extra)})" if price_extra else ""

            lines.append(f"• {title}\n   <a href=\"{url}\"><b>{price:,}원</b></a>{extra_str}")
        sections.append("\n".join(lines))

    # 1건 통합 구성 후, HTML 길이가 3,800자 초과 시 자동 분할 폴백
    full_msg = header + "\n".join(sections) + footer
    chunks = []
    if len(full_msg) <= 3800:
        chunks.append(full_msg)
    else:
        current = header
        for sec in sections:
            if len(current) + len(sec) + len(footer) > 3800 and current != header:
                chunks.append(current)
                current = f"⚡️ <b>스마트핫딜 · {display_time} 이어보기</b>\n" + sec
            else:
                current += "\n" + sec
        current += footer
        chunks.append(current)

    print(f"📢 공개 채널({channel_id}) 다이제스트 {len(chunks)}건 발행 중... (총 {len(full_msg)}자)")
    sent_ok = True
    for idx, chunk in enumerate(chunks, 1):
        try:
            res = requests.post(
                f"https://api.telegram.org/bot{bot_token}/sendMessage",
                json={
                    "chat_id": channel_id,
                    "text": chunk,
                    "parse_mode": "HTML",
                    "disable_web_page_preview": True,
                    "link_preview_options": {"is_disabled": True},
                },
                timeout=15,
            )
            if res.status_code == 200 and res.json().get("ok"):
                print(f"  ✅ 공개 채널 다이제스트 발송 성공 ({idx}/{len(chunks)})")
            else:
                sent_ok = False
                print(f"  ⚠️ 공개 채널 발송 실패 [HTTP {res.status_code}]: {res.text[:200]}")
        except Exception as e:
            sent_ok = False
            print(f"  ⚠️ 공개 채널 발송 오류: {e}")
        if idx < len(chunks):
            time.sleep(0.5)
    return sent_ok


def update_weekly_deals(ci_mode: bool = False, force_publish: bool = False) -> bool:
    access_key = os.getenv("COUPANG_ACCESS_KEY", "").strip()
    secret_key = os.getenv("COUPANG_SECRET_KEY", "").strip()

    if not access_key or not secret_key:
        print("⚠️ 쿠팡 Access Key 또는 Secret Key가 설정되지 않았습니다.")
        return False

    now = datetime.now(KST)
    collected_at_iso = now.isoformat(timespec="seconds")
    prev_prices = load_previous_prices()

    collected_items = []
    seen_titles = set()
    idx_counter = 1

    # 1. [오늘의 골드박스] 4개 엄선 (옵션코드만 적힌 티켓·입장권류 제외)
    try:
        goldbox_list = fetch_goldbox(access_key, secret_key)

        def is_valid_goldbox_item(p: dict) -> bool:
            name = (p.get("productName") or "").strip()
            cat_name = (p.get("categoryName") or "").strip()
            if not name or len(name) < 4:
                return False
            if re.match(r"^[A-Za-z]\d+\s*[\.\-\)]", name):
                return False
            if any(k in name for k in ("입장권", "이용권", "숙박권", "관람권", "패스권", "티켓")):
                return False
            if any(k in cat_name for k in ("여행", "티켓")):
                return False
            return True

        clean_gb = [p for p in goldbox_list if is_valid_goldbox_item(p)]
        preferred = [
            p for p in clean_gb
            if 10000 <= float(p.get("productPrice", 0)) <= 150000
        ]
        pool_gb = preferred if len(preferred) >= 4 else (clean_gb if clean_gb else goldbox_list)
        used_gb_cats = set()
        gb_selected = []

        for p in pool_gb:
            cat_name = p.get("categoryName", "")
            if cat_name not in used_gb_cats:
                gb_selected.append(p)
                used_gb_cats.add(cat_name)
            if len(gb_selected) >= 4:
                break

        for p in pool_gb:
            if len(gb_selected) >= 4:
                break
            if p not in gb_selected:
                gb_selected.append(p)

        for p in gb_selected[:4]:
            if float(p.get("productPrice", 0)) <= 0:
                continue
            item = build_item(idx_counter, "오늘의 골드박스", p, collected_at_iso, prev_prices)
            collected_items.append(item)
            seen_titles.add(item["title"])
            idx_counter += 1
            print(f"  🎁 [오늘의 골드박스] {item['title'][:28]}... ({item['sale_price']:,}원 | {item['unit_price_text'] or item['spec_summary'] or '타임특가'})")
    except Exception as e:
        print(f"  ❌ 골드박스 수집 오류: {e}")

    # 2. [시즌·인기 특가] 4개 엄선 (계절 자동 매칭)
    season_slots = get_season_slots(now.month)
    for slot in season_slots:
        try:
            prods = fetch_keyword_search(access_key, secret_key, slot["keyword"], limit=8)
            filtered = [
                p for p in prods
                if p.get("isRocket", False)
                and slot["min_price"] <= float(p.get("productPrice", 0)) <= slot["max_price"]
                and p.get("productName", "") not in seen_titles
            ]
            cand = filtered if filtered else [
                p for p in prods
                if float(p.get("productPrice", 0)) > 0 and p.get("productName", "") not in seen_titles
            ]
            if cand:
                best = min(cand[:3], key=lambda x: float(x.get("productPrice", 9999999)))
                item = build_item(idx_counter, "시즌·인기 특가", best, collected_at_iso, prev_prices)
                collected_items.append(item)
                seen_titles.add(item["title"])
                idx_counter += 1
                print(f"  🔥 [시즌·인기 특가] {slot['slot_name']}: {item['title'][:24]}... ({item['sale_price']:,}원 | {item['unit_price_text'] or item['spec_summary'] or '로켓배송'})")
        except Exception as e:
            print(f"  ❌ 시즌 키워드 [{slot['keyword']}] 수집 오류: {e}")

    # 3. [생활·육아·펫] 4개 엄선
    unique_cat_ids = set(slot["cat_id"] for slot in CORE_LIVING_SLOTS)
    cat_pools = {}
    for cid in unique_cat_ids:
        try:
            cat_pools[cid] = fetch_category_best(access_key, secret_key, cid, limit=25)
        except Exception as e:
            print(f"  ❌ 카테고리 {cid} 수집 오류: {e}")
            cat_pools[cid] = []

    for slot in CORE_LIVING_SLOTS:
        raw_list = cat_pools.get(slot["cat_id"], [])
        cand = [
            p for p in raw_list
            if float(p.get("productPrice", 0)) > 0
            and any(k in p.get("productName", "") for k in slot["includes"])
            and not any(k in p.get("productName", "") for k in slot["excludes"])
            and p.get("productName", "") not in seen_titles
        ]
        deduped = deduplicate_and_pick_cheapest(cand)

        def slot_score(p: dict) -> float:
            """가격 기준 정렬하되, 명확한 총량 단가가 파싱되는 상품에 10% 가산점(Soft preference) 부여."""
            price = float(p.get("productPrice", 9999999))
            unit_txt, _ = extract_unit_price_and_spec(p.get("productName", ""), int(price))
            return price * 0.90 if unit_txt else price

        best = min(deduped, key=slot_score) if deduped else None
        if best:
            item = build_item(idx_counter, slot["category"], best, collected_at_iso, prev_prices)
            collected_items.append(item)
            seen_titles.add(item["title"])
            idx_counter += 1
            print(f"  🛒 [생활·육아·펫] {slot['slot_name']}: {item['title'][:24]}... ({item['sale_price']:,}원 | {item['unit_price_text'] or item['spec_summary'] or '베스트'})")

    if not collected_items:
        print("❌ 수집된 특가 상품이 없습니다.")
        return False

    week_num = (now.day - 1) // 7 + 1
    today_str = now.strftime("%Y-%m-%d")

    payload = {
        "updated_at": today_str,
        "updated_at_iso": collected_at_iso,
        "updated_at_display": f"{now.month}월 {now.day}일 {now.strftime('%H:%M')}",
        "week_title": f"{now.month}월 {week_num}주차 오늘의 골드박스 & 시즌 특가",
        "items": collected_items,
    }

    DATA_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    json_str = json.dumps(payload, ensure_ascii=False, indent=2)
    DATA_JSON_PATH.write_text(json_str + "\n", encoding="utf-8")
    DATA_JS_PATH.write_text(
        "// 로컬 브라우저(file://) 및 정적 웹서버 모두에서 즉시 로드되도록 동기화된 데이터 파일입니다.\n"
        f"window.DEALS_DATA = {json_str};\n",
        encoding="utf-8",
    )

    live_url = "https://heezpark.github.io/smart-hotdeal/"
    if ci_mode or os.getenv("GITHUB_ACTIONS"):
        from seo_builder import build_all_seo_files
        build_all_seo_files()
    else:
        try:
            from deploy_site import deploy_to_github_pages
            live_url = deploy_to_github_pages()
        except Exception as e:
            print(f"  ⚠️ 배포 중 오류: {e}")

    # 공개 채널(@smart_hotdeal_kr) 발행 가드
    # ① 시간대: KST 07:30~12:00 밖이면 발송 생략 (cron 지연 시 저녁 오발송 방지)
    # ② 중복: 오늘 발송 성공 기록이 있으면 생략 (사이트 갱신일과 분리)
    minute_of_day = now.hour * 60 + now.minute
    in_send_window = 7 * 60 + 30 <= minute_of_day <= 12 * 60

    if not force_publish and not in_send_window:
        print(f"⏭️ {now:%H:%M} KST — 발송 시간대(07:30~12:00) 밖이라 공개 채널 발송을 생략합니다.")
    elif not force_publish and read_last_send_date() == today_str:
        print(f"⏭️ 오늘({today_str}) 발송 성공 기록이 있어 공개 채널 발송을 건너뜁니다.")
    else:
        if publish_to_public_channel(collected_items, live_url, payload["updated_at_display"]):
            write_last_send_record()
        else:
            print("⚠️ 공개 채널 발송 실패 — 기록을 남기지 않습니다. 다음 실행에서 재시도합니다.")
    print(f"\n🎉 [완료] 총 {len(collected_items)}개 정직한 단가 기반 상품 업데이트 완료!")
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--ci", action="store_true", help="GitHub Actions CI 모드 (API 업로드 생략)")
    parser.add_argument("--force-publish", action="store_true", help="같은 날에도 공개 채널 강제 재발행")
    args = parser.parse_args()
    success = update_weekly_deals(ci_mode=args.ci, force_publish=args.force_publish)
    sys.exit(0 if success else 1)
