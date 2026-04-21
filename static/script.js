// /* ═══════════════════════════════════════════════
//    Pulse — script.js
//    Handles: dark mode, font, category filter,
//    card save/track, search, sorting, toasts,
//    why modal, hero stats
//    ═══════════════════════════════════════════════ */

// let toastTimer = null;
// let currentView = 'grid';
// let currentSort = 'adaptive';
// let currentCat  = 'all';

// // ─── INIT ───────────────────────────────────────
// function initApp() {
//     initFooterClock();
//     updateSavedBadge();
//     loadHeroStats();
//     // Keyboard shortcut: ⌘K to focus search
//     document.addEventListener('keydown', e => {
//         if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
//             e.preventDefault();
//             document.getElementById('search-input')?.focus();
//         }
//         if (e.key === 'Escape') { closeSearch(); closeWhy(); }
//     });
// }

// function initIndex() {
//     currentCat = window.ACTIVE_CAT || 'all';
//     filterCards(currentCat, null, false);
//     updateSavedBadge();
//     loadHeroStats();
//     // Keep hero stats fresh — refresh every 5s so top category is always current
//     setInterval(loadHeroStats, 5000);
// }

// // ─── DARK MODE ──────────────────────────────────
// function toggleDark() {
//     const isDark = document.documentElement.dataset.theme === 'dark';
//     const newMode = isDark ? 'off' : 'on';
//     fetch('/api/dark_mode', {
//         method: 'POST',
//         headers: {'Content-Type':'application/json'},
//         body: JSON.stringify({mode: newMode})
//     }).then(r=>r.json()).then(d => {
//         document.documentElement.dataset.theme = d.active ? 'dark' : 'light';
//         const btn = document.getElementById('dark-btn');
//         if (btn) btn.textContent = d.active ? '🌙' : '☀️';
//         showToast(d.active ? '🌙 Dark mode on — saved' : '☀️ Light mode on — saved', '◐');
//     });
// }

// // ─── FONT SIZE ──────────────────────────────────
// function setFont(size) {
//     document.documentElement.dataset.font = size;
//     document.querySelectorAll('.fs-btn').forEach(b => {
//         b.classList.toggle('on', b.dataset.size === size);
//     });
//     fetch('/api/font_size', {
//         method:'POST', headers:{'Content-Type':'application/json'},
//         body: JSON.stringify({size})
//     });
//     showToast(`Font size → ${size}`, 'Aa');
// }

// // ─── CATEGORY FILTER ────────────────────────────
// function filterCards(cat, tabEl, notify = true) {
//     currentCat = cat;

//     // Update tab states
//     document.querySelectorAll('.cat-tab').forEach(t => {
//         t.classList.toggle('active', t.dataset.cat === cat);
//     });

//     // Show/hide description
//     document.querySelectorAll('.cdesc').forEach(d => {
//         d.classList.toggle('show', d.dataset.cat === cat);
//     });

//     // Filter cards
//     const cards = document.querySelectorAll('.card');
//     let visible = 0;
//     cards.forEach(card => {
//         const show = cat === 'all' || card.dataset.cat === cat;
//         if (show) {
//             card.classList.remove('hidden');
//             visible++;
//         } else {
//             card.classList.add('hidden');
//         }
//     });

//     // Update count
//     const countEl = document.getElementById('cards-count');
//     if (countEl) countEl.textContent = `${visible} article${visible !== 1 ? 's' : ''}`;

//     // Empty state
//     const empty = document.getElementById('empty-state');
//     if (empty) empty.classList.toggle('hidden', visible > 0);

//     // Record click and re-sort tabs
//     if (cat !== 'all') {
//         fetch('/api/click_category', {
//             method: 'POST',
//             headers: {'Content-Type':'application/json'},
//             body: JSON.stringify({category: cat})
//         }).then(r=>r.json()).then(data => {
//             reorderTabs(data.category_order);
//             loadHeroStats(); // refresh top category stat immediately after click
//             if (notify) showToast(`${cat.charAt(0).toUpperCase()+cat.slice(1)} selected — score updated`, '◈');
//         });
//     }
// }

// function reorderTabs(order) {
//     const tabsContainer = document.getElementById('cat-tabs');
//     if (!tabsContainer) return;

