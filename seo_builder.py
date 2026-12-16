import os
import sys
import json
from datetime import datetime, timedelta
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE_DIR = Path(__file__).resolve().parent
SITE_DIR = BASE_DIR / "site" if (BASE_DIR / "site").exists() else BASE_DIR
DATA_JSON_PATH = SITE_DIR / "data" / "deals.json"
SITE_BASE_URL = "https://heezpark.github.io/smart-hotdeal"

MAIN_SEO_GUIDE = {
    "title": "📌 스마트 핫딜 선정 기준 & 실속 비교 가이드",
    "desc": "매일 오전 8시 쿠팡 Open API로 수집한 실제 판매가에서 용량·매수 기반 단위당 가격(100ml·100g·1매당 가격)을 계산해, 허위 정가나 과장 할인율 없이 실속 있는 로켓배송·골드박스 상품만 선별합니다.",
    "faqs": [
        ("가격은 언제 업데이트되나요?", "매일 오전 8시 기준으로 쿠팡 실시간 판매가를 자동 수집해 갱신합니다. 타임특가나 재고 변동에 따라 쿠팡 상세 페이지의 최종 가격이 달라질 수 있습니다."),
        ("단위당 가격(100ml·1매당)은 어떻게 계산되나요?", "상품명에 표기된 용량·수량(예: 100매×10팩, 2L×6개)을 자동 파싱해 현재 판매가로 나눈 참고 수치이며, 수집 데이터에 없는 임의 할인율은 표기하지 않습니다."),
    ],
}

CATEGORY_SEO_PAGES = [
    {
        "slug": "goldbox-deals.html",
        "category": "오늘의 골드박스",
        "title": "오늘의 쿠팡 골드박스 타임특가 베스트 (매일 오전 갱신) | 스마트 핫딜",
        "desc": "매일 아침 새로 열리는 쿠팡 골드박스 한정 수량 타임특가 중 실속 있고 인기 높은 베스트 상품만 엄선한 큐레이션입니다.",
        "h1": "🎁 오늘의 골드박스 한정 타임특가",
        "keywords": "쿠팡 골드박스, 오늘의 특가, 타임특가 추천, 로켓와우 할인, 스마트핫딜",
        "guide_title": "🎁 쿠팡 골드박스 알뜰 구매 체크포인트",
        "guide_desc": "골드박스는 매일 아침 새롭게 열리는 24시간 한정 특가 코너입니다. 옵션 코드만 적힌 모호한 티켓·입장권류를 제외하고 실생활에서 바로 쓰기 좋은 생활·식품·뷰티 특가 위주로 4종을 엄선합니다.",
        "faqs": [
            ("골드박스 특가는 몇 시에 바뀌나요?", "쿠팡 골드박스는 매일 오전 7시에 신규 품목으로 교체되며, 스마트 핫딜에서는 매일 오전 8시에 최신 리스트를 반영합니다."),
            ("와우 멤버십이 없어도 구매할 수 있나요?", "일부 골드박스 품목은 와우회원 전용 할인가가 적용될 수 있으므로, 쿠팡 상품 페이지에서 본인 계정의 최종 결제가를 확인해 주세요."),
        ],
    },
    {
        "slug": "season-deals.html",
        "category": "시즌·인기 특가",
        "title": "계절·시즌 인기 급상승 베스트 특가 (로켓배송 최저가 비교) | 스마트 핫딜",
        "desc": "지금 계절에 가장 검색량이 많은 시즌 필수템(가습기·온열매트·핫팩·생활가전 등) 로켓배송 최저가 비교 리스트입니다.",
        "h1": "🔥 지금 가장 핫한 시즌·인기 급상승 특가",
        "keywords": "겨울 필수템, 가습기 추천, 전기요 특가, 대용량 핫팩, 계절 인기상품 핫딜",
        "guide_title": "🔥 계절·시즌 필수템 비교 기준",
        "guide_desc": "월별 계절 수요에 맞춰 지금 시기에 검색량이 높은 로켓배송 인기 상품만 추립니다. 동일 품목 중복 노출을 줄이고 용량·출력·소재(올스텐, UV 살균, 탄소열선 등) 핵심 스펙을 카드에 함께 정리합니다.",
        "faqs": [
            ("시즌 상품은 어떤 기준으로 바뀌나요?", "현재 월(계절)에 따라 냉방·장마·환절기·방한 키워드를 자동으로 전환해 로켓배송 인기 상품을 수집합니다."),
            ("배송비는 무료인가요?", "로켓배송 또는 무료배송 표시가 있는 상품을 우선 선별하며, 와우 멤버십 여부나 최소 주문 금액에 따라 배송 조건이 달라질 수 있습니다."),
        ],
    },
    {
        "slug": "living-deals.html",
        "category": "생활·육아·펫",
        "title": "생활·육아·반려동물 실속 소모품 최저가 베스트 | 스마트 핫딜",
        "desc": "가정 내 자주 쓰는 생활필수품부터 육아용품, 반려동물 사료·배변패드까지 가성비 최저가만 엄선한 리스트입니다.",
        "h1": "🛒 가정·육아·반려동물 실속 최저가 모음",
        "keywords": "생활용품 최저가, 육아 필수템 추천, 반려동물 배변패드, 고양이 사료 특가",
        "guide_title": "🛒 생필품·육아·반려동물 소모품 단가 비교 팁",
        "guide_desc": "물티슈·화장지·세제·배변패드·사료처럼 반복 구매하는 소모품은 총액보다 1매당·1롤당·100g당 단가가 핵심입니다. 카드 상단의 단위당 가격 배지를 통해 실제 가성비를 빠르게 비교할 수 있습니다.",
        "faqs": [
            ("반복 구매 소모품은 대용량이 항상 저렴한가요?", "대체로 대용량 묶음이 단위당 가격이 낮지만, 행사 시점에 따라 중소용량이 더 저렴할 수 있어 카드의 1매당·100g당 참고 단가를 함께 비교하는 것이 유리합니다."),
            ("육아·반려동물 용품의 유통기한이나 성분은 어디서 보나요?", "스마트 핫딜은 실시간 판매가와 규격 요약만 제공하므로, 상세 성분표와 유통기한 안내는 연결된 쿠팡 상품 상세 페이지에서 반드시 확인해 주세요."),
        ],
    },
]


