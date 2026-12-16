(function () {
    let allItems = [];
    let currentCategory = window.INITIAL_CATEGORY || "all";
    let searchQuery = "";
    let currentSort = "featured";

    const dealsGrid = document.getElementById("deals-grid");
    const emptyState = document.getElementById("empty-state");
    const updateBadge = document.getElementById("update-badge");
    const weekLabel = document.getElementById("week-label");
    const totalDealCount = document.getElementById("total-deal-count");
    const rocketDealCount = document.getElementById("rocket-deal-count");
    const categoryTabs = document.getElementById("category-tabs");
    const searchInput = document.getElementById("search-input");
    const sortSelect = document.getElementById("sort-select");
    const resetFilterBtn = document.getElementById("reset-filter-btn");

    function formatPrice(num) {
        return Number(num || 0).toLocaleString("ko-KR") + "원";
    }

    async function loadDealsData() {
        try {
            const response = await fetch("./data/deals.json?t=" + Date.now());
            if (response.ok) {
                const json = await response.json();
                applyData(json);
                return;
            }
        } catch (err) {
            // 로컬 file:// 프로토콜 폴백
        }

        if (window.DEALS_DATA) {
            applyData(window.DEALS_DATA);
        }
    }

    function applyData(data) {
        allItems = Array.isArray(data.items) ? data.items : [];
        if (updateBadge) {
            const displayTime = data.updated_at_display || data.updated_at;
            if (displayTime) {
                updateBadge.textContent = `📅 마지막 업데이트: ${displayTime}`;
            }
        }
        if (weekLabel && data.week_title) {
            weekLabel.textContent = `🔥 ${data.week_title}`;
        }

        if (totalDealCount) {
            totalDealCount.textContent = `${allItems.length}개`;
        }
        if (rocketDealCount) {
            const rocketCnt = allItems.filter((i) => i.is_rocket).length;
            rocketDealCount.textContent = `${rocketCnt}개`;
        }

        renderDeals();
    }

    function getFilteredAndSortedItems() {
        let filtered = allItems.filter((item) => {
            const matchCat = currentCategory === "all" || item.category === currentCategory;
            const q = searchQuery.trim().toLowerCase();
            const matchSearch =
                !q ||
                (item.title && item.title.toLowerCase().includes(q)) ||
                (item.spec_summary && item.spec_summary.toLowerCase().includes(q)) ||
                (item.unit_price_text && item.unit_price_text.toLowerCase().includes(q)) ||
                (item.category && item.category.toLowerCase().includes(q));
            return matchCat && matchSearch;
        });

        if (currentSort === "price-asc") {
            filtered.sort((a, b) => (a.sale_price || 0) - (b.sale_price || 0));
        } else if (currentSort === "price-desc") {
            filtered.sort((a, b) => (b.sale_price || 0) - (a.sale_price || 0));
        }

        return filtered;
    }

    function renderDeals() {
        const list = getFilteredAndSortedItems();
        dealsGrid.innerHTML = "";

        if (list.length === 0) {
            emptyState.classList.remove("hidden");
            return;
        }
        emptyState.classList.add("hidden");

        list.forEach((item, index) => {
            const card = document.createElement("article");
            card.className = "deal-card";

            const rocketBadge = item.is_rocket
                ? `<span class="badge-rocket">🚀 로켓배송</span>`
                : item.is_free_shipping
                    ? `<span class="badge-rocket">📦 무료배송</span>`
                    : "";

            const unitBadge = item.unit_price_text
                ? `<span class="badge-discount">💡 ${item.unit_price_text}</span>`
                : item.category === "오늘의 골드박스"
                    ? `<span class="badge-discount">⏰ 골드박스 특가</span>`
                    : "";

            const specHtml = (item.unit_price_text || item.spec_summary)
                ? `<div class="ai-curation-box">
                        <span class="ai-curation-label">📌 핵심 규격 · 단가 분석</span>
                        ${[item.unit_price_text, item.spec_summary].filter(Boolean).join(" · ")}
                   </div>`
                : "";

            const ctaLabel = item.unit_price_text
                ? "단가 확인 후 쿠팡 판매가 보기"
                : item.category === "오늘의 골드박스"
                    ? "오늘의 골드박스 특가 확인"
                    : "쿠팡 실시간 판매가 확인";

            card.innerHTML = `
                <div class="card-thumb-wrap">
                    <img src="${item.image_url}" alt="${item.title}" class="card-thumb" loading="lazy" onerror="this.src='https://placehold.co/600x400/e2e8f0/475569?text=SMART+HOTDEAL'">
                    <div class="card-badges">
                        ${unitBadge}
                        ${rocketBadge}
                    </div>
                    <span class="badge-category">${item.category || "추천특가"}</span>
                </div>
                <div class="card-body">
                    <h2 class="product-title">${item.title}</h2>
                    <div class="price-row">
                        <span class="sale-price">${formatPrice(item.sale_price)}</span>
                    </div>
                    ${specHtml}
                    <div class="card-footer">
                        <a href="${item.affiliate_url}" target="_blank" rel="noopener sponsored" class="cta-btn" data-item-id="${item.item_id || ''}" data-category="${item.category || ''}" data-position="${index + 1}">
                            <span>${ctaLabel}</span>
                            <span>👉</span>
                        </a>
                    </div>
                </div>
            `;

            const ctaLink = card.querySelector(".cta-btn");
            if (ctaLink) {
                ctaLink.addEventListener("click", () => {
                    if (typeof window.gtag === "function") {
                        window.gtag("event", "partner_click", {
                            item_id: item.item_id || "",
                            category: item.category || "",
                            position: index + 1,
                            sale_price: item.sale_price || 0,
                        });
                    }
                });
            }

            dealsGrid.appendChild(card);
        });
    }

    if (categoryTabs) {
        categoryTabs.addEventListener("click", (e) => {
            const btn = e.target.closest(".tab-btn");
            if (!btn) return;
            document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
            btn.classList.add("active");
            currentCategory = btn.getAttribute("data-category") || "all";
            renderDeals();
        });
    }

    if (searchInput) {
        searchInput.addEventListener("input", (e) => {
            searchQuery = e.target.value || "";
            renderDeals();
        });
    }

    if (sortSelect) {
        sortSelect.addEventListener("change", (e) => {
            currentSort = e.target.value || "featured";
            renderDeals();
        });
    }

    if (resetFilterBtn) {
        resetFilterBtn.addEventListener("click", () => {
            currentCategory = "all";
            searchQuery = "";
            currentSort = "featured";
            if (searchInput) searchInput.value = "";
            if (sortSelect) sortSelect.value = "featured";
            document.querySelectorAll(".tab-btn").forEach((b) => {
                b.classList.toggle("active", b.getAttribute("data-category") === "all");
            });
            renderDeals();
        });
    }

    loadDealsData();
})();