//     // Skip 'all' tab (index 0), reorder the rest
//     const allTab = tabsContainer.querySelector('[data-cat="all"]');
//     const previousOrder = order.map(o => o.category).join(',');

//     order.forEach((item, i) => {
//         const tab = tabsContainer.querySelector(`[data-cat="${item.category}"]`);
//         if (tab) {
//             tab.style.order = i + 1;
//             // Update score badge
//             let badge = tab.querySelector('.tab-score');
//             if (item.score > 0) {
//                 if (!badge) {
//                     badge = document.createElement('span');
//                     badge.className = 'tab-score';
//                     tab.appendChild(badge);
//                 }
//                 badge.textContent = item.score;
//             }
//         }
//     });
//     if (allTab) allTab.style.order = 0;
// }

// // ─── CARD TRACKING ──────────────────────────────
// function trackCard(cardId) {
//     fetch('/api/click_card', {
//         method:'POST', headers:{'Content-Type':'application/json'},
//         body: JSON.stringify({card_id: cardId})
//     });
// }

// // ─── SAVE / BOOKMARK ────────────────────────────
// function toggleSave(cardId, btnEl) {
//     fetch('/api/save_card', {
//         method:'POST', headers:{'Content-Type':'application/json'},
//         body: JSON.stringify({card_id: cardId})
//     }).then(r=>r.json()).then(d => {
//         // Update all buttons for this card
//         document.querySelectorAll(`[data-id="${cardId}"]`).forEach(b => {
//             b.classList.toggle('saved', d.saved);
//             if (b.id === 'detail-save') {
//                 const icon = b.querySelector('#save-icon');
//                 if (icon) icon.textContent = d.saved ? '♥ Saved' : '♡ Save article';
//             } else {
//                 b.textContent = d.saved ? '♥' : '♡';
//             }
//         });
//         // Update card attribute
//         const card = document.querySelector(`.card[data-id="${cardId}"]`);
//         if (card) card.dataset.saved = d.saved ? 'true' : 'false';

//         updateSavedBadge();
//         showToast(d.saved ? '♥ Article saved!' : '♡ Removed from saved', '♡');
//     });
// }

// function updateSavedBadge() {
//     const badge = document.getElementById('saved-badge');
//     if (!badge) return;
//     const count = document.querySelectorAll('.card[data-saved="true"]').length
//                   || (window.SAVED_IDS ? window.SAVED_IDS.length : 0);
//     badge.textContent = count;
//     badge.classList.toggle('show', count > 0);
// }

// // ─── SORT ────────────────────────────────────────
// function sortCards(method, btnEl) {
//     currentSort = method;
//     document.querySelectorAll('.sort-btn').forEach(b => b.classList.toggle('active', b.dataset.sort === method));

//     const grid = document.getElementById('cards-grid');
//     if (!grid) return;
//     const cards = Array.from(grid.querySelectorAll('.card'));

//     cards.sort((a, b) => {
//         if (method === 'popular') {
//             return parseInt(b.dataset.clicks || 0) - parseInt(a.dataset.clicks || 0);
//         }
//         if (method === 'saved') {
//             const as = a.dataset.saved === 'true' ? 1 : 0;
//             const bs = b.dataset.saved === 'true' ? 1 : 0;
//             if (bs !== as) return bs - as;
//             return parseInt(b.dataset.clicks || 0) - parseInt(a.dataset.clicks || 0);
//         }
//         // adaptive: category order + clicks
//         return parseInt(b.dataset.clicks || 0) - parseInt(a.dataset.clicks || 0);
//     });

//     cards.forEach(c => grid.appendChild(c));
//     showToast(`Sorted by: ${method}`, '↑↓');
// }

// // ─── VIEW MODE ───────────────────────────────────
// function setView(mode, btnEl) {
//     currentView = mode;
//     document.querySelectorAll('.view-btn').forEach(b => b.classList.remove('active'));
//     if (btnEl) btnEl.classList.add('active');
//     const grid = document.getElementById('cards-grid');
//     if (grid) {
//         grid.classList.toggle('list-view', mode === 'list');
//     }
// }