def render_cards_html(items: list) -> str:
    """구글봇이 자바스크립트 없이도 즉시 색인할 수 있도록 정적 상품 카드 HTML을 생성합니다."""
    cards = []
    for idx, item in enumerate(items, 1):
        is_rocket = item.get("is_rocket")
        is_free = item.get("is_free_shipping")
        rocket_badge = (
            '<span class="badge-rocket">🚀 로켓배송</span>'
            if is_rocket
            else ('<span class="badge-rocket">📦 무료배송</span>' if is_free else "")
        )
        sale_price = int(item.get("sale_price", 0))
        unit_text = item.get("unit_price_text", "")
        spec_text = item.get("spec_summary", "")

        unit_badge = (
            f'<span class="badge-discount">💡 {unit_text}</span>'
            if unit_text
            else ('<span class="badge-discount">⏰ 골드박스 특가</span>' if item.get("category") == "오늘의 골드박스" else "")
        )

        spec_parts = [p for p in (unit_text, spec_text) if p]
        spec_html = (
            f"""                        <div class="ai-curation-box">
                            <span class="ai-curation-label">📌 핵심 규격 · 단가 분석</span>
                            {' · '.join(spec_parts)}
                        </div>"""
            if spec_parts
            else ""
        )

        if unit_text:
            cta_label = "단가 확인 후 쿠팡 판매가 보기"
        elif item.get("category") == "오늘의 골드박스":
            cta_label = "오늘의 골드박스 특가 확인"
        else:
            cta_label = "쿠팡 실시간 판매가 확인"

        cards.append(
            f"""                <article class="deal-card">
                    <div class="card-thumb-wrap">
                        <img src="{item.get('image_url', '')}" alt="{item.get('title', '')}" class="card-thumb" loading="lazy">
                        <div class="card-badges">
                            {unit_badge}
                            {rocket_badge}
                        </div>
                        <span class="badge-category">{item.get('category', '추천특가')}</span>
                    </div>
                    <div class="card-body">
                        <h2 class="product-title">{item.get('title', '')}</h2>
                        <div class="price-row">
                            <span class="sale-price">{sale_price:,}원</span>
                        </div>
{spec_html}
                        <div class="card-footer">
                            <a href="{item.get('affiliate_url', '#')}" target="_blank" rel="noopener sponsored" class="cta-btn" data-item-id="{item.get('item_id', '')}" data-category="{item.get('category', '')}" data-position="{idx}">
                                <span>{cta_label}</span>
                                <span>👉</span>
                            </a>
                        </div>
                    </div>
                </article>"""
        )
    return "\n".join(cards)


