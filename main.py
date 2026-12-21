<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="theme-color" content="#030a18" />
  <title>Indian Stock Market Dashboard — IPO Pulse</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <style>
    body {
      background:
        radial-gradient(900px 420px at 85% -5%, rgba(245,185,66,0.14), transparent 60%),
        radial-gradient(700px 380px at 10% 0%, rgba(14,165,233,0.12), transparent 55%),
        linear-gradient(180deg, #040d21 0%, #020814 100%);
      color: #f1f5f9;
      min-height: 100vh;
    }
    .gold-card {
      background: linear-gradient(160deg, rgba(10,25,52,0.95) 0%, rgba(5,15,34,0.96) 100%);
      border: 1px solid rgba(245, 185, 66, 0.32);
      box-shadow: 0 10px 28px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.05);
    }
    .blue-card {
      background: linear-gradient(160deg, rgba(8,22,46,0.96) 0%, rgba(4,12,28,0.98) 100%);
      border: 1px solid rgba(56, 189, 248, 0.25);
      box-shadow: 0 10px 26px rgba(0, 0, 0, 0.45);
    }
    .gold-tab {
      background: linear-gradient(90deg, #d99a26 0%, #f5c65b 100%);
      color: #0b1220;
    }
    .marquee-wrap { overflow: hidden; white-space: nowrap; }
    .marquee-track {
      display: inline-block;
      padding-left: 100%;
      animation: marquee 42s linear infinite;
    }
    .marquee-wrap:hover .marquee-track { animation-play-state: paused; }
    .no-scrollbar::-webkit-scrollbar { display: none; }
    .no-scrollbar { -ms-overflow-style: none; scrollbar-width: none; }
    @keyframes marquee {
      0% { transform: translateX(0); }
      100% { transform: translateX(-100%); }
    }
  </style>
</head>
<body class="font-sans antialiased">

  <div id="appShell" class="pb-16">
    <header class="sticky top-0 z-30 bg-[#040d21]/95 backdrop-blur border-b border-amber-400/20">
      <div class="max-w-7xl mx-auto px-3 py-2.5 flex flex-wrap items-center justify-between gap-2">
        <div class="flex items-center gap-3 min-w-0">
          <div class="flex items-center gap-2 shrink-0">
            <div class="px-2 py-1 rounded bg-white/5 border border-white/10 text-[11px] font-black tracking-wider text-white">BSE</div>
            <div class="h-5 w-px bg-amber-400/40"></div>
            <div class="px-2 py-1 rounded bg-amber-400/10 border border-amber-400/30 text-[11px] font-black tracking-wider text-amber-300">NSE</div>
          </div>
          <div class="min-w-0">
            <h1 class="font-bold text-sm sm:text-lg text-white truncate tracking-wide">MARKET DASHBOARD</h1>
            <p id="headerSub" class="text-[10px] sm:text-xs text-amber-200/80 tracking-[0.18em] uppercase truncate">-- --- ----</p>
          </div>
        </div>
        <div class="flex items-center gap-1.5 flex-wrap">
          <span id="lastUpdatedBadge" class="px-2.5 py-1 text-[11px] rounded-lg bg-slate-900/90 text-amber-200 border border-amber-400/25 font-mono">
            Last updated: loading...
          </span>
          <span class="text-[11px] text-slate-400 hidden sm:inline mr-1">
            IST: <span id="istClock" class="text-slate-200 font-mono">--:--:--</span> · <span id="headerSession" class="font-semibold">--</span>
          </span>
          <button id="syncNowBtn" type="button" class="px-2.5 py-1 text-xs rounded-lg bg-emerald-500/15 text-emerald-200 border border-emerald-400/35 font-semibold">Sync Now</button>
          <button id="openFeedBtn" type="button" class="px-2.5 py-1 text-xs rounded-lg bg-amber-400/15 text-amber-200 border border-amber-400/35 font-semibold">Live Feed JSON</button>
        </div>
      </div>
      <div class="max-w-7xl mx-auto px-3 pb-2.5 flex gap-1.5 overflow-x-auto no-scrollbar">
        <button data-tab="overview" type="button" class="tab-btn px-3 py-1.5 text-xs rounded-lg gold-tab font-bold shrink-0">📊 MARKET OVERVIEW</button>
        <button data-tab="open" type="button" class="tab-btn px-3 py-1.5 text-xs rounded-lg bg-slate-800/90 text-slate-200 shrink-0">🟢 LIVE OPEN IPO</button>
        <button data-tab="upcoming" type="button" class="tab-btn px-3 py-1.5 text-xs rounded-lg bg-slate-800/90 text-slate-200 shrink-0">⏳ UPCOMING IPO</button>
        <button data-tab="closing" type="button" class="tab-btn px-3 py-1.5 text-xs rounded-lg bg-slate-800/90 text-slate-200 shrink-0">🔔 CLOSING / RECENT</button>
        <button data-tab="stocks" type="button" class="tab-btn px-3 py-1.5 text-xs rounded-lg bg-slate-800/90 text-slate-200 shrink-0">🛡️ STOCK</button>
      </div>
    </header>

    <main class="max-w-7xl mx-auto px-3 py-4 space-y-4">
      <section id="tab-overview" class="tab-panel space-y-4">
        <div>
          <div class="inline-flex items-center gap-1.5 px-3 py-1 rounded-t-xl gold-tab text-xs font-bold">
            <span>📈</span> <span id="snapshotLabel">SNAPSHOT</span>
          </div>
          <div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-2.5 pt-2">
            <div class="gold-card rounded-2xl p-3.5">
              <div class="text-xs text-slate-300 font-medium">Nifty 50</div>
              <div id="idx-nifty" class="text-lg sm:text-xl font-bold font-mono mt-1 text-white">—</div>
              <div id="idx-nifty-chg" class="text-xs font-mono text-slate-400 mt-0.5">—</div>
            </div>
            <div class="gold-card rounded-2xl p-3.5">
              <div class="text-xs text-slate-300 font-medium">Sensex</div>
              <div id="idx-sensex" class="text-lg sm:text-xl font-bold font-mono mt-1 text-white">—</div>
              <div id="idx-sensex-chg" class="text-xs font-mono text-slate-400 mt-0.5">—</div>
            </div>
            <div class="gold-card rounded-2xl p-3.5">
              <div class="text-xs text-slate-300 font-medium">Trent (NSE)</div>
              <div id="idx-trent" class="text-lg sm:text-xl font-bold font-mono mt-1 text-white">—</div>
              <div id="idx-trent-chg" class="text-xs font-mono text-slate-400 mt-0.5">—</div>
            </div>
            <div class="gold-card rounded-2xl p-3.5">
              <div class="text-xs text-slate-300 font-medium">OPEN IPO</div>
              <div id="openIpoCount" class="text-lg sm:text-xl font-bold font-mono mt-1 text-emerald-300">0</div>
              <div class="text-xs text-slate-400 mt-0.5">MAIN + SME</div>
            </div>
            <div class="gold-card rounded-2xl p-3.5 col-span-2 md:col-span-1 flex flex-col justify-between">
              <div class="flex items-center gap-1.5 text-xs text-amber-200 font-medium"><span>🕒</span> NSE/BSE</div>
              <div class="mt-1.5">
                <span id="marketBadge" class="inline-block w-full text-center py-1 rounded-lg bg-slate-700/40 border border-slate-500/40 text-slate-200 font-black text-xs tracking-wider">CHECKING...</span>
              </div>
              <div id="marketDateLabel" class="text-[11px] text-slate-300 mt-1.5 text-center">Mon–Fri · 09:15–15:30 IST</div>
            </div>
          </div>
        </div>

        <div class="blue-card rounded-2xl p-4 space-y-3">
          <div class="flex items-center justify-between flex-wrap gap-2">
            <h2 class="text-sm sm:text-base font-bold text-white flex items-center gap-2"><span class="text-amber-300">💼</span> LIVE IPO GMP & SNAPSHOT</h2>
            <button id="goOpenTabBtn" type="button" class="text-[11px] px-2.5 py-1 rounded-full border border-slate-600 text-slate-200 hover:border-amber-400">OPEN IPO →</button>
          </div>
          <div class="overflow-x-auto">
            <table class="w-full text-left text-xs min-w-[780px]">
              <thead class="text-slate-400 border-b border-slate-800">
                <tr>
                  <th class="py-2 pr-2 font-semibold">Company</th>
                  <th class="py-2 px-2 font-semibold">Price Band</th>
                  <th class="py-2 px-2 font-semibold">GMP</th>
                  <th class="py-2 px-2 font-semibold">Est. Listing</th>
                  <th class="py-2 px-2 font-semibold">Last Apply</th>
                  <th class="py-2 px-2 font-semibold text-center">Overall</th>
                  <th class="py-2 pl-2 font-semibold text-right">Listing</th>
                </tr>
              </thead>
              <tbody id="ipoTrackerBody" class="divide-y divide-slate-800/70"></tbody>
            </table>
          </div>
        </div>

        <div class="grid lg:grid-cols-12 gap-4">
          <div class="lg:col-span-6 blue-card rounded-2xl p-4 space-y-3">
            <div class="flex items-center justify-between gap-2">
              <h2 class="text-sm sm:text-base font-bold text-white flex items-center gap-1.5"><span class="text-amber-300">★</span> TOP 5 STOCKS</h2>
              <button id="goStocksTabBtn" type="button" class="text-[11px] px-2.5 py-1 rounded-full border border-slate-600 text-slate-200 hover:border-amber-400">SEARCH / ALL →</button>
            </div>
            <div class="relative">
              <form id="overviewSearchForm" class="flex gap-1.5">
                <input id="overviewSearchInput" type="text" placeholder="Type any name (e.g. NCL, HDFC, TATA)..." autocomplete="off" class="flex-1 px-3 py-1.5 rounded-xl bg-slate-950/90 border border-slate-700 text-xs text-slate-100 uppercase outline-none focus:border-amber-400" />
                <button type="submit" class="px-3 py-1.5 rounded-xl gold-tab text-xs font-bold shrink-0">Search</button>
              </form>
              <div id="overviewSuggestBox" class="hidden absolute left-0 right-0 mt-1 z-30 rounded-xl bg-slate-950 border border-amber-400/40 shadow-2xl max-h-64 overflow-y-auto divide-y divide-slate-800"></div>
            </div>
            <div class="overflow-x-auto">
              <table class="w-full text-left text-xs">
                <thead class="text-slate-400 border-b border-slate-800">
                  <tr>
                    <th class="py-2 pr-2">Symbol</th>
                    <th class="py-2 px-2 text-right">Price (₹)</th>
                    <th class="py-2 px-2 text-right">Chg %</th>
                    <th class="py-2 pl-2 text-right">Overall</th>
                  </tr>
                </thead>
                <tbody id="watchlistBody" class="divide-y divide-slate-800/70"></tbody>
              </table>
            </div>
          </div>

          <div class="lg:col-span-6 gold-card rounded-2xl p-4 flex flex-col justify-between gap-3">
            <div class="space-y-2.5">
              <h2 class="text-sm sm:text-base font-bold text-amber-300 flex items-center gap-1.5"><span>⚡</span> NOTES</h2>
              <ul id="updatesList" class="space-y-2 text-xs text-slate-200 leading-relaxed">
                <li class="flex gap-2"><span class="text-amber-400">•</span> <strong>IPO GMP Source:</strong> Live sync via Render backend (`/ipos` · InvestorGain).</li>
                <li class="flex gap-2"><span class="text-amber-400">•</span> <strong>Disclaimer:</strong> GMP is unofficial sentiment, not endorsed by SEBI.</li>
              </ul>
            </div>
          </div>
        </div>
      </section>

      <section id="tab-open" class="tab-panel hidden space-y-3"></section>
      <section id="tab-upcoming" class="tab-panel hidden space-y-3"></section>
      <section id="tab-closing" class="tab-panel hidden space-y-3"></section>
      <section id="tab-stocks" class="tab-panel hidden space-y-3"></section>
    </main>

    <footer class="fixed bottom-0 inset-x-0 z-40 bg-[#040d21]/98 border-t-2 border-amber-400/60 backdrop-blur">
      <div class="max-w-7xl mx-auto px-3 py-2 flex items-center gap-2.5">
        <span class="shrink-0 inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded bg-rose-500 text-white text-[10px] font-black tracking-wider uppercase">● LIVE</span>
        <div class="marquee-wrap flex-1 text-xs text-amber-100 font-medium">
          <div id="liveTickerText" class="marquee-track">Syncing live IPO GMP & NSE/BSE prices from Render API...</div>
        </div>
      </div>
    </footer>
  </div>

  <!-- Live Feed JSON Modal -->
  <div id="feedModal" class="fixed inset-0 z-50 hidden bg-black/75 p-3 items-center justify-center">
    <div class="gold-card rounded-2xl max-w-xl w-full p-4 space-y-3 max-h-[90vh] overflow-y-auto">
      <div class="flex items-start justify-between gap-2">
        <div>
          <h2 class="text-base font-bold text-white">LIVE FEED JSON</h2>
          <p id="syncStatusText" class="text-xs text-slate-400">https://market-api-ipt5.onrender.com/feed</p>
        </div>
        <button id="closeFeedBtn" type="button" class="px-2.5 py-1 rounded-lg bg-slate-800 text-xs">Close</button>
      </div>
      <div class="space-y-1.5">
        <label class="text-xs text-amber-200">JSON Endpoint URL</label>
        <input id="feedUrlInput" type="url" placeholder="https://market-api-ipt5.onrender.com/feed" class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-700 text-xs text-slate-100" />
      </div>
      <div class="space-y-1.5">
        <label class="text-xs text-amber-200">JSON Snapshot</label>
        <textarea id="feedJsonInput" rows="8" class="w-full px-3 py-2 rounded-xl bg-slate-950 border border-slate-700 text-xs font-mono text-slate-100"></textarea>
      </div>
      <div class="flex gap-2 flex-wrap">
        <button id="applyFeedBtn" type="button" class="px-4 py-2 rounded-xl gold-tab text-xs font-bold">Apply Feed</button>
        <button id="fetchFeedBtn" type="button" class="px-4 py-2 rounded-xl bg-sky-500 text-slate-950 text-xs font-bold">Fetch URL</button>
        <button id="clearFeedBtn" type="button" class="px-4 py-2 rounded-xl bg-rose-500/20 text-rose-300 border border-rose-500/30 text-xs font-semibold">Reset Default</button>
      </div>
    </div>
  </div>

  <!-- Detailed Modal -->
  <div id="modal" class="fixed inset-0 z-50 hidden bg-black/80 p-3 items-center justify-center">
    <div class="gold-card rounded-2xl max-w-xl w-full p-4 space-y-3 max-h-[90vh] overflow-y-auto">
      <div class="flex items-start justify-between gap-2">
        <div>
          <h2 id="mTitle" class="text-lg font-bold text-white flex items-center gap-2 flex-wrap"></h2>
          <p id="mSub" class="text-xs text-amber-200/80"></p>
        </div>
        <button id="closeModalBtn" type="button" class="px-2.5 py-1 rounded-lg bg-slate-800 text-xs text-slate-200">Close</button>
      </div>
      <div id="mOverallBanner" class="rounded-2xl border p-3.5 flex items-center justify-between gap-3">
        <div>
          <div class="text-[10px] uppercase tracking-widest opacity-80 font-bold">OVERALL</div>
          <div id="mOverallLabel" class="text-lg sm:text-xl font-black tracking-wide">WAIT</div>
          <div id="mOverallSub" class="text-xs opacity-90 mt-0.5"></div>
        </div>
        <span id="mOverallPill" class="px-3 py-1.5 rounded-xl text-xs font-black border shrink-0">WAIT</span>
      </div>
      <div id="mVerdict" class="text-xs sm:text-sm bg-slate-950/90 border border-amber-400/30 rounded-xl p-3 text-slate-100"></div>
      <div class="grid sm:grid-cols-2 gap-3">
        <div class="rounded-xl bg-emerald-950/40 border border-emerald-500/30 p-3 space-y-1.5">
          <h3 id="mProsTitle" class="text-xs font-bold text-emerald-300">✅ PROS</h3>
          <ul id="mProsList" class="text-xs text-slate-200 space-y-1 list-disc list-inside leading-relaxed"></ul>
        </div>
        <div class="rounded-xl bg-rose-950/40 border border-rose-500/30 p-3 space-y-1.5">
          <h3 id="mConsTitle" class="text-xs font-bold text-rose-300">⚠️ RISKS</h3>
          <ul id="mConsList" class="text-xs text-slate-200 space-y-1 list-disc list-inside leading-relaxed"></ul>
        </div>
      </div>
      <div id="mPoints" class="text-xs text-slate-300 bg-slate-950/70 border border-slate-800 rounded-xl p-3 space-y-1"></div>
    </div>
  </div>

  <script>
    const FEED_KEY = "ipo_pulse_feed_v36";
    const API_BASE = "https://market-api-ipt5.onrender.com";
    const AUTO_FEED_URL = `${API_BASE}/feed`;
    const FALLBACK_FEED_URL = "./market-feed.json";
    let searchTimer = null;

    const DEFAULT_FEED = {
      asOf: "Syncing...",
      indices: { nifty: null, niftyChg: null, niftyPct: null, sensex: null, sensexChg: null, sensexPct: null, trent: null, trentChg: null, trentPct: null },
      stocks: [],
      ipos: []
    };

    const STATE = {
      activeTab: 'overview',
      feed: JSON.parse(JSON.stringify(DEFAULT_FEED)),
      ipos: [],
      searchedStocks: []
    };

    function fmtNum(v, dec = 2) {
      if (v === null || v === undefined || Number.isNaN(Number(v))) return '—';
      return Number(v).toLocaleString('en-IN', { minimumFractionDigits: dec, maximumFractionDigits: dec });
    }

    function fmtChg(chg, pct) {
      if (chg === null || chg === undefined || Number.isNaN(Number(chg))) return '—';
      const n = Number(chg);
      const p = pct === null || pct === undefined || Number.isNaN(Number(pct)) ? '' : ` (${n >= 0 ? '+' : ''}${Number(pct).toFixed(2)}%)`;
      return `${n >= 0 ? '▲ +' : '▼ '}${fmtNum(n)}${p}`;
    }

    function handleLiveSuggest(inputId, boxId) {
      const input = document.getElementById(inputId);
      const box = document.getElementById(boxId);
      if (!input || !box) return;
      const q = input.value.trim();
      clearTimeout(searchTimer);
      if (!q) { box.classList.add('hidden'); box.innerHTML = ''; return; }
      box.innerHTML = `<div class="px-3 py-2 text-xs text-slate-400">Searching NSE for "${q.toUpperCase()}"...</div>`;
      box.classList.remove('hidden');

      searchTimer = setTimeout(async () => {
        try {
          const res = await fetch(`${API_BASE}/search?q=${encodeURIComponent(q)}`, { cache: 'no-store' });
          if (!res.ok) throw new Error('search failed');
          const data = await res.json();
          const list = Array.isArray(data.results) ? data.results : [];
          if (!list.length) { box.innerHTML = `<div class="px-3 py-2 text-xs text-slate-400">No NSE match found for "${q.toUpperCase()}"</div>`; return; }
          box.innerHTML = list.map(m => `
            <button type="button" data-sym="${m.symbol}" class="suggest-item w-full text-left px-3 py-2 hover:bg-slate-800/80 flex items-center justify-between gap-2 text-xs">
              <div class="truncate"><span class="font-bold text-amber-200">${m.symbol}</span><span class="text-slate-300 ml-1.5">${m.name}</span></div>
              <span class="text-[10px] text-sky-300 font-mono shrink-0">LIVE</span>
            </button>
          `).join('');
          box.querySelectorAll('.suggest-item').forEach(btn => {
            btn.addEventListener('click', () => {
              input.value = btn.dataset.sym;
              box.classList.add('hidden');
              searchAndOpenStock(btn.dataset.sym);
            });
          });
        } catch (_) {
          box.innerHTML = `<div class="px-3 py-2 text-xs text-rose-300">Search API waking up — retry in 5 sec</div>`;
        }
      }, 250);
    }

    async function searchAndOpenStock(rawQuery) {
      const clean = String(rawQuery || '').trim().toUpperCase().replace(/\.NS$/i, '');
      if (!clean) return;
      const badge = document.getElementById('lastUpdatedBadge');
      const prevText = badge ? badge.textContent : '';
      if (badge) badge.textContent = `Fetching ${clean}...`;
      try {
        const res = await fetch(`${API_BASE}/stock?symbol=${encodeURIComponent(clean)}`, { cache: 'no-store' });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const item = await res.json();
        if (item && item.symbol) {
          item.id = item.id || clean.toLowerCase();
          STATE.searchedStocks = [item, ...STATE.searchedStocks.filter(s => s.symbol !== item.symbol)];
          renderTabContent();
          openStockModal(item.id, item);
        }
      } catch (_) {
        alert(`Could not fetch live data for ${clean}. Please retry shortly.`);
      } finally {
        if (badge && badge.textContent === `Fetching ${clean}...`) badge.textContent = prevText;
      }
    }

    function updateLastUpdatedBadge(asOfText) {
      const badge = document.getElementById('lastUpdatedBadge');
      const snap = document.getElementById('snapshotLabel');
      const label = asOfText || 'Unknown';
      if (badge) badge.textContent = `Last updated: ${label}`;
      if (snap) snap.textContent = `SNAPSHOT (${label.toUpperCase()})`;
    }

    function getOverallDecision(signal, isIpo = false) {
      const s = String(signal || '').toUpperCase();
      if (s === 'APPLY' || s === 'BUY') return { label: isIpo ? 'APPLY' : 'BUY', pill: s, sub: isIpo ? 'Cutoff check' : 'Check levels & risk', cls: 'bg-emerald-500/15 border-emerald-400/50 text-emerald-200', pillCls: 'bg-emerald-500/25 border-emerald-400/60 text-emerald-200' };
      if (s === "DON'T BUY" || s === "DON'T APPLY" || s === 'AVOID' || s === 'SELL') return { label: isIpo ? "DON'T APPLY" : "DON'T BUY", pill: s, sub: 'Wait for confirmation', cls: 'bg-rose-500/15 border-rose-400/50 text-rose-200', pillCls: 'bg-rose-500/25 border-rose-400/60 text-rose-200' };
      return { label: isIpo ? "WAIT" : 'WAIT', pill: 'WAIT', sub: 'Pending triggers', cls: 'bg-amber-500/15 border-amber-400/50 text-amber-200', pillCls: 'bg-amber-500/25 border-amber-400/60 text-amber-200' };
    }

    function applyOverallBanner(signal, isIpo = false) {
      const d = getOverallDecision(signal, isIpo);
      const banner = document.getElementById('mOverallBanner'), label = document.getElementById('mOverallLabel'), sub = document.getElementById('mOverallSub'), pill = document.getElementById('mOverallPill');
      if (banner) banner.className = `rounded-2xl border p-3.5 flex items-center justify-between gap-3 ${d.cls}`;
      if (label) label.textContent = d.label;
      if (sub) sub.textContent = d.sub;
      if (pill) { pill.className = `px-3 py-1.5 rounded-xl text-xs font-black border shrink-0 ${d.pillCls}`; pill.textContent = d.pill; }
    }

    function renderTabContent() {
      const feed = STATE.feed || DEFAULT_FEED;
      const top5 = (Array.isArray(feed.stocks) ? feed.stocks : []).slice(0, 5);
      const combinedCards = [...STATE.searchedStocks, ...top5].filter((item, idx, arr) => arr.findIndex(x => (x.symbol || x.id) === (item.symbol || item.id)) === idx);

      const renderIpoCards = (list, emptyText) => {
        if (!list.length) return `<div class="blue-card rounded-2xl p-4 text-xs text-slate-400">${emptyText}</div>`;
        return `<div class="grid md:grid-cols-2 gap-3">` + list.map(ipo => {
          const sigCls = ipo.signal === 'APPLY' ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/40' : ipo.signal === "DON'T APPLY" ? 'bg-rose-500/20 text-rose-300 border-rose-500/40' : 'bg-amber-500/20 text-amber-200 border-amber-500/40';
          return `<div data-ipo="${ipo.id}" class="ipo-card blue-card rounded-2xl p-4 space-y-2 cursor-pointer hover:border-amber-400/50"><div class="flex items-start justify-between gap-2"><div><h3 class="text-sm font-bold text-white">${ipo.name} <span class="text-[10px] text-slate-400">${ipo.type}</span></h3><p class="text-xs text-amber-200/90 font-mono">${ipo.priceBand} · ${ipo.issueSize}</p></div><span class="px-2 py-0.5 rounded-full border text-[10px] font-bold ${sigCls}">${ipo.signal}</span></div><div class="text-xs text-slate-300 grid grid-cols-2 gap-1.5 pt-1"><div class="rounded-lg bg-slate-950/60 border border-slate-800 px-2.5 py-1.5"><div class="text-[10px] text-slate-400 uppercase">GMP</div><div class="text-amber-200 font-semibold">${ipo.gmp || '—'}</div></div><div class="rounded-lg bg-slate-950/60 border border-slate-800 px-2.5 py-1.5"><div class="text-[10px] text-slate-400 uppercase">EST. LISTING</div><div class="text-sky-200 font-semibold">${ipo.estListing || ipo.sub || '—'}</div></div></div></div>`;
        }).join('') + `</div>`;
      };

      const openEl = document.getElementById('tab-open');
      if (openEl) openEl.innerHTML = `<div class="gold-card rounded-2xl p-3 text-xs font-bold text-amber-200">🟢 LIVE OPEN IPO</div>` + renderIpoCards(STATE.ipos.filter(i => i.status === 'OPEN'), 'No open IPO right now.');
      const upEl = document.getElementById('tab-upcoming');
      if (upEl) upEl.innerHTML = `<div class="gold-card rounded-2xl p-3 text-xs font-bold text-amber-200">⏳ UPCOMING IPO</div>` + renderIpoCards(STATE.ipos.filter(i => i.status === 'UPCOMING'), 'No upcoming IPO right now.');
      const closeEl = document.getElementById('tab-closing');
      if (closeEl) closeEl.innerHTML = `<div class="gold-card rounded-2xl p-3 text-xs font-bold text-amber-200">🔔 CLOSING / RECENT</div>` + renderIpoCards(STATE.ipos.filter(i => i.status === 'CLOSING' || i.status === 'RECENT'), 'No closing/recent IPO.');

      const stockEl = document.getElementById('tab-stocks');
      if (stockEl) {
        stockEl.innerHTML = `
          <div class="gold-card rounded-2xl p-3 flex flex-wrap items-center justify-between gap-2">
            <span class="text-xs font-bold text-amber-200">🛡️ TOP 5 + SEARCHED STOCKS</span>
            <div class="relative w-full sm:w-80">
              <form id="stockTabSearchForm" class="flex gap-1.5">
                <input id="stockTabSearchInput" type="text" placeholder="Type NCL, HDFC, TATA..." autocomplete="off" class="flex-1 px-3 py-1.5 rounded-xl bg-slate-950/90 border border-slate-700 text-xs text-slate-100 uppercase outline-none focus:border-amber-400" />
                <button type="submit" class="px-3 py-1.5 rounded-xl gold-tab text-xs font-bold shrink-0">Analyze</button>
              </form>
              <div id="stockTabSuggestBox" class="hidden absolute left-0 right-0 mt-1 z-30 rounded-xl bg-slate-950 border border-amber-400/40 shadow-2xl max-h-64 overflow-y-auto divide-y divide-slate-800"></div>
            </div>
          </div>
          <div class="grid sm:grid-cols-2 lg:grid-cols-3 gap-3">` + combinedCards.map(s => {
            const chgNum = Number(s.chg ?? 0);
            const chgCls = chgNum >= 0 ? 'text-emerald-400' : 'text-rose-400';
            const sigCls = s.signal === 'BUY' ? 'text-emerald-300' : s.signal === 'WAIT' ? 'text-amber-300' : 'text-rose-300';
            return `<div data-stock="${s.id || s.symbol}" class="stock-card blue-card rounded-2xl p-4 space-y-1.5 cursor-pointer hover:border-amber-400/50"><div class="flex items-center justify-between"><span class="text-sm font-bold text-white">${s.name || s.symbol}</span><span class="text-xs font-bold ${sigCls}">${s.signal || '—'}</span></div><div class="text-lg font-mono font-bold text-white">${s.price != null ? '₹' + fmtNum(s.price) : 'Pending'}</div><div class="text-xs font-mono ${chgCls}">${chgNum >= 0 ? '+' : ''}${chgNum.toFixed(2)}% · ${s.asOf || feed.asOf}</div><p class="text-xs text-slate-300">${s.note || ''}</p></div>`;
          }).join('') + `</div>`;

        document.getElementById('stockTabSearchInput')?.addEventListener('input', () => handleLiveSuggest('stockTabSearchInput', 'stockTabSuggestBox'));
        document.getElementById('stockTabSearchForm')?.addEventListener('submit', (e) => {
          e.preventDefault();
          document.getElementById('stockTabSuggestBox')?.classList.add('hidden');
          searchAndOpenStock(document.getElementById('stockTabSearchInput')?.value);
        });
      }

      document.querySelectorAll('.ipo-card').forEach(el => el.addEventListener('click', () => openIpoModal(el.dataset.ipo)));
      document.querySelectorAll('.stock-card').forEach(el => el.addEventListener('click', () => openStockModal(el.dataset.stock, combinedCards.find(x => (x.id || x.symbol) === el.dataset.stock))));
    }

    function applyFeedToUI() {
      const feed = STATE.feed || DEFAULT_FEED;
      const idx = feed.indices || {};
      updateLastUpdatedBadge(feed.asOf);
      const setTxt = (id, t) => { const el = document.getElementById(id); if (el) el.textContent = t; };
      setTxt('idx-nifty', fmtNum(idx.nifty));
      setTxt('idx-sensex', fmtNum(idx.sensex));
      setTxt('idx-trent', fmtNum(idx.trent));
      setTxt('openIpoCount', String(STATE.ipos.filter(i => i.status === 'OPEN').length));

      const setChg = (id, chg, pct) => {
        const el = document.getElementById(id);
        if (!el) return;
        el.textContent = fmtChg(chg, pct);
        el.className = `text-xs font-mono mt-0.5 ${(chg ?? 0) >= 0 ? 'text-emerald-400' : 'text-rose-400'}`;
      };
      setChg('idx-nifty-chg', idx.niftyChg, idx.niftyPct);
      setChg('idx-sensex-chg', idx.sensexChg, idx.sensexPct);
      setChg('idx-trent-chg', idx.trentChg, idx.trentPct);

      const ipoBody = document.getElementById('ipoTrackerBody');
      if (ipoBody) {
        if (!STATE.ipos.length) {
          ipoBody.innerHTML = `<tr><td colspan="7" class="py-4 text-center text-slate-400">Syncing live IPO GMP...</td></tr>`;
        } else {
          ipoBody.innerHTML = STATE.ipos.map(ipo => {
            const sigCls = ipo.signal === 'APPLY' ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/40' : ipo.signal === "DON'T APPLY" ? 'bg-rose-500/20 text-rose-300 border-rose-500/40' : 'bg-amber-500/20 text-amber-200 border-amber-500/40';
            return `<tr data-ipo="${ipo.id}" class="ipo-row cursor-pointer hover:bg-slate-800/40"><td class="py-2.5 pr-2 font-semibold text-white">${ipo.name} <span class="text-[10px] text-slate-400">${ipo.type}</span></td><td class="py-2.5 px-2 font-mono">${ipo.priceBand}</td><td class="py-2.5 px-2 text-amber-200 font-semibold">${ipo.gmp || '—'}</td><td class="py-2.5 px-2 text-sky-200 font-mono">${ipo.estListing || '—'}</td><td class="py-2.5 px-2 text-slate-300">${ipo.lastApply || '—'}</td><td class="py-2.5 px-2 text-center"><span class="px-2 py-0.5 rounded-full border text-[10px] font-bold ${sigCls}">${ipo.signal}</span></td><td class="py-2.5 pl-2 text-right text-slate-300">${ipo.listing || '—'}</td></tr>`;
          }).join('');
          ipoBody.querySelectorAll('.ipo-row').forEach(r => r.addEventListener('click', () => openIpoModal(r.dataset.ipo)));
        }
      }

      const top5 = (Array.isArray(feed.stocks) ? feed.stocks : []).slice(0, 5);
      const watchBody = document.getElementById('watchlistBody');
      if (watchBody) {
        watchBody.innerHTML = top5.map(s => {
          const chgNum = Number(s.chg ?? 0);
          const chgCls = chgNum >= 0 ? 'text-emerald-400' : 'text-rose-400';
          const sigCls = s.signal === 'BUY' ? 'text-emerald-300' : s.signal === 'WAIT' ? 'text-amber-300' : 'text-rose-300';
          return `<tr data-stock="${s.id}" class="stock-row cursor-pointer hover:bg-slate-800/40"><td class="py-2 pr-2 font-semibold text-white">${s.name}</td><td class="py-2 px-2 text-right font-mono">${s.price != null ? '₹' + fmtNum(s.price) : 'Pending'}</td><td class="py-2 px-2 text-right font-mono ${chgCls}">${chgNum >= 0 ? '+' : ''}${chgNum.toFixed(2)}%</td><td class="py-2 pl-2 text-right font-bold ${sigCls}">${s.signal || '—'}</td></tr>`;
        }).join('');
        watchBody.querySelectorAll('.stock-row').forEach(r => r.addEventListener('click', () => openStockModal(r.dataset.stock)));
      }

      const tickerIpos = STATE.ipos.slice(0, 4).map(i => `${i.name}: GMP ${i.gmp || '—'}`).join(' · ');
      setTxt('liveTickerText', tickerIpos || `Nifty 50: ${fmtNum(idx.nifty)} · Sensex: ${fmtNum(idx.sensex)}`);
      renderTabContent();
    }

    async function autoSyncFeed() {
      for (const baseUrl of [AUTO_FEED_URL, FALLBACK_FEED_URL]) {
        try {
          const res = await fetch(`${baseUrl}?t=${Date.now()}`, { cache: 'no-store' });
          if (!res.ok) throw new Error(`HTTP ${res.status}`);
          const data = await res.json();
          STATE.feed = { ...DEFAULT_FEED, ...data, indices: { ...DEFAULT_FEED.indices, ...(data.indices || {}) } };
          if (Array.isArray(data.ipos) && data.ipos.length) STATE.ipos = data.ipos;
          try { localStorage.setItem(FEED_KEY, JSON.stringify({ feed: STATE.feed, ipos: STATE.ipos })); } catch (_) {}
          applyFeedToUI();
          return;
        } catch (_) {}
      }
      updateLastUpdatedBadge(STATE.feed?.asOf || 'cached');
    }

    function switchTab(tab) {
      STATE.activeTab = tab;
      renderTabContent();
      document.querySelectorAll('.tab-panel').forEach(p => p.classList.add('hidden'));
      document.getElementById(`tab-${tab}`)?.classList.remove('hidden');
      document.querySelectorAll('.tab-btn').forEach(b => {
        b.className = b.dataset.tab === tab ? 'tab-btn px-3 py-1.5 text-xs rounded-lg gold-tab font-bold shrink-0' : 'tab-btn px-3 py-1.5 text-xs rounded-lg bg-slate-800/90 text-slate-200 shrink-0';
      });
    }

    function openFeedModal() {
      document.getElementById('feedUrlInput').value = AUTO_FEED_URL;
      document.getElementById('feedJsonInput').value = JSON.stringify({ ...STATE.feed, ipos: STATE.ipos }, null, 2);
      const m = document.getElementById('feedModal'); m.classList.remove('hidden'); m.classList.add('flex');
    }
    function closeFeedModal() { const m = document.getElementById('feedModal'); m.classList.add('hidden'); m.classList.remove('flex'); }
    function applyJsonFeed() {
      try {
        const parsed = JSON.parse(document.getElementById('feedJsonInput').value);
        STATE.feed = { ...DEFAULT_FEED, ...parsed, indices: { ...DEFAULT_FEED.indices, ...(parsed.indices || {}) } };
        if (Array.isArray(parsed.ipos)) STATE.ipos = parsed.ipos;
        applyFeedToUI(); closeFeedModal();
      } catch { alert('Invalid JSON'); }
    }
    async function fetchUrlFeed() {
      const url = document.getElementById('feedUrlInput').value.trim() || AUTO_FEED_URL;
      const data = await (await fetch(`${url}?t=${Date.now()}`, { cache: 'no-store' })).json();
      document.getElementById('feedJsonInput').value = JSON.stringify(data, null, 2);
      STATE.feed = { ...DEFAULT_FEED, ...data, indices: { ...DEFAULT_FEED.indices, ...(data.indices || {}) } };
      if (Array.isArray(data.ipos)) STATE.ipos = data.ipos;
      applyFeedToUI();
    }
    function clearFeed() {
      try { localStorage.removeItem(FEED_KEY); } catch (_) {}
      STATE.feed = JSON.parse(JSON.stringify(DEFAULT_FEED)); STATE.ipos = []; STATE.searchedStocks = [];
      applyFeedToUI(); autoSyncFeed(); closeFeedModal();
    }
    function renderListItems(elId, items, fallback) {
      const el = document.getElementById(elId);
      if (el) el.innerHTML = (Array.isArray(items) && items.length ? items : [fallback]).map(t => `<li>${t}</li>`).join('');
    }
    function openIpoModal(id) {
      const ipo = STATE.ipos.find(x => x.id === id);
      if (!ipo) return;
      document.getElementById('mTitle').textContent = `${ipo.name} (${ipo.type})`;
      document.getElementById('mSub').textContent = `${ipo.priceBand} · ${ipo.issueSize} · Listing ${ipo.listing || '—'}`;
      applyOverallBanner(ipo.signal, true);
      document.getElementById('mVerdict').innerHTML = `<strong>Snapshot:</strong> ${ipo.reason || ''}`;
      renderListItems('mProsList', ipo.pros, ipo.financials || 'Verify RHP.');
      renderListItems('mConsList', ipo.cons, ipo.risk || 'GMP is unofficial.');
      document.getElementById('mPoints').innerHTML = `<div><strong>GMP:</strong> ${ipo.gmp || '—'} · <strong>Est. Listing:</strong> ${ipo.estListing || '—'}</div><div><strong>Dates:</strong> ${ipo.dates || '—'}</div>`;
      const m = document.getElementById('modal'); m.classList.remove('hidden'); m.classList.add('flex');
    }
    function openStockModal(id, overrideObj = null) {
      const s = overrideObj || [...STATE.searchedStocks, ...(STATE.feed.stocks || [])].find(x => (x.id || x.symbol) === id);
      if (!s) return;
      document.getElementById('mTitle').textContent = `${s.name || s.symbol}`;
      document.getElementById('mSub').textContent = `${s.symbol || ''} · ${s.asOf || STATE.feed.asOf}`;
      applyOverallBanner(s.signal, false);
      document.getElementById('mVerdict').innerHTML = `<strong>Snapshot:</strong> ${s.price != null ? '₹' + fmtNum(s.price) : 'LTP Pending'} (${Number(s.chg ?? 0) >= 0 ? '+' : ''}${Number(s.chg ?? 0).toFixed(2)}%) — ${s.note || ''}`;
      renderListItems('mProsList', s.pros, 'Check fundamentals and support.');
      renderListItems('mConsList', s.cons, 'Check volatility and valuation.');
      document.getElementById('mPoints').innerHTML = `<div><strong>Note:</strong> Verify live broker RSI, EMA 20/50, and volume before entry.</div>`;
      const m = document.getElementById('modal'); m.classList.remove('hidden'); m.classList.add('flex');
    }
    function closeModal() { const m = document.getElementById('modal'); m.classList.add('hidden'); m.classList.remove('flex'); }

    function tickClock() {
      const ist = new Date(new Date().toLocaleString('en-US', { timeZone: 'Asia/Kolkata' }));
      const hh = String(ist.getHours()).padStart(2, '0'), mm = String(ist.getMinutes()).padStart(2, '0'), ss = String(ist.getSeconds()).padStart(2, '0');
      const clockEl = document.getElementById('istClock');
      if (clockEl) clockEl.textContent = `${hh}:${mm}:${ss}`;
      const day = ist.getDay(), mins = ist.getHours() * 60 + ist.getMinutes();
      const isOpen = day >= 1 && day <= 5 && mins >= 555 && mins <= 930;
      const badge = document.getElementById('marketBadge'), headerSess = document.getElementById('headerSession'), dateLbl = document.getElementById('marketDateLabel'), headerSub = document.getElementById('headerSub');
      if (headerSub) headerSub.textContent = ist.toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' }).toUpperCase();
      if (isOpen) {
        if (badge) { badge.textContent = 'LIVE / OPEN'; badge.className = 'inline-block w-full text-center py-1 rounded-lg bg-emerald-500/20 border border-emerald-500/40 text-emerald-300 font-black text-xs tracking-wider'; }
        if (headerSess) { headerSess.textContent = 'OPEN'; headerSess.className = 'font-semibold text-emerald-400'; }
        if (dateLbl) dateLbl.textContent = 'Mon–Fri · 09:15–15:30 IST';
      } else {
        if (badge) { badge.textContent = 'CLOSED'; badge.className = 'inline-block w-full text-center py-1 rounded-lg bg-rose-500/20 border border-rose-500/40 text-rose-300 font-black text-xs tracking-wider'; }
        if (headerSess) { headerSess.textContent = 'CLOSED'; headerSess.className = 'font-semibold text-rose-400'; }
        if (dateLbl) dateLbl.textContent = (day === 0 || day === 6) ? 'Weekend' : 'After Hours';
      }
    }

    document.addEventListener('DOMContentLoaded', () => {
      document.getElementById('syncNowBtn')?.addEventListener('click', () => autoSyncFeed());
      document.getElementById('openFeedBtn')?.addEventListener('click', openFeedModal);
      document.getElementById('goOpenTabBtn')?.addEventListener('click', () => switchTab('open'));
      document.getElementById('goStocksTabBtn')?.addEventListener('click', () => switchTab('stocks'));
      document.getElementById('closeFeedBtn')?.addEventListener('click', closeFeedModal);
      document.getElementById('applyFeedBtn')?.addEventListener('click', applyJsonFeed);
      document.getElementById('fetchFeedBtn')?.addEventListener('click', fetchUrlFeed);
      document.getElementById('clearFeedBtn')?.addEventListener('click', clearFeed);
      document.getElementById('closeModalBtn')?.addEventListener('click', closeModal);

      document.getElementById('overviewSearchInput')?.addEventListener('input', () => handleLiveSuggest('overviewSearchInput', 'overviewSuggestBox'));
      document.getElementById('overviewSearchForm')?.addEventListener('submit', (e) => {
        e.preventDefault();
        document.getElementById('overviewSuggestBox')?.classList.add('hidden');
        searchAndOpenStock(document.getElementById('overviewSearchInput')?.value);
      });
      document.addEventListener('click', (e) => {
        if (!e.target.closest('#overviewSearchForm') && !e.target.closest('#overviewSuggestBox')) document.getElementById('overviewSuggestBox')?.classList.add('hidden');
        if (!e.target.closest('#stockTabSearchForm') && !e.target.closest('#stockTabSuggestBox')) document.getElementById('stockTabSuggestBox')?.classList.add('hidden');
      });

      document.querySelectorAll('.tab-btn').forEach(btn => btn.addEventListener('click', () => switchTab(btn.dataset.tab)));
      try {
        const cached = localStorage.getItem(FEED_KEY);
        if (cached) {
          const parsed = JSON.parse(cached);
          if (parsed.feed) STATE.feed = { ...DEFAULT_FEED, ...parsed.feed };
          if (Array.isArray(parsed.ipos) && parsed.ipos.length) STATE.ipos = parsed.ipos;
        }
      } catch (_) {}
      applyFeedToUI();
      autoSyncFeed();
      tickClock();
      setInterval(tickClock, 1000);
      setInterval(autoSyncFeed, 30 * 60 * 1000);
    });
  </script>
</body>
</html>