// // ─── LIVE SEARCH ─────────────────────────────────
// let searchDebounce = null;
// function liveSearch(val) {
//     clearTimeout(searchDebounce);
//     const overlay = document.getElementById('search-overlay');
//     const results = document.getElementById('search-results');
//     if (!overlay || !results) return;

//     if (!val.trim()) { overlay.classList.add('hidden'); return; }

//     overlay.classList.remove('hidden');
//     searchDebounce = setTimeout(() => {
//         const q = val.toLowerCase();
//         const hits = [];

//         if (window.ALL_CARDS) {
//             Object.entries(window.ALL_CARDS).forEach(([cat, cards]) => {
//                 cards.forEach(card => {
//                     if (
//                         card.title.toLowerCase().includes(q) ||
//                         card.subtitle.toLowerCase().includes(q) ||
//                         card.body.toLowerCase().includes(q) ||
//                         card.tag.toLowerCase().includes(q)
//                     ) {
//                         hits.push({...card, cat});
//                     }
//                 });
//             });
//         }

//         if (hits.length === 0) {
//             results.innerHTML = `<div class="search-empty">No results for "${val}"</div>`;
//             return;
//         }

//         results.innerHTML = hits.slice(0, 8).map(h => `
//             <div class="search-result-item" onclick="window.location='/card/${h.id}'; trackCard('${h.id}')">
//                 <div class="sr-dot" style="background:${h.img_color}"></div>
//                 <div class="sr-text">
//                     <div class="sr-title">${h.title}</div>
//                     <div class="sr-sub">${h.subtitle}</div>
//                 </div>
//                 <span class="sr-tag">${h.tag}</span>
//             </div>
//         `).join('');
//     }, 200);
// }

// function closeSearch(e) {
//     if (e && e.target !== document.getElementById('search-overlay')) return;
//     document.getElementById('search-overlay')?.classList.add('hidden');
//     const input = document.getElementById('search-input');
//     if (input) input.value = '';
// }

// // ─── WHY MODAL ───────────────────────────────────
// function openWhy() {
//     const overlay = document.getElementById('why-overlay');
//     if (overlay) overlay.classList.remove('hidden');
//     // Load live stats
//     fetch('/api/stats').then(r=>r.json()).then(d => {
//         const el = id => document.getElementById(id);
//         if (el('ws-total'))  el('ws-total').textContent = d.total_card_clicks;
//         if (el('ws-topcat')) el('ws-topcat').textContent = (d.top_category && d.total_category_clicks > 0) ? (CAT_LABELS[d.top_category] || d.top_category) : '—';
//         if (el('ws-saved'))  el('ws-saved').textContent = d.saved_count;
//     });
// }

// function closeWhy(e) {
//     if (e && e.target !== document.getElementById('why-overlay')) return;
//     document.getElementById('why-overlay')?.classList.add('hidden');
// }

// // ─── HERO STATS ──────────────────────────────────
// // Map raw category keys to display labels
// const CAT_LABELS = {
//     'travel':  'Travel',
//     'ai':      'AI',
//     'finance': 'Finance',
//     'health':  'Health',
//     'tech':    'Tech',
//     'science': 'Science',
//     'food':    'Food',
//     'sports':  'Sports'
// };

// function loadHeroStats() {
//     fetch('/api/stats').then(r=>r.json()).then(d => {
//         animateNum('hs-total', d.total_card_clicks);
//         animateNum('hs-saved', d.saved_count);
//         const topEl = document.getElementById('hs-topcat');
//         // Only show top category if it has at least 1 real click
//         if (topEl) {
//             const hasClicks = d.top_category && d.total_category_clicks > 0;
//             topEl.textContent = hasClicks
//                 ? (CAT_LABELS[d.top_category] || d.top_category)
//                 : '—';
//         }
//         // Also update the why modal stat if open
//         const wsTopCat = document.getElementById('ws-topcat');
//         if (wsTopCat) {
//             wsTopCat.textContent = (d.top_category && d.total_category_clicks > 0)
//                 ? (CAT_LABELS[d.top_category] || d.top_category)
//                 : '—';
//         }
//     });
// }