def build_json_ld(items: list, page_url: str, page_title: str, updated_at: str) -> str:
    """실제 API 데이터 기반 Schema.org JSON-LD 생성 (구글 검색 한정 효과, 허위 평점/리뷰수 제외)"""
    try:
        base_dt = datetime.strptime(updated_at[:10], "%Y-%m-%d")
    except Exception:
        base_dt = datetime.now()
    valid_from = base_dt.strftime("%Y-%m-%d")
    valid_until = (base_dt + timedelta(days=7)).strftime("%Y-%m-%d")

    item_elements = []
    for idx, item in enumerate(items, 1):
        desc_parts = [p for p in (item.get("unit_price_text", ""), item.get("spec_summary", "")) if p]
        desc_text = " · ".join(desc_parts) if desc_parts else f"{item.get('category', '')} 실시간 판매가 확인"
        offer_obj = {
            "@type": "Offer",
            "url": item.get("affiliate_url", page_url),
            "priceCurrency": "KRW",
            "price": str(item.get("sale_price", 0)),
            "priceValidUntil": valid_until,
            "validFrom": valid_from,
            "itemCondition": "https://schema.org/NewCondition",
            "availability": "https://schema.org/InStock",
            "hasMerchantReturnPolicy": {
                "@type": "MerchantReturnPolicy",
                "applicableCountry": "KR",
                "returnPolicyCategory": "https://schema.org/MerchantReturnFiniteReturnWindow",
                "merchantReturnDays": 30,
                "returnMethod": "https://schema.org/ReturnByMail",
                "returnFees": "https://schema.org/FreeReturn",
            },
        }
        if item.get("is_rocket") or item.get("is_free_shipping"):
            offer_obj["shippingDetails"] = {
                "@type": "OfferShippingDetails",
                "shippingRate": {
                    "@type": "MonetaryAmount",
                    "value": "0",
                    "currency": "KRW",
                },
                "shippingDestination": {
                    "@type": "DefinedRegion",
                    "addressCountry": "KR",
                },
                "deliveryTime": {
                    "@type": "ShippingDeliveryTime",
                    "handlingTime": {
                        "@type": "QuantitativeValue",
                        "minValue": 0,
                        "maxValue": 1,
                        "unitCode": "d",
                    },
                    "transitTime": {
                        "@type": "QuantitativeValue",
                        "minValue": 1,
                        "maxValue": 2,
                        "unitCode": "d",
                    },
                },
            }

        item_elements.append(
            {
                "@type": "ListItem",
                "position": idx,
                "item": {
                    "@type": "Product",
                    "name": item.get("title", ""),
                    "image": item.get("image_url", ""),
                    "description": desc_text,
                    "category": item.get("category", ""),
                    "sku": item.get("item_id") or item.get("id", f"deal-{idx:03d}"),
                    "offers": offer_obj,
                },
            }
        )

    schema = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": page_title,
        "url": page_url,
        "numberOfItems": len(items),
        "itemListElement": item_elements,
    }
    return json.dumps(schema, ensure_ascii=False, indent=2)


