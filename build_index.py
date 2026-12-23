from pathlib import Path

HTML = """<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>WHERE TO GO 去哪玩</title>
  <style>
    :root {
      --bg: #ffffff;
      --surface: #f7f7f7;
      --border: #e6e6e6;
      --text: #141414;
      --muted: #6e6e6e;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Noto Sans TC", "Microsoft JhengHei", sans-serif;
      color: var(--text);
      background: var(--bg);
      line-height: 1.65;
    }
    header {
      border-bottom: 1px solid var(--border);
      padding: 18px 36px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 20px;
      flex-wrap: wrap;
      background: var(--bg);
    }
    .brand-group {
      display: flex;
      align-items: baseline;
      gap: 24px;
      flex-wrap: wrap;
    }
    .brand {
      font-weight: 800;
      font-size: 19px;
      letter-spacing: 0.4px;
      cursor: pointer;
    }
    .nav-links {
      display: flex;
      gap: 16px;
      font-size: 13px;
      color: var(--muted);
    }
    .nav-btn {
      background: none;
      border: none;
      padding: 4px 0;
      color: var(--muted);
      font-size: 13px;
      cursor: pointer;
      font-family: inherit;
    }
    .nav-btn.active {
      color: var(--text);
      text-decoration: underline;
      text-underline-offset: 4px;
    }
    .search-input {
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 7px 12px;
      font-size: 13px;
      width: 220px;
      font-family: inherit;
      color: var(--text);
      background: var(--bg);
    }
    .meta-strip {
      max-width: 1180px;
      margin: 0 auto;
      padding: 10px 36px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 12px;
      color: var(--muted);
      border-bottom: 1px solid #f2f2f2;
      gap: 12px;
      flex-wrap: wrap;
      background: var(--bg);
    }
    .drawer {
      max-width: 1180px;
      margin: 12px auto 0;
      padding: 0 36px;
      display: none;
    }
    .drawer.open { display: block; }
    .drawer-box {
      border: 1px solid var(--border);
      background: var(--surface);
      padding: 14px 18px;
      font-size: 13px;
      color: #333;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
    }
    .controls-wrap {
      max-width: 1180px;
      margin: 24px auto 0;
      padding: 0 36px;
    }
    .controls-row {
      display: flex;
      align-items: flex-end;
      gap: 16px;
      flex-wrap: wrap;
      padding-bottom: 18px;
      border-bottom: 1px solid var(--border);
    }
    .ctrl-item {
      display: flex;
      flex-direction: column;
      gap: 5px;
    }
    .ctrl-item label {
      font-size: 12px;
      color: var(--muted);
    }
    .ctrl-item input,
    .ctrl-item select {
      height: 36px;
      padding: 0 10px;
      border: 1px solid var(--border);
      background: var(--bg);
      color: var(--text);
      font-size: 13px;
      font-family: inherit;
      min-width: 145px;
    }
    .ctrl-actions {
      margin-left: auto;
      display: flex;
      gap: 8px;
    }
    @media (max-width: 760px) {
      .ctrl-actions { margin-left: 0; width: 100%; }
    }
    .btn-dark {
      height: 36px;
      padding: 0 16px;
      background: var(--text);
      color: #ffffff;
      border: 1px solid var(--text);
      font-size: 13px;
      cursor: pointer;
      font-family: inherit;
    }
    .btn-light {
      height: 36px;
      padding: 0 14px;
      background: var(--surface);
      color: var(--text);
      border: 1px solid var(--border);
      font-size: 13px;
      cursor: pointer;
      font-family: inherit;
    }
    .layout {
      max-width: 1180px;
      margin: 0 auto;
      padding: 28px 36px 72px;
      display: grid;
      grid-template-columns: 210px 1fr;
      gap: 44px;
    }
    @media (max-width: 820px) {
      .layout { grid-template-columns: 1fr; padding: 20px; gap: 28px; }
      header, .meta-strip, .drawer, .controls-wrap { padding-left: 20px; padding-right: 20px; }
    }
    .side-list {
      list-style: none;
      padding: 0;
      margin: 0 0 28px;
    }
    .side-item {
      padding: 11px 4px;
      border-bottom: 1px solid #f2f2f2;
      font-size: 14px;
      color: var(--muted);
      cursor: pointer;
      display: flex;
      justify-content: space-between;
      align-items: center;
      background: var(--bg);
    }
    .side-item.active {
      color: var(--text);
      font-weight: 700;
    }
    .side-note {
      font-size: 12px;
      color: var(--muted);
    }
    .side-note p { margin: 0 0 6px; }
    .side-note strong { color: var(--text); font-weight: 600; display: block; margin-bottom: 6px; }
    .list-head {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      flex-wrap: wrap;
      gap: 8px;
      margin-bottom: 8px;
    }
    .list-head h1 {
      margin: 0;
      font-size: 22px;
      font-weight: 700;
    }
    .list-count {
      font-size: 13px;
      color: var(--muted);
    }
    .list-desc {
      margin: 0 0 20px;
      font-size: 13px;
      color: var(--muted);
    }
    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(270px, 1fr));
      gap: 24px;
    }
    .spot-card {
      border: 1px solid var(--border);
      background: var(--bg);
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }
    .spot-top {
      background: var(--surface);
      padding: 22px 18px;
      border-bottom: 1px solid #efefef;
    }
    .spot-kicker {
      font-size: 12px;
      color: var(--muted);
    }
    .spot-place {
      font-size: 15px;
      font-weight: 700;
      margin-top: 4px;
    }
    .spot-main {
      padding: 18px;
    }
    .spot-name {
      font-size: 17px;
      font-weight: 700;
      margin: 0 0 8px;
    }
    .spot-desc {
      font-size: 13px;
      color: #444;
      margin: 0 0 12px;
      display: -webkit-box;
      -webkit-line-clamp: 3;
      -webkit-box-orient: vertical;
      overflow: hidden;
    }
    .spot-sub {
      font-size: 12px;
      color: var(--muted);
    }
    .spot-foot {
      padding: 12px 18px;
      border-top: 1px solid #f2f2f2;
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 12px;
      background: var(--bg);
    }
    .foot-links {
      display: flex;
      gap: 12px;
      align-items: center;
    }
    .check-btn {
      background: none;
      border: none;
      padding: 0;
      color: var(--muted);
      font-size: 12px;
      cursor: pointer;
      font-family: inherit;
    }
    .check-btn.done {
      color: var(--text);
      font-weight: 700;
    }
    .detail-btn {
      background: none;
      border: none;
      padding: 0;
      color: var(--text);
      font-size: 12px;
      cursor: pointer;
      font-family: inherit;
      text-decoration: underline;
      text-underline-offset: 3px;
    }
    .map-btn {
      color: var(--text);
      text-decoration: none;
      border-bottom: 1px solid var(--text);
      padding-bottom: 1px;
    }
    .empty {
      grid-column: 1 / -1;
      padding: 40px 20px;
      text-align: center;
      color: var(--muted);
      border: 1px solid var(--border);
      font-size: 14px;
      background: var(--surface);
    }

    /* 詳情彈窗：不變色，固定淺灰與純白 */
    .modal-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(247, 247, 247, 0.88);
      display: none;
      align-items: center;
      justify-content: center;
      padding: 20px;
      z-index: 100;
    }
    .modal-backdrop.open {
      display: flex;
    }
    .modal-box {
      background: var(--bg);
      border: 1px solid #d4d4d4;
      max-width: 580px;
      width: 100%;
      max-height: 88vh;
      overflow-y: auto;
      padding: 24px 26px;
    }
    .modal-head {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 12px;
      border-bottom: 1px solid var(--border);
      padding-bottom: 14px;
      margin-bottom: 18px;
    }
    .modal-head > div {
      min-width: 0;
      flex: 1;
    }
    .modal-kicker {
      font-size: 12px;
      color: var(--muted);
    }
    .modal-title {
      margin: 4px 0 0;
      font-size: 20px;
      font-weight: 700;
      word-break: break-word;
    }
    .modal-close {
      background: var(--surface);
      border: 1px solid var(--border);
      padding: 5px 10px;
      font-size: 12px;
      cursor: pointer;
      color: var(--text);
      font-family: inherit;
      flex-shrink: 0;
      white-space: nowrap;
    }
    .modal-section {
      margin-bottom: 16px;
    }
    .modal-section h4 {
      margin: 0 0 5px;
      font-size: 12px;
      color: var(--muted);
      font-weight: 600;
    }
    .modal-section p {
      margin: 0;
      font-size: 14px;
      color: #222;
      line-height: 1.75;
      white-space: pre-line;
    }
    .info-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 14px;
      background: var(--surface);
      padding: 14px 16px;
      border: 1px solid #efefef;
      margin-bottom: 18px;
    }
    @media (max-width: 520px) {
      .info-grid { grid-template-columns: 1fr; }
    }
    .info-cell span {
      display: block;
      font-size: 11px;
      color: var(--muted);
      margin-bottom: 2px;
    }
    .info-cell strong {
      font-size: 13px;
      font-weight: 600;
      color: var(--text);
      word-break: break-word;
    }
    .disclosure-box {
      border-left: 2px solid #999999;
      padding: 10px 14px;
      background: var(--surface);
      font-size: 12px;
      color: #444;
      margin-bottom: 20px;
      line-height: 1.6;
    }
    .modal-actions {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      flex-wrap: wrap;
      border-top: 1px solid var(--border);
      padding-top: 16px;
    }
  </style>
</head>
<body>
  <header>
    <div class="brand-group">
      <div class="brand" id="homeBtn">WHERE TO GO 去哪玩</div>
      <div class="nav-links">
        <button class="nav-btn" data-tab="source">資料來源</button>
        <button class="nav-btn" data-tab="note">查核說明</button>
      </div>
    </div>
    <input type="text" class="search-input" id="searchBox" placeholder="搜尋地名或景點..." />
  </header>

  <div class="meta-strip">
    <div id="pathText">首頁 / 全部推薦路線</div>
    <div id="metaText">載入中...</div>
  </div>

  <div class="drawer" id="drawer">
    <div class="drawer-box">
      <span id="drawerText"></span>
      <button class="btn-light" id="closeDrawer">收合</button>
    </div>
  </div>

  <section class="controls-wrap">
    <div class="controls-row">
      <div class="ctrl-item">
        <label for="budgetInput">預算上限（元）</label>
        <input type="number" id="budgetInput" min="0" step="50" placeholder="不限（可填 0、300）" />
      </div>
      <div class="ctrl-item">
        <label for="durationSelect">停留時間</label>
        <select id="durationSelect">
          <option value="2h">2 小時（2 站）</option>
          <option value="half" selected>半日走走（3 站）</option>
          <option value="full">一日行程（5 站）</option>
          <option value="ALL">全部列出</option>
        </select>
      </div>
      <div class="ctrl-item">
        <label for="citySelect">縣市</label>
        <select id="citySelect">
          <option value="ALL">全部縣市</option>
        </select>
      </div>
      <div class="ctrl-actions">
        <button class="btn-dark" id="nextBtn">換一組去處</button>
        <button class="btn-light" id="resetBtn">重設</button>
      </div>
    </div>
  </section>

  <main class="layout">
    <aside>
      <ul class="side-list" id="themeList"></ul>
      <div class="side-note">
        <strong>資料揭露與服務邊界</strong>
        <p>整合 TDX 公開景點與收費資料</p>
        <p>費用標示皆為預估或參考值</p>
        <p>不代訂、不收費、無低價保證</p>
      </div>
    </aside>

    <section>
      <div class="list-head">
        <h1 id="headingTitle">全部推薦路線</h1>
        <div class="list-count" id="countText"></div>
      </div>
      <p class="list-desc" id="descText"></p>
      <div class="grid" id="grid"></div>
    </section>
  </main>

  <div class="modal-backdrop" id="detailModal">
    <div class="modal-box" role="dialog" aria-modal="true">
      <div class="modal-head">
        <div>
          <div class="modal-kicker" id="mKicker"></div>
          <h2 class="modal-title" id="mTitle"></h2>
        </div>
        <button class="modal-close" id="mClose">關閉 ✕</button>
      </div>

      <div class="modal-section">
        <h4>景點簡介</h4>
        <p id="mDesc"></p>
      </div>

      <div class="info-grid">
        <div class="info-cell">
          <span>建議停留時間</span>
          <strong id="mStay"></strong>
        </div>
        <div class="info-cell">
          <span>所在地區</span>
          <strong id="mArea"></strong>
        </div>
        <div class="info-cell">
          <span>交通與動線參考</span>
          <strong id="mTransport"></strong>
        </div>
        <div class="info-cell">
          <span>費用與預算參考（TWD）</span>
          <strong id="mFee"></strong>
        </div>
      </div>

      <div class="modal-section">
        <h4>出發前提醒</h4>
        <p id="mTip"></p>
      </div>

      <div class="disclosure-box">
        <strong>資料來源與限制（<span id="mSource"></span>）：</strong><br />
        本筆資料取自交通部觀光署 TDX 開放資料，建議停留時間、交通動線與費用僅供行程初步參考（非即時報價或保證班次）。實際營業時間、交通路線與門票收費請以官方公告或現場為準。
      </div>

      <div class="modal-actions">
        <button class="check-btn" id="mCheckBtn"></button>
        <a class="btn-dark" id="mMapBtn" href="#" target="_blank" rel="noopener noreferrer" style="text-decoration:none; display:inline-flex; align-items:center;">前往 Google 地圖確認 ↗</a>
      </div>
    </div>
  </div>

  <script>
    const CLASS_MAP = {
      "1": "自然風景", "2": "休閒農業", "3": "溫泉", "4": "文化古蹟",
      "5": "生態教育", "6": "觀光工廠", "7": "商圈市集", "8": "宗教寺廟",
      "9": "藝術展館", "10": "森林遊樂區", "11": "國家公園", "12": "海岸海灣",
      "13": "湖泊潭池", "14": "步道登山", "15": "主題樂園", "16": "森林與自然景觀"
    };

    const THEMES = [
      {
        id: "all",
        label: "全部推薦路線",
        keywords: [],
        desc: "依上方設定的預算上限、停留時間與縣市條件，從公開景點庫中挑選順遊站點。"
      },
      {
        id: "city-walk",
        label: "半日慢走與城市探索",
        keywords: ["園區", "街區", "公園", "廣場", "文創", "散步", "步道", "生態", "農"],
        desc: "步調輕鬆、交通與動線平緩的散步與園區據點，適合半日至一日隨興走訪。"
      },
      {
        id: "old-street",
        label: "老街建築與在地小吃",
        keywords: ["老街", "文化", "古蹟", "歷史", "廟", "寺", "書院", "眷村", "商圈", "市集"],
        desc: "聚焦歷史街廓、傳統建築與在地聚落，建議預留步行與巷弄探索時間。"
      },
      {
        id: "rainy-indoor",
        label: "雨天備案・室內藝文",
        keywords: ["館", "展覽", "藝文", "文創", "中心", "藝術", "美學", "故事", "觀光工廠"],
        desc: "天候不穩時的室內替代方案，優先挑選具遮蔽空間、展覽與休憩機能的據點。"
      },
      {
        id: "riverside",
        label: "河岸單車與黃昏散步",
        keywords: ["河", "碼頭", "海", "湖", "潭", "溪", "瀑布", "濕地", "森林", "風景", "自然", "遊樂區"],
        desc: "親水河濱、湖畔與開闊自然景觀路線，適合午後至傍晚時段停留。"
      }
    ];

    const LIMIT = { "2h": 2, "half": 3, "full": 5, "ALL": 30 };

    function catName(raw) {
      const s = String(raw || "").trim();
      if (!s) return "景點";
      if (CLASS_MAP[s]) return CLASS_MAP[s];
      if (/^\d+$/.test(s)) return "景點";
      return s;
    }

    function buildDetailGuide(stop, categoryLabel) {
      const probe = `${stop.name} ${categoryLabel} ${stop.full_description || stop.description || ""}`;
      const region = stop.area || stop.city || "該地區";
      if (/森林|遊樂區|步道|山|瀑布|溪|湖|海|濕地|自然/.test(probe)) {
        return {
          stay: "2–4 小時（依步行與遊園深度調整）",
          transport: `偏向自駕或先查往 ${region} 的客運／接駁班次，可串聯同區自然或景觀據點順遊`,
          tip: "僅供參考，實際營業時間、票價與交通班次以官方公告為準；山區與戶外天候變化較快，建議留意氣象、穿好走的鞋並攜帶飲水。"
        };
      }
      if (/館|文創|園區|中心|藝術|展覽|觀光工廠/.test(probe)) {
        return {
          stay: "1.5–2.5 小時",
          transport: `多位於市區或交通節點周邊，可搭配大眾運輸與步行，並與 ${region} 周邊據點串聯`,
          tip: "僅供參考，實際營業時間、票價與交通班次以官方公告為準；部分展館或體驗有固定休館日或場次，出發前可順手確認。"
        };
      }
      if (/老街|古蹟|歷史|廟|寺|商圈|市集|碼頭/.test(probe)) {
        return {
          stay: "1.5–2 小時",
          transport: `適合以步行逛街為主，建議搭配大眾運輸或先確認 ${region} 停車點，可順遊鄰近街區`,
          tip: "僅供參考，實際營業時間、票價與交通班次以官方公告為準；假日或傍晚人潮較多，建議提早確認停車與餐飲營業時段。"
        };
      }
      return {
        stay: "1–2 小時",
        transport: `可依行程動線搭配大眾運輸、自駕或轉乘前往，建議與 ${region} 順路站點一起安排`,
        tip: "僅供參考，實際營業時間、票價與交通班次以官方公告為準；出發前建議再次確認現場開放狀況。"
      };
    }

    function estCost(stop) {
      if (typeof stop.estimated_cost === "number") return stop.estimated_cost;
      if (stop.budget_tier === "free") return 0;
      if (stop.budget_tier === "under_500") return 150;
      return null;
    }

    let state = {
      stops: [],
      sourceMode: "",
      generatedAt: "",
      activeTheme: "all",
      budget: "",
      duration: "half",
      city: "ALL",
      q: "",
      offset: 0,
      tab: null,
      checked: JSON.parse(localStorage.getItem("wtg_checked") || "{}")
    };

    async function init() {
      for (const p of ["./data/draft_plans.json", "./where-to-go-mvp/data/draft_plans.json"]) {
        try {
          const r = await fetch(p, { cache: "no-store" });
          if (!r.ok) continue;
          const j = await r.json();
          const stops = j.stops || (j.plans && j.plans[0] && j.plans[0].stops) || [];
          if (stops.length) {
            state.stops = stops;
            state.sourceMode = j.source_mode || "TDX";
            state.generatedAt = j.generated_at || "";
            fillCities();
            render();
            return;
          }
        } catch (e) {}
      }
      render();
    }

    function fillCities() {
      const sel = document.getElementById("citySelect");
      const cities = [...new Set(state.stops.map(s => s.city || (s.area || "").slice(0, 3)).filter(Boolean))];
      sel.innerHTML = `<option value="ALL">全部縣市</option>` + cities.map(c => `<option value="${c}">${c}</option>`).join("");
    }

    function renderThemes() {
      const ul = document.getElementById("themeList");
      ul.innerHTML = THEMES.map(item => `
        <li class="side-item ${item.id === state.activeTheme ? "active" : ""}" data-id="${item.id}">
          <span>${item.label}</span>
          <span>›</span>
        </li>
      `).join("");
      ul.querySelectorAll(".side-item").forEach(li => {
        li.onclick = () => {
          state.activeTheme = li.dataset.id;
          state.offset = 0;
          render();
        };
      });
    }

    function syncForm() {
      document.getElementById("budgetInput").value = state.budget === "" ? "" : state.budget;
      document.getElementById("durationSelect").value = state.duration;
      document.getElementById("citySelect").value = state.city;
    }

    function renderDrawer() {
      const el = document.getElementById("drawer");
      const txt = document.getElementById("drawerText");
      document.querySelectorAll(".nav-btn").forEach(b => b.classList.toggle("active", b.dataset.tab === state.tab));
      if (!state.tab) { el.classList.remove("open"); return; }
      el.classList.add("open");
      txt.textContent = state.tab === "source"
        ? `資料來源：${state.sourceMode || "TDX 政府開放資料"}，查詢時間：${state.generatedAt || "—"}。價格與營業時間為公開資料整理與預估，實際以官方公告為準。`
        : "點擊卡片「查看詳情」可看完整簡介、建議停留時間、交通與動線參考及出發前提醒；點「尚未查核」可自行切換人工確認狀態。";
    }

    function openDetailModal(stop, key) {
      const done = !!state.checked[key];
      const categoryLabel = catName(stop.category);
      const guide = buildDetailGuide(stop, categoryLabel);
      const mapUrl = stop.google_maps_url || `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(stop.name + " " + (stop.area || ""))}`;
      const fullIntro = stop.full_description || stop.description || "交通部觀光署公開景點資料，建議出發前透過官方管道確認最新開放狀態。";

      document.getElementById("mKicker").textContent = `${categoryLabel} · ${stop.city || ""}`;
      document.getElementById("mTitle").textContent = stop.name;
      document.getElementById("mDesc").textContent = fullIntro;
      document.getElementById("mStay").textContent = guide.stay;
      document.getElementById("mArea").textContent = stop.area || stop.city || "依官方公告";
      document.getElementById("mTransport").textContent = guide.transport;
      document.getElementById("mFee").textContent = stop.fee_info || "依現場公告為準";
      document.getElementById("mTip").textContent = guide.tip;
      document.getElementById("mSource").textContent = `${stop.source || "TDX 開放資料"} · ${stop.queried_at || state.generatedAt || "—"}`;
      document.getElementById("mMapBtn").href = mapUrl;

      const mCheckBtn = document.getElementById("mCheckBtn");
      mCheckBtn.textContent = done ? "✓ 已人工查核" : "標記為已查核";
      mCheckBtn.className = `check-btn ${done ? "done" : ""}`;
      mCheckBtn.onclick = () => {
        state.checked[key] = !state.checked[key];
        localStorage.setItem("wtg_checked", JSON.stringify(state.checked));
        openDetailModal(stop, key);
        render();
      };

      document.getElementById("detailModal").classList.add("open");
    }

    function pickStops() {
      const theme = THEMES.find(t => t.id === state.activeTheme) || THEMES[0];
      const maxB = state.budget === "" || Number.isNaN(Number(state.budget)) ? null : Number(state.budget);

      let list = state.stops.filter(s => {
        const c = s.city || (s.area || "").slice(0, 3);
        const hay = `${s.name} ${catName(s.category)} ${s.area} ${s.full_description || s.description || ""}`.toLowerCase();

        if (theme.keywords.length > 0) {
          if (!theme.keywords.some(k => hay.includes(k.toLowerCase()))) return false;
        }
        if (state.city !== "ALL" && c !== state.city) return false;
        if (maxB !== null) {
          const cost = estCost(s);
          if (cost !== null && cost > maxB) return false;
          if (maxB === 0 && s.budget_tier !== "free") return false;
        }
        if (state.q && !hay.includes(state.q.toLowerCase())) return false;
        return true;
      });

      const total = list.length;
      const cap = LIMIT[state.duration] || 30;
      if (total > cap && state.duration !== "ALL") {
        const start = (state.offset * cap) % total;
        list = list.slice(start).concat(list.slice(0, start)).slice(0, cap);
      }
      return { list, total, theme };
    }

    function render() {
      renderThemes();
      renderDrawer();
      const { list, total, theme } = pickStops();
      const cityLabel = state.city === "ALL" ? "全台" : state.city;
      const budgetLabel = state.budget === "" ? "不限預算" : `${state.budget} 元內`;

      document.getElementById("pathText").textContent = `首頁 / ${theme.label} / ${cityLabel}`;
      document.getElementById("metaText").textContent = `${state.stops.length} 筆資料 · ${state.generatedAt}`;
      document.getElementById("headingTitle").textContent = `${theme.label}（${cityLabel}・${budgetLabel}）`;
      document.getElementById("countText").textContent = `符合 ${total} 筆，顯示 ${list.length} 站`;
      document.getElementById("descText").textContent = theme.desc;

      const grid = document.getElementById("grid");
      if (!list.length) {
        grid.innerHTML = `<div class="empty">此分類與預算條件下暫無符合景點，可切換左側分類、調高預算或按「重設」。</div>`;
        return;
      }

      grid.innerHTML = list.map((s, idx) => {
        const key = `${s.name}_${s.order || idx}`;
        const done = !!state.checked[key];
        const mapUrl = s.google_maps_url || `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(s.name + " " + (s.area || ""))}`;
        return `
          <article class="spot-card">
            <div>
              <div class="spot-top">
                <div class="spot-kicker">${catName(s.category)}</div>
                <div class="spot-place">${s.area || cityLabel}</div>
              </div>
              <div class="spot-main">
                <h2 class="spot-name">${s.name}</h2>
                <p class="spot-desc">${s.description || "交通部觀光署公開景點資料。"}</p>
                <div class="spot-sub">${s.fee_info || "依現場公告"}</div>
              </div>
            </div>
            <div class="spot-foot">
              <button class="check-btn ${done ? "done" : ""}" data-k="${key}">${done ? "已查核" : "尚未查核"}</button>
              <div class="foot-links">
                <button class="detail-btn" data-detail="${idx}">查看詳情</button>
                <a class="map-btn" href="${mapUrl}" target="_blank" rel="noopener noreferrer">開啟地圖</a>
              </div>
            </div>
          </article>
        `;
      }).join("");

      grid.querySelectorAll("[data-k]").forEach(btn => {
        btn.onclick = () => {
          const k = btn.dataset.k;
          state.checked[k] = !state.checked[k];
          localStorage.setItem("wtg_checked", JSON.stringify(state.checked));
          render();
        };
      });

      grid.querySelectorAll("[data-detail]").forEach(btn => {
        btn.onclick = () => {
          const idx = Number(btn.dataset.detail);
          const s = list[idx];
          const key = `${s.name}_${s.order || idx}`;
          openDetailModal(s, key);
        };
      });
    }

    document.getElementById("mClose").onclick = () => document.getElementById("detailModal").classList.remove("open");
    document.getElementById("detailModal").onclick = e => {
      if (e.target.id === "detailModal") document.getElementById("detailModal").classList.remove("open");
    };

    document.getElementById("budgetInput").addEventListener("input", e => {
      state.budget = e.target.value.trim();
      state.offset = 0;
      render();
    });
    ["durationSelect", "citySelect"].forEach(id => {
      document.getElementById(id).addEventListener("change", () => {
        state.duration = document.getElementById("durationSelect").value;
        state.city = document.getElementById("citySelect").value;
        state.offset = 0;
        render();
      });
    });
    document.getElementById("nextBtn").onclick = () => { state.offset += 1; render(); };
    document.getElementById("resetBtn").onclick = () => {
      state.activeTheme = "all"; state.budget = ""; state.duration = "half"; state.city = "ALL"; state.q = ""; state.offset = 0;
      document.getElementById("searchBox").value = "";
      syncForm(); render();
    };
    document.getElementById("homeBtn").onclick = () => document.getElementById("resetBtn").click();
    document.getElementById("searchBox").addEventListener("input", e => { state.q = e.target.value.trim(); state.offset = 0; render(); });
    document.querySelectorAll(".nav-btn").forEach(b => {
      b.onclick = () => { state.tab = state.tab === b.dataset.tab ? null : b.dataset.tab; renderDrawer(); };
    });
    document.getElementById("closeDrawer").onclick = () => { state.tab = null; renderDrawer(); };

    init();
  </script>
</body>
</html>
"""

Path("index.html").write_text(HTML, encoding="utf-8")
print("index.html 已更新：完整簡介＋固定純白與淺灰配色")