// function animateNum(id, target) {
//     const el = document.getElementById(id);
//     if (!el) return;
//     const start = parseInt(el.textContent) || 0;
//     if (start === target) return;
//     const dur = 600, step = 16;
//     const inc = (target - start) / (dur / step);
//     let cur = start;
//     const iv = setInterval(() => {
//         cur += inc;
//         el.textContent = Math.round(Math.min(cur, target));
//         if (Math.round(cur) >= target) { el.textContent = target; clearInterval(iv); }
//     }, step);
// }

// // ─── TOAST ───────────────────────────────────────
// function showToast(msg, icon = '⟳') {
//     const toast = document.getElementById('adapt-toast');
//     const text  = document.getElementById('toast-text');
//     const ico   = document.getElementById('toast-icon');
//     if (!toast) return;
//     if (text) text.textContent = msg;
//     if (ico)  ico.textContent  = icon;
//     toast.classList.add('show');
//     clearTimeout(toastTimer);
//     toastTimer = setTimeout(() => toast.classList.remove('show'), 3000);
// }

// function closeToast() {
//     document.getElementById('adapt-toast')?.classList.remove('show');
// }

// // ─── FOOTER CLOCK ────────────────────────────────
// function initFooterClock() {
//     const el = document.getElementById('footer-clock');
//     if (!el) return;
//     const update = () => {
//         el.textContent = new Date().toLocaleTimeString([], {hour:'2-digit', minute:'2-digit'});
//     };
//     update();
//     setInterval(update, 30000);
// }

/* ═══════════════════════════════════════════════
   Pulse — script.js
   Handles: dark mode, font, category filter,
   card save/track, search, sorting, toasts,
   why modal, hero stats
   ═══════════════════════════════════════════════ */

let toastTimer = null;
let currentView = 'grid';
let currentSort = 'adaptive';
let currentCat  = 'all';

// ─── INIT ───────────────────────────────────────
function initApp() {
    initFooterClock();
    updateSavedBadge();
    loadHeroStats();
    // Keyboard shortcut: ⌘K to focus search
    document.addEventListener('keydown', e => {
        if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
            e.preventDefault();
            document.getElementById('search-input')?.focus();
        }
        if (e.key === 'Escape') { closeSearch(); closeWhy(); }
    });
}

function initIndex() {
    currentCat = window.ACTIVE_CAT || 'all';
    filterCards(currentCat, null, false);
    updateSavedBadge();
    loadHeroStats();
    // Keep hero stats fresh — refresh every 5s so top category is always current
    setInterval(loadHeroStats, 5000);
}

// ─── DARK MODE ──────────────────────────────────
// function toggleDark() {
//     const isDark = document.documentElement.dataset.theme === 'dark';
//     const newMode = isDark ? 'off' : 'on';
//     fetch('/api/dark_mode', {
//         method: 'POST',
//         headers: {'Content-Type':'application/json'},
//         body: JSON.stringify({mode: newMode})
//     }).then(r=>r.json()).then(d => {
//         document.documentElement.dataset.theme = d.active ? 'dark' : 'light';
//         const btn = document.getElementById('dark-btn');
//         if (btn) btn.textContent = d.active ? '🌙' : '☀️';
//         showToast(d.active ? '🌙 Dark mode on — saved' : '☀️ Light mode on — saved', '◐');
//     });
// }
function toggleDark() {
    const isDark = document.documentElement.dataset.theme === 'dark';
    const newTheme = isDark ? 'light' : 'dark';
    document.documentElement.dataset.theme = newTheme;
    const btn = document.getElementById('dark-btn');
    if (btn) btn.textContent = newTheme === 'dark' ? '🌙' : '☀️';
    showToast(newTheme === 'dark' ? '🌙 Dark mode on' : '☀️ Light mode on', '◐');
}

// ─── FONT SIZE ──────────────────────────────────
function setFont(size) {
    document.documentElement.dataset.font = size;
    document.querySelectorAll('.fs-btn').forEach(b => {
        b.classList.toggle('on', b.dataset.size === size);
    });
    fetch('/api/font_size', {
        method:'POST', headers:{'Content-Type':'application/json'},
        body: JSON.stringify({size})
    });
    showToast(`Font size → ${size}`, 'Aa');
}