def generate_page_html(
    *,
    page_title: str,
    meta_desc: str,
    meta_keywords: str,
    canonical_url: str,
    week_title: str,
    updated_at: str,
    updated_at_display: str = "",
    hero_h1_html: str,
    hero_desc: str,
    items: list,
    active_category: str = "all",
    is_subpage: bool = False,
    guide_title: str = "",
    guide_desc: str = "",
    faqs: list | None = None,
) -> str:
    rocket_cnt = sum(1 for i in items if i.get("is_rocket"))
    display_time = updated_at_display or updated_at
    cards_static_html = render_cards_html(items)
    json_ld_str = build_json_ld(items, canonical_url, page_title, updated_at)

    naver_verify_code = os.getenv("NAVER_SITE_VERIFICATION", "").strip()
    naver_meta_tag = (
        f'\n    <meta name="naver-site-verification" content="{naver_verify_code}" />'
        if naver_verify_code
        else ""
    )

    guide_title = guide_title or MAIN_SEO_GUIDE["title"]
    guide_desc = guide_desc or MAIN_SEO_GUIDE["desc"]
    faq_list = faqs if faqs is not None else MAIN_SEO_GUIDE["faqs"]
    faq_items_html = "\n".join(
        f"""                    <details class="seo-faq-item">
                        <summary class="seo-faq-q">Q. {q}</summary>
                        <p class="seo-faq-a">{a}</p>
                    </details>"""
        for q, a in faq_list
    )

    seo_nav_links = [
        '<a href="./index.html" class="seo-archive-link">🏠 전체 주간 특가 홈</a>'
    ]
    for cfg in CATEGORY_SEO_PAGES:
        label = f'{cfg["category"]} 모음' if "특가" in cfg["category"] else f'{cfg["category"]} 특가 모음'
        seo_nav_links.append(
            f'<a href="./{cfg["slug"]}" class="seo-archive-link">{cfg["h1"].split()[0]} {label}</a>'
        )
    seo_archive_html = "\n                    ".join(seo_nav_links)

    boot_script = (
        f'<script>window.INITIAL_CATEGORY = "{active_category}";</script>'
        if is_subpage
        else ""
    )

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="google-site-verification" content="gOmDi0zFdUG8Tli76G8rBMSMkAp_Pv2YKLdE8J-9Ues" />{naver_meta_tag}
    <!-- Google tag (gtag.js) - GA4 클릭 및 유입 측정 -->
    <script async src="https://www.googletagmanager.com/gtag/js?id=G-352ERCF10T"></script>
    <script>
      window.dataLayer = window.dataLayer || [];
      function gtag(){{dataLayer.push(arguments);}}
      gtag('js', new Date());
      gtag('config', 'G-352ERCF10T');
    </script>
    <title>{page_title}</title>
    <meta name="description" content="{meta_desc}">
    <meta name="keywords" content="{meta_keywords}">
    <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
    <link rel="canonical" href="{canonical_url}">

    <!-- Open Graph / SNS 공유 최적화 -->
    <meta property="og:locale" content="ko_KR">
    <meta property="og:type" content="website">
    <meta property="og:site_name" content="스마트 핫딜 (Smart Hotdeal)">
    <meta property="og:title" content="{page_title}">
    <meta property="og:description" content="{meta_desc}">
    <meta property="og:url" content="{canonical_url}">
    <meta property="og:image" content="{items[0].get('image_url', '') if items else ''}">

    <!-- Twitter Card -->
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{page_title}">
    <meta name="twitter:description" content="{meta_desc}">

    <!-- Google Schema.org 구조화 데이터 (JSON-LD 리치 스니펫) -->
    <script type="application/ld+json">
{json_ld_str}
    </script>

    <link rel="preconnect" href="https://cdn.jsdelivr.net">
    <link rel="stylesheet" as="style" crossorigin href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css" />
    <link rel="stylesheet" href="style.css?v=20261216">