// ─── CATEGORY FILTER ────────────────────────────
function filterCards(cat, tabEl, notify = true) {
    currentCat = cat;

    // Update tab states
    document.querySelectorAll('.cat-tab').forEach(t => {
        t.classList.toggle('active', t.dataset.cat === cat);
    });

    // Show/hide description
    document.querySelectorAll('.cdesc').forEach(d => {
        d.classList.toggle('show', d.dataset.cat === cat);
    });

    // Filter cards
    const cards = document.querySelectorAll('.card');
    let visible = 0;
    cards.forEach(card => {
        const show = cat === 'all' || card.dataset.cat === cat;
        if (show) {
            card.classList.remove('hidden');
            visible++;
        } else {
            card.classList.add('hidden');
        }
    });

    // Update count
    const countEl = document.getElementById('cards-count');
    if (countEl) countEl.textContent = `${visible} article${visible !== 1 ? 's' : ''}`;

    // Empty state
    const empty = document.getElementById('empty-state');
    if (empty) empty.classList.toggle('hidden', visible > 0);

    // Record click and re-sort tabs
    if (cat !== 'all') {
        fetch('/api/click_category', {
            method: 'POST',
            headers: {'Content-Type':'application/json'},
            body: JSON.stringify({category: cat})
        }).then(r=>r.json()).then(data => {
            reorderTabs(data.category_order);
            loadHeroStats(); // refresh top category stat immediately after click
            if (notify) showToast(`${cat.charAt(0).toUpperCase()+cat.slice(1)} selected — score updated`, '◈');
        });
    }
}

function reorderTabs(order) {
    const tabsContainer = document.getElementById('cat-tabs');
    if (!tabsContainer) return;

    // Skip 'all' tab (index 0), reorder the rest
    const allTab = tabsContainer.querySelector('[data-cat="all"]');
    const previousOrder = order.map(o => o.category).join(',');

    order.forEach((item, i) => {
        const tab = tabsContainer.querySelector(`[data-cat="${item.category}"]`);
        if (tab) {
            tab.style.order = i + 1;
            // Update score badge
            let badge = tab.querySelector('.tab-score');
            if (item.score > 0) {
                if (!badge) {
                    badge = document.createElement('span');
                    badge.className = 'tab-score';
                    tab.appendChild(badge);
                }
                badge.textContent = item.score;
            }
        }
    });
    if (allTab) allTab.style.order = 0;
}

// ─── CARD TRACKING ──────────────────────────────
function trackCard(cardId) {
    fetch('/api/click_card', {
        method:'POST', headers:{'Content-Type':'application/json'},
        body: JSON.stringify({card_id: cardId})
    });
}

// ─── SAVE / BOOKMARK ────────────────────────────
function toggleSave(cardId, btnEl) {
    fetch('/api/save_card', {
        method:'POST', headers:{'Content-Type':'application/json'},
        body: JSON.stringify({card_id: cardId})
    }).then(r=>r.json()).then(d => {
        // Update all buttons for this card
        document.querySelectorAll(`[data-id="${cardId}"]`).forEach(b => {
            b.classList.toggle('saved', d.saved);
            if (b.id === 'detail-save') {
                const icon = b.querySelector('#save-icon');
                if (icon) icon.textContent = d.saved ? '♥ Saved' : '♡ Save article';
            } else {
                b.textContent = d.saved ? '♥' : '♡';
            }
        });
        // Update card attribute
        const card = document.querySelector(`.card[data-id="${cardId}"]`);
        if (card) card.dataset.saved = d.saved ? 'true' : 'false';

        updateSavedBadge();
        showToast(d.saved ? '♥ Article saved!' : '♡ Removed from saved', '♡');
    });
}

function updateSavedBadge() {
    const badge = document.getElementById('saved-badge');
    if (!badge) return;
    const count = document.querySelectorAll('.card[data-saved="true"]').length
                  || (window.SAVED_IDS ? window.SAVED_IDS.length : 0);
    badge.textContent = count;
    badge.classList.toggle('show', count > 0);
}

// ─── SORT ────────────────────────────────────────
function sortCards(method, btnEl) {
    currentSort = method;
    document.querySelectorAll('.sort-btn').forEach(b => b.classList.toggle('active', b.dataset.sort === method));

    const grid = document.getElementById('cards-grid');
    if (!grid) return;
    const cards = Array.from(grid.querySelectorAll('.card'));

    cards.sort((a, b) => {
        if (method === 'popular') {
            return parseInt(b.dataset.clicks || 0) - parseInt(a.dataset.clicks || 0);
        }
        if (method === 'saved') {
            const as = a.dataset.saved === 'true' ? 1 : 0;
            const bs = b.dataset.saved === 'true' ? 1 : 0;
            if (bs !== as) return bs - as;
            return parseInt(b.dataset.clicks || 0) - parseInt(a.dataset.clicks || 0);
        }
        // adaptive: category order + clicks
        return parseInt(b.dataset.clicks || 0) - parseInt(a.dataset.clicks || 0);
    });

    cards.forEach(c => grid.appendChild(c));
    showToast(`Sorted by: ${method}`, '↑↓');
}

// ─── VIEW MODE ───────────────────────────────────
function setView(mode, btnEl) {
    currentView = mode;
    document.querySelectorAll('.view-btn').forEach(b => b.classList.remove('active'));
    if (btnEl) btnEl.classList.add('active');
    const grid = document.getElementById('cards-grid');
    if (grid) {
        grid.classList.toggle('list-view', mode === 'list');
    }
}

// ─── LIVE SEARCH ─────────────────────────────────
let searchDebounce = null;
function liveSearch(val) {
    clearTimeout(searchDebounce);
    const overlay = document.getElementById('search-overlay');
    const results = document.getElementById('search-results');
    if (!overlay || !results) return;

    if (!val.trim()) { overlay.classList.add('hidden'); return; }

    overlay.classList.remove('hidden');
    searchDebounce = setTimeout(() => {
        const q = val.toLowerCase();
        const hits = [];

        if (window.ALL_CARDS) {
            Object.entries(window.ALL_CARDS).forEach(([cat, cards]) => {
                cards.forEach(card => {
                    if (
                        card.title.toLowerCase().includes(q) ||
                        card.subtitle.toLowerCase().includes(q) ||
                        card.body.toLowerCase().includes(q) ||
                        card.tag.toLowerCase().includes(q)
                    ) {
                        hits.push({...card, cat});
                    }
                });
            });
        }

        if (hits.length === 0) {
            results.innerHTML = `<div class="search-empty">No results for "${val}"</div>`;
            return;
        }

        results.innerHTML = hits.slice(0, 8).map(h => `
            <div class="search-result-item" onclick="window.location='/card/${h.id}'; trackCard('${h.id}')">
                <div class="sr-dot" style="background:${h.img_color}"></div>
                <div class="sr-text">
                    <div class="sr-title">${h.title}</div>
                    <div class="sr-sub">${h.subtitle}</div>
                </div>
                <span class="sr-tag">${h.tag}</span>
            </div>
        `).join('');
    }, 200);
}

function closeSearch(e) {
    if (e && e.target !== document.getElementById('search-overlay')) return;
    document.getElementById('search-overlay')?.classList.add('hidden');
    const input = document.getElementById('search-input');
    if (input) input.value = '';
}

// ─── WHY MODAL ───────────────────────────────────
function openWhy() {
    const overlay = document.getElementById('why-overlay');
    if (overlay) overlay.classList.remove('hidden');
    // Load live stats
    fetch('/api/stats').then(r=>r.json()).then(d => {
        const el = id => document.getElementById(id);
        if (el('ws-total'))  el('ws-total').textContent = d.total_card_clicks;
        if (el('ws-topcat')) el('ws-topcat').textContent = (d.top_category && d.total_category_clicks > 0) ? (CAT_LABELS[d.top_category] || d.top_category) : '—';
        if (el('ws-saved'))  el('ws-saved').textContent = d.saved_count;
    });
}

function closeWhy(e) {
    if (e && e.target !== document.getElementById('why-overlay')) return;
    document.getElementById('why-overlay')?.classList.add('hidden');
}

// ─── HERO STATS ──────────────────────────────────
// Map raw category keys to display labels
const CAT_LABELS = {
    'travel':  'Travel',
    'ai':      'AI',
    'finance': 'Finance',
    'health':  'Health',
    'tech':    'Tech',
    'science': 'Science',
    'food':    'Food',
    'sports':  'Sports'
};