</head>
<body>
    <!-- [필수 0순위] 최상단 공정위 경제적 이해관계 명시 고정 배너 (최종 승인 심사 핵심 요소) -->
    <div class="ftc-disclosure-banner" role="region" aria-label="대가성 문구 안내">
        <div class="container ftc-inner">
            <span class="ftc-badge">공정위 표기</span>
            <p class="ftc-text">
                <strong>이 포스팅(웹페이지)은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.</strong>
            </p>
        </div>
    </div>

    <!-- 상단 네비게이션 헤더 -->
    <header class="site-header">
        <div class="container header-inner">
            <a href="./index.html" class="brand-logo">
                <span class="logo-icon">⚡</span>
                <div class="logo-text-group">
                    <span class="brand-title">SMART HOTDEAL</span>
                    <span class="brand-subtitle">주간 특가 큐레이터</span>
                </div>
            </a>
            <div class="header-meta">
                <span id="update-badge" class="update-pill">📅 마지막 업데이트: {display_time}</span>
                <a href="https://link.coupang.com/a/ioQrUkqKpU" target="_blank" rel="noopener sponsored" class="header-cta-link">쿠팡 홈 바로가기 ↗</a>
            </div>
        </div>
    </header>

    <!-- 메인 히어로 섹션 -->
    <section class="hero-section">
        <div class="container">
            <div class="hero-card">
                <div class="hero-content">
                    <span class="hero-eyebrow" id="week-label">🔥 {week_title}</span>
                    <h1 class="hero-title">{hero_h1_html}</h1>
                    <p class="hero-desc">{hero_desc}</p>
                    <!-- 핵심 바로가기 버튼 2개 (모바일 첫 화면 압축 CRO 최적화) -->
                    <div class="quick-links-bar">
                        <a href="https://t.me/smart_hotdeal_kr" target="_blank" rel="noopener" class="quick-chip chip-telegram" onclick="if(typeof gtag==='function')gtag('event','telegram_channel_click');">
                            <span>✈️ 텔레그램 특가 알림</span>
                        </a>
                        <a href="https://link.coupang.com/a/ioQyhdp6Qu" target="_blank" rel="noopener sponsored" class="quick-chip chip-gold">
                            <span>🎁 오늘의 골드박스 바로가기</span>
                        </a>
                    </div>
                </div>
                <div class="hero-stats">
                    <div class="stat-box">
                        <span class="stat-label">엄선 특가 상품</span>
                        <strong class="stat-value" id="total-deal-count">{len(items)}개</strong>
                    </div>
                    <div class="stat-box">
                        <span class="stat-label">로켓배송 상품</span>
                        <strong class="stat-value accent" id="rocket-deal-count">{rocket_cnt}개</strong>
                    </div>
                    <div class="stat-box">
                        <span class="stat-label">자동 갱신</span>
                        <strong class="stat-value">매일 08시</strong>
                    </div>
                </div>
            </div>
        </div>
    </section>

    <!-- 카테고리 필터 및 검색/정렬 컨트롤 -->
    <section class="controls-section">
        <div class="container">
            <div class="controls-wrapper">
                <div class="category-tabs" id="category-tabs" role="tablist">
                    <button class="tab-btn {'active' if active_category == 'all' else ''}" data-category="all">전체 보기</button>
                    <button class="tab-btn {'active' if active_category == '오늘의 골드박스' else ''}" data-category="오늘의 골드박스">🎁 오늘의 골드박스</button>
                    <button class="tab-btn {'active' if active_category == '시즌·인기 특가' else ''}" data-category="시즌·인기 특가">🔥 시즌·인기 특가</button>
                    <button class="tab-btn {'active' if active_category == '생활·육아·펫' else ''}" data-category="생활·육아·펫">🛒 생활·육아·펫</button>
                </div>

                <div class="filter-right">
                    <div class="search-box">
                        <input type="text" id="search-input" placeholder="상품명 또는 키워드 검색..." aria-label="상품 검색">
                    </div>
                    <select id="sort-select" class="sort-select" aria-label="정렬 기준">
                        <option value="featured">✨ 에디터 추천순</option>
                        <option value="price-asc">💰 낮은 가격순</option>
                        <option value="price-desc">💎 높은 가격순</option>
                    </select>
                </div>
            </div>
        </div>
    </section>

    <!-- 상품 그리드 리스트 (구글 SEO를 위해 정적 HTML 사전 렌더링 포함) -->
    <main class="deals-main">
        <div class="container">
            <div id="deals-grid" class="deals-grid">
{cards_static_html}
            </div>

            <!-- 검색 결과가 없을 때 -->
            <div id="empty-state" class="empty-state hidden">
                <p class="empty-icon">🔍</p>
                <h3>조건에 맞는 특가 상품이 없습니다</h3>
                <p>다른 카테고리를 선택하거나 검색어를 초기화해 보세요.</p>
                <button id="reset-filter-btn" class="reset-btn">전체 상품 보기</button>
            </div>

            <!-- 카테고리별 고유 구매 가이드 & FAQ (Programmatic SEO 차별화) -->
            <section class="seo-guide-section" aria-label="카테고리별 특가 가이드">
                <h2 class="seo-guide-title">{guide_title}</h2>
                <p class="seo-guide-desc">
                    {guide_desc}
                </p>
                <div class="seo-faq-list">
{faq_items_html}
                </div>
                <nav class="seo-archive-nav" aria-label="테마별 특가 페이지 이동">
                    {seo_archive_html}
                </nav>
            </section>
        </div>
    </main>

    <!-- 이용 안내 및 푸터 -->
    <footer class="site-footer">
        <div class="container footer-inner">
            <div class="footer-notice">
                <h4>📢 안내 및 고지사항</h4>
                <ul>
                    <li><strong>이 포스팅(웹페이지)은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.</strong></li>
                    <li>표시된 상품 가격과 할인율은 업데이트 시점 기준이며, 판매처 사정 및 타임특가 종료 여부에 따라 실시간 변동될 수 있습니다.</li>
                    <li>정확한 최종 판매가와 재고 상태는 각 상품의 쿠팡 상세 페이지 이동 버튼에서 확인해 주시기 바랍니다.</li>
                </ul>
            </div>
            <div class="footer-bottom">
                <p class="copyright">© 2026 <strong>Smart Hotdeal (스마트 핫딜)</strong>. Weekly Curation Service. | <a href="./sitemap.xml" style="color:#64748b;">Sitemap</a></p>
            </div>
        </div>
    </footer>

    {boot_script}
    <script src="data/deals.js"></script>
    <script src="app.js"></script>