function loadHeroStats() {
    fetch('/api/stats').then(r=>r.json()).then(d => {
        animateNum('hs-total', d.total_card_clicks);
        animateNum('hs-saved', d.saved_count);
        const topEl = document.getElementById('hs-topcat');
        // Only show top category if it has at least 1 real click
        if (topEl) {
            const hasClicks = d.top_category && d.total_category_clicks > 0;
            topEl.textContent = hasClicks
                ? (CAT_LABELS[d.top_category] || d.top_category)
                : '—';
        }
        // Also update the why modal stat if open
        const wsTopCat = document.getElementById('ws-topcat');
        if (wsTopCat) {
            wsTopCat.textContent = (d.top_category && d.total_category_clicks > 0)
                ? (CAT_LABELS[d.top_category] || d.top_category)
                : '—';
        }
    });
}

function animateNum(id, target) {
    const el = document.getElementById(id);
    if (!el) return;
    const start = parseInt(el.textContent) || 0;
    if (start === target) return;
    const dur = 600, step = 16;
    const inc = (target - start) / (dur / step);
    let cur = start;
    const iv = setInterval(() => {
        cur += inc;
        el.textContent = Math.round(Math.min(cur, target));
        if (Math.round(cur) >= target) { el.textContent = target; clearInterval(iv); }
    }, step);
}

// ─── TOAST ───────────────────────────────────────
function showToast(msg, icon = '⟳') {
    const toast = document.getElementById('adapt-toast');
    const text  = document.getElementById('toast-text');
    const ico   = document.getElementById('toast-icon');
    if (!toast) return;
    if (text) text.textContent = msg;
    if (ico)  ico.textContent  = icon;
    toast.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.remove('show'), 3000);
}

function closeToast() {
    document.getElementById('adapt-toast')?.classList.remove('show');
}

// ─── FOOTER CLOCK ────────────────────────────────
function initFooterClock() {
    const el = document.getElementById('footer-clock');
    if (!el) return;
    const update = () => {
        el.textContent = new Date().toLocaleTimeString([], {hour:'2-digit', minute:'2-digit'});
    };
    update();
    setInterval(update, 30000);
}

// ─── COLD START ──────────────────────────────────
let coldSelected = [];

function toggleColdTile(el, cat) {
    const idx = coldSelected.indexOf(cat);
    if (idx >= 0) {
        coldSelected.splice(idx, 1);
        el.classList.remove('selected');
    } else {
        coldSelected.push(cat);
        el.classList.add('selected');
    }

    // Update selected list display
    const listEl = document.getElementById('cold-selected-list');
    const btn    = document.getElementById('cold-start-btn');
    const CAT_LABELS_COLD = {
        travel:'Travel', ai:'AI', finance:'Finance',
        health:'Health', tech:'Tech', science:'Science',
        food:'Food', sports:'Sports'
    };
    if (listEl) {
        listEl.textContent = coldSelected.length
            ? coldSelected.map(c => CAT_LABELS_COLD[c] || c).join(', ')
            : 'none';
    }
    if (btn) btn.disabled = coldSelected.length === 0;
}

function submitColdStart() {
    if (!coldSelected.length) return;
    const btn = document.getElementById('cold-start-btn');
    if (btn) { btn.textContent = 'Setting up…'; btn.disabled = true; }

    fetch('/api/cold_start', {
        method: 'POST',
        headers: {'Content-Type':'application/json'},
        body: JSON.stringify({categories: coldSelected})
    }).then(r=>r.json()).then(data => {
        // Close overlay with animation then reload
        const overlay = document.getElementById('cold-start-overlay');
        if (overlay) {
            overlay.style.opacity = '0';
            overlay.style.transition = 'opacity 0.4s ease';
            setTimeout(() => window.location.reload(), 420);
        }
        showToast(`Feed personalised for: ${coldSelected.join(', ')} ✓`, '◈');
    });
}

function skipColdStart() {
    fetch('/api/cold_start', {
        method: 'POST',
        headers: {'Content-Type':'application/json'},
        body: JSON.stringify({categories: []})
    }).then(() => {
        const overlay = document.getElementById('cold-start-overlay');
        if (overlay) {
            overlay.style.opacity = '0';
            overlay.style.transition = 'opacity 0.3s ease';
            setTimeout(() => overlay.remove(), 320);
        }
    });
}