</body>
</html>
"""


def build_all_seo_files() -> list[str]:
    """메인 index.html, 카테고리별 SEO 랜딩 페이지 4종, sitemap.xml, robots.txt를 일괄 생성합니다."""
    data = json.loads(DATA_JSON_PATH.read_text(encoding="utf-8"))
    all_items = data.get("items", [])
    updated_at = data.get("updated_at", datetime.now().strftime("%Y-%m-%d"))
    updated_at_display = data.get("updated_at_display", updated_at)
    week_title = data.get("week_title", "이번 주 베스트 핫딜")

    generated_files = []

    # 1. 메인 index.html 생성 (정적 카드 + JSON-LD 포함)
    main_html = generate_page_html(
        page_title="스마트 핫딜 (Smart Hotdeal) - 오늘의 골드박스 & 시즌 인기 특가 큐레이션",
        meta_desc="매일 오전 업데이트되는 오늘의 골드박스 타임특가부터 계절 인기템, 가정·육아·반려동물 실속 최저가까지 엄선된 스마트 장바구니 리스트입니다.",
        meta_keywords="쿠팡 골드박스, 오늘의 특가, 겨울 필수템, 가습기 추천, 전기요 특가, 생활용품 최저가, 스마트핫딜",
        canonical_url=f"{SITE_BASE_URL}/",
        week_title=week_title,
        updated_at=updated_at,
        updated_at_display=updated_at_display,
        hero_h1_html='오늘의 골드박스 &amp; 시즌 베스트<br><span class="highlight">실시간 최저가 엄선 픽</span>',
        hero_desc="매일 새롭게 열리는 골드박스 타임특가부터 계절 인기템, 가정·반려동물 필수품까지 실제 판매가와 단위당 가격을 분석해 모았습니다.",
        items=all_items,
        active_category="all",
        is_subpage=False,
    )
    (SITE_DIR / "index.html").write_text(main_html, encoding="utf-8")
    generated_files.append("index.html")

    # 2. 카테고리별 롱테일 SEO 페이지 생성
    for cfg in CATEGORY_SEO_PAGES:
        cat_items = [i for i in all_items if i.get("category") == cfg["category"]]
        if not cat_items:
            cat_items = all_items
        sub_html = generate_page_html(
            page_title=cfg["title"],
            meta_desc=cfg["desc"],
            meta_keywords=cfg["keywords"],
            canonical_url=f"{SITE_BASE_URL}/{cfg['slug']}",
            week_title=f"{week_title} · {cfg['category']}",
            updated_at=updated_at,
            updated_at_display=updated_at_display,
            hero_h1_html=cfg["h1"],
            hero_desc=cfg["desc"],
            items=cat_items,
            active_category=cfg["category"],
            is_subpage=True,
            guide_title=cfg["guide_title"],
            guide_desc=cfg["guide_desc"],
            faqs=cfg["faqs"],
        )
        (SITE_DIR / cfg["slug"]).write_text(sub_html, encoding="utf-8")
        generated_files.append(cfg["slug"])

    # 3. sitemap.xml 생성 (매일 08시 갱신에 맞춰 daily 반영)
    urls_xml = [
        f"""  <url>
    <loc>{SITE_BASE_URL}/</loc>
    <lastmod>{updated_at}</lastmod>
    <changefreq>daily</changefreq>
    <priority>1.0</priority>
  </url>"""
    ]
    for cfg in CATEGORY_SEO_PAGES:
        urls_xml.append(
            f"""  <url>
    <loc>{SITE_BASE_URL}/{cfg['slug']}</loc>
    <lastmod>{updated_at}</lastmod>
    <changefreq>daily</changefreq>
    <priority>0.8</priority>
  </url>"""
        )

    sitemap_content = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls_xml)
        + "\n</urlset>\n"
    )
    (SITE_DIR / "sitemap.xml").write_text(sitemap_content, encoding="utf-8")
    generated_files.append("sitemap.xml")

    # 4. robots.txt 생성 (네이버 Yeti 크롤러 명시 허용 포함)
    robots_content = (
        "User-agent: Yeti\n"
        "Allow: /\n\n"
        "User-agent: *\n"
        "Allow: /\n\n"
        f"Sitemap: {SITE_BASE_URL}/sitemap.xml\n"
    )
    (SITE_DIR / "robots.txt").write_text(robots_content, encoding="utf-8")
    generated_files.append("robots.txt")

    # 5. 구버전 HTML 파일(validFrom 누락 원인 차단)을 메인 페이지 리디렉션으로 안전하게 정리
    legacy_slugs = [
        "baby-living-deals.html",
        "digital-deals.html",
        "food-deals.html",
        "baby-deals.html",
        "pet-deals.html",
    ]
    redirect_html = (
        '<!DOCTYPE html>\n<html lang="ko">\n<head>\n'
        '  <meta charset="UTF-8">\n'
        '  <meta name="robots" content="noindex, follow">\n'
        f'  <link rel="canonical" href="{SITE_BASE_URL}/">\n'
        f'  <meta http-equiv="refresh" content="0; url={SITE_BASE_URL}/">\n'
        '  <title>스마트 핫딜 (Smart Hotdeal)</title>\n'
        '</head>\n<body>\n'
        f'  <p>최신 특가 페이지로 이동 중입니다. <a href="{SITE_BASE_URL}/">여기를 클릭하세요</a>.</p>\n'
        '</body>\n</html>\n'
    )
    for slug in legacy_slugs:
        legacy_path = SITE_DIR / slug
        if legacy_path.exists():
            legacy_path.write_text(redirect_html, encoding="utf-8")
            generated_files.append(slug)

    print(f"✅ [SEO 빌드 완료] 총 {len(generated_files)}개 정적 SEO 파일 생성: {', '.join(generated_files)}")
    return generated_files


if __name__ == "__main__":
    build_all_seo_files()
