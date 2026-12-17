// ============================================================
// Config & state
// ============================================================
const API = "";
const HISTORY_KEY = "search_history_v1";
const THEME_KEY = "theme";
let lastSearchResults = [];
let lastDupResults = [];

// ============================================================
// Tabs
// ============================================================
function initTabs() {
  const tabs = document.querySelectorAll(".tab-btn");
  tabs.forEach((btn) => {
    btn.addEventListener("click", () => {
      tabs.forEach((b) => b.classList.remove("active"));
      document.querySelectorAll(".panel").forEach((p) => p.classList.add("hidden"));
      btn.classList.add("active");
      document.querySelector(`[data-panel="${btn.dataset.tab}"]`)
        .classList.remove("hidden");
    });
  });
  tabs[0].classList.add("active");
  document.querySelector(".panel").classList.remove("hidden");
}

// ============================================================
// Theme toggle (🎨 Dark mode)
// ============================================================
function initTheme() {
  const saved = localStorage.getItem(THEME_KEY);
  const prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
  const dark = saved ? saved === "dark" : prefersDark;
  applyTheme(dark);

  document.getElementById("themeBtn").addEventListener("click", () => {
    const isDark = document.documentElement.classList.toggle("dark");
    localStorage.setItem(THEME_KEY, isDark ? "dark" : "light");
    document.getElementById("themeBtn").textContent = isDark ? "☀️" : "🌙";
  });
}

function applyTheme(dark) {
  document.documentElement.classList.toggle("dark", dark);
  document.getElementById("themeBtn").textContent = dark ? "☀️" : "🌙";
}

// ============================================================
// History (📜 localStorage)
// ============================================================
function loadHistory() {
  try {
    return JSON.parse(localStorage.getItem(HISTORY_KEY) || "[]");
  } catch { return []; }
}

function saveHistoryItem(query, tab = "search") {
  if (!query?.trim()) return;
  const items = loadHistory().filter((i) => i.query !== query);
  items.unshift({ query, tab, ts: Date.now() });
  localStorage.setItem(HISTORY_KEY, JSON.stringify(items.slice(0, 30)));
  renderHistory();
}

function renderHistory() {
  const list = document.getElementById("historyList");
  const items = loadHistory();
  if (!items.length) {
    list.innerHTML = `<li class="text-slate-400 text-xs p-2">ยังไม่มีประวัติ</li>`;
    return;
  }
  list.innerHTML = items.map((i) => `
    <li class="history-item" data-query="${escapeHtml(i.query)}"
        data-tab="${i.tab}">
      <div>${escapeHtml(i.query)}</div>
      <div class="text-xs text-slate-400">${new Date(i.ts).toLocaleString()}</div>
    </li>
  `).join("");
  list.querySelectorAll(".history-item").forEach((el) => {
    el.addEventListener("click", () => {
      const tab = el.dataset.tab;
      document.querySelector(`[data-tab="${tab}"]`)?.click();
      if (tab === "search") {
        document.getElementById("searchQuery").value = el.dataset.query;
        doSearch();
      } else if (tab === "ask") {
        document.getElementById("askQuery").value = el.dataset.query;
      }
      closeHistory();
    });
  });
}

function openHistory() {
  document.getElementById("historyDrawer")
    .classList.remove("translate-x-full");
}
function closeHistory() {
  document.getElementById("historyDrawer").classList.add("translate-x-full");
}

// ============================================================
// Helpers
// ============================================================
const lang = () => document.getElementById("lang").value;
const apiKey = () => document.getElementById("apiKey").value;

async function post(path, body) {
  const res = await fetch(API + path, {
    method: "POST",
    headers: { "Content-Type": "application/json", "x-api-key": apiKey() },
    body: JSON.stringify({ ...body, lang: lang() }),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  }[c]));
}

function renderBilingual(field) {
  if (typeof field === "string") return escapeHtml(field);
  if (field && typeof field === "object" && "en" in field) {
    return `
      <div><span class="badge">EN</span>${escapeHtml(field.en)}</div>
      <div class="mt-1"><span class="badge">TH</span>${escapeHtml(field.th)}</div>
    `;
  }
  return "";
}

function toast(msg, ms = 2000) {
  const el = document.getElementById("toast");
  el.textContent = msg;
  el.classList.add("show");
  setTimeout(() => el.classList.remove("show"), ms);
}

// 🖼️ Score bar
function scoreBar(score) {
  const pct = Math.max(0, Math.min(1, score)) * 100;
  return `<div class="score-bar"><span style="width:${pct}%"></span></div>`;
}

// ============================================================
// 📤 CSV export
// ============================================================
function toCsv(rows, headers) {
  const esc = (v) => `"${String(v ?? "").replace(/"/g, '""')}"`;
  const lines = [headers.map(esc).join(",")];
  rows.forEach((r) => lines.push(headers.map((h) => esc(r[h])).join(",")));
  return lines.join("\n");
}

function downloadCsv(filename, csv) {
  const blob = new Blob(["\uFEFF" + csv], { type: "text/csv;charset=utf-8" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = filename;
  a.click();
  URL.revokeObjectURL(a.href);
}

// ============================================================
// 🔗 Share link
// ============================================================
function shareLink(params) {
  const url = new URL(window.location.origin + "/");
  Object.entries(params).forEach(([k, v]) => url.searchParams.set(k, v));
  navigator.clipboard.writeText(url.toString())
    .then(() => toast("คัดลอก link แล้ว 🔗"))
    .catch(() => toast("คัดลอกไม่ได้"));
}

function readShareParams() {
  const p = new URLSearchParams(window.location.search);
  const q = p.get("q");
  const tab = p.get("tab");
  if (tab) document.querySelector(`[data-tab="${tab}"]`)?.click();
  if (q) {
    if (tab === "ask") {
      document.getElementById("askQuery").value = q;
      doAsk();
    } else {
      document.getElementById("searchQuery").value = q;
      doSearch();
    }
  }
}

// ============================================================
// 🔍 Search
// ============================================================
async function doSearch() {
  const query = document.getElementById("searchQuery").value.trim();
  if (!query) return;
  const box = document.getElementById("searchResults");
  box.innerHTML = `<div class="text-slate-500 text-sm">กำลังค้นหา...</div>`;
  try {
    const data = await post("/search", { query, top_k: 5 });
    lastSearchResults = data.results;
    box.innerHTML = data.results.map((r) => `
      <div class="card">
        <div class="card-title">${renderBilingual(r.title)}</div>
        <div class="text-sm text-slate-700 dark:text-slate-300">
          ${renderBilingual(r.text)}
        </div>
        <div class="card-meta">id: ${r.id} · score: ${r.score.toFixed(3)}</div>
        ${scoreBar(r.score)}
      </div>
    `).join("");
    saveHistoryItem(query, "search");
  } catch (e) {
    box.innerHTML = `<div class="text-red-500 text-sm">${escapeHtml(e.message)}</div>`;
  }
}

// ============================================================
// 🧠 Ask
// ============================================================
async function doAsk() {
  const question = document.getElementById("askQuery").value.trim();
  if (!question) return;
  const stream = document.getElementById("askStream").checked;
  const answerBox = document.getElementById("askAnswer");
  const sourcesBox = document.getElementById("askSources");
  answerBox.textContent = "กำลังประมวลผล...";
  sourcesBox.textContent = "";

  try {
    if (stream) {
      const res = await fetch(API + "/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json", "x-api-key": apiKey() },
        body: JSON.stringify({ question, lang: lang(), stream: true }),
      });
      answerBox.textContent = "";
      const reader = res.body.getReader();
      const dec = new TextDecoder();
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        answerBox.textContent += dec.decode(value);
      }
    } else {
      const data = await post("/ask", { question });
      answerBox.textContent = `EN: ${data.answer.en}\n\nTH: ${data.answer.th}`;
      sourcesBox.textContent =
        "Sources: " + data.sources.map((s) => `[${s.id}]`).join(" ");
    }
    saveHistoryItem(question, "ask");
  } catch (e) {
    answerBox.textContent = "Error: " + e.message;
  }
}

// ============================================================
// 🏷️ Classify
// ============================================================
async function doClassify() {
  const text = document.getElementById("classifyText").value.trim();
  if (!text) return;
  const box = document.getElementById("classifyResults");
  try {
    const data = await post("/classify", { text });
    box.innerHTML = data.suggested_tags.map((t) => `
      <div class="card">
        <div class="flex justify-between mb-1">
          <span class="font-medium">${escapeHtml(t.tag)}</span>
          <span class="text-slate-500 text-sm">${t.confidence}</span>
        </div>
        ${scoreBar(t.confidence)}
      </div>
    `).join("");
  } catch (e) {
    box.innerHTML = `<div class="text-red-500 text-sm">${escapeHtml(e.message)}</div>`;
  }
}

// ============================================================
// 🔁 Similar
// ============================================================
async function doSimilar() {
  const id = document.getElementById("similarId").value;
  if (!id) return;
  const box = document.getElementById("similarResults");
  try {
    const res = await fetch(
      `${API}/similar/${id}?lang=${lang()}&top_k=5`,
      { headers: { "x-api-key": apiKey() } }
    );
    const data = await res.json();
    box.innerHTML = data.similar.map((d) => `
      <div class="card">
        <div class="card-title">${renderBilingual(d.title)}</div>
        <div class="card-meta">id: ${d.id} · score: ${d.score.toFixed(3)}</div>
        ${scoreBar(d.score)}
      </div>
    `).join("");
  } catch (e) {
    box.innerHTML = `<div class="text-red-500 text-sm">${escapeHtml(e.message)}</div>`;
  }
}

// ============================================================
// 📊 Duplicates
// ============================================================
async function doDuplicates() {
  const threshold = parseFloat(document.getElementById("dupThreshold").value);
  const box = document.getElementById("dupResults");
  try {
    const data = await post("/duplicates", { threshold });
    lastDupResults = data.duplicate_pairs;
    if (!data.duplicate_pairs.length) {
      box.innerHTML = `<div class="text-slate-500 text-sm">ไม่พบ duplicates</div>`;
      return;
    }
    box.innerHTML = data.duplicate_pairs.map((p) => `
      <div class="card text-sm">
        <div class="flex justify-between">
          <div class="flex-1">${renderBilingual(p.doc_a.title)}
            <span class="text-slate-400">(id ${p.doc_a.id})</span></div>
        </div>
        <div class="text-center text-slate-400 my-1">↕</div>
        <div class="flex-1">${renderBilingual(p.doc_b.title)}
          <span class="text-slate-400">(id ${p.doc_b.id})</span></div>
      </div>
    `).join("");
  } catch (e) {
    box.innerHTML = `<div class="text-red-500 text-sm">${escapeHtml(e.message)}</div>`;
  }
}

// ============================================================
// 💬 Suggest
// ============================================================
let suggestTimer;
function onSuggestInput(e) {
  clearTimeout(suggestTimer);
  const partial = e.target.value.trim();
  const box = document.getElementById("suggestResults");
  if (!partial) { box.innerHTML = ""; return; }
  suggestTimer = setTimeout(async () => {
    try {
      const data = await post("/suggest", { partial });
      box.innerHTML = data.suggestions.map((s) =>
        `<li class="border-b border-slate-200 dark:border-slate-700 py-2 text-sm">
          ${renderBilingual(s)}
        </li>`
      ).join("");
    } catch { /* ignore */ }
  }, 250);
}

// ============================================================
// 🗂️📊 Clusters + D3 visualization
// ============================================================
const CLUSTER_COLORS = [
  "#3b82f6", "#ef4444", "#10b981", "#f59e0b",
  "#8b5cf6", "#ec4899", "#06b6d4", "#84cc16",
];

async function doClusters() {
  const num_clusters = parseInt(document.getElementById("clusterN").value, 10);
  const box = document.getElementById("clusterResults");
  try {
    const data = await post("/clusters", { num_clusters });
    renderClusterList(data.clusters);
    renderClusterSvg(data.clusters);
  } catch (e) {
    box.innerHTML = `<div class="text-red-500 text-sm">${escapeHtml(e.message)}</div>`;
  }
}

function renderClusterList(clusters) {
  const box = document.getElementById("clusterResults");
  box.innerHTML = Object.entries(clusters).map(([label, docs], idx) => `
    <div class="card">
      <div class="card-title flex items-center gap-2">
        <span class="w-3 h-3 rounded-full inline-block"
              style="background:${CLUSTER_COLORS[idx % CLUSTER_COLORS.length]}"></span>
        Cluster ${label}
        <span class="text-slate-400 text-sm">(${docs.length})</span>
      </div>
      <ul class="mt-2 space-y-1 text-sm">
        ${docs.map((d) => `<li>${renderBilingual(d.title)}</li>`).join("")}
      </ul>
    </div>
  `).join("");
}

function renderClusterSvg(clusters) {
  const svg = d3.select("#clusterSvg");
  svg.selectAll("*").remove();

  const width = svg.node().clientWidth;
  const height = 320;
  const radius = Math.min(width, height) / 2 - 40;

  const entries = Object.entries(clusters);
  const groups = svg.append("g")
    .attr("transform", `translate(${width / 2},${height / 2})`);

  const angleStep = (2 * Math.PI) / entries.length;

  entries.forEach(([label, docs], i) => {
    const angle = i * angleStep - Math.PI / 2;
    const cx = Math.cos(angle) * radius * 0.7;
    const cy = Math.sin(angle) * radius * 0.7;
    const color = CLUSTER_COLORS[i % CLUSTER_COLORS.length];

    // Cluster circle (bubble)
    groups.append("circle")
      .attr("cx", cx)
      .attr("cy", cy)
      .attr("r", Math.min(20 + docs.length * 2, 50))
      .attr("fill", color)
      .attr("opacity", 0.15)
      .attr("stroke", color)
      .attr("stroke-width", 2);

    // Label
    groups.append("text")
      .attr("x", cx)
      .attr("y", cy + 4)
      .attr("text-anchor", "middle")
      .attr("fill", color)
      .attr("font-size", 12)
      .attr("font-weight", "bold")
      .text(`C${label}`);

    // Dots around the cluster
    docs.forEach((d, j) => {
      const da = (2 * Math.PI * j) / docs.length;
      const dr = 30 + (j % 3) * 6;
      const dx = cx + Math.cos(da) * dr;
      const dy = cy + Math.sin(da) * dr;

      groups.append("circle")
        .attr("cx", dx)
        .attr("cy", dy)
        .attr("r", 4)
        .attr("fill", color)
        .style("cursor", "pointer")
        .on("mouseover", (event) => {
          const t = d3.select("body").append("div")
            .attr("class", "d3-tip show")
            .style("left", event.pageX + 10 + "px")
            .style("top", event.pageY - 10 + "px")
            .html(escapeHtml(
              typeof d.title === "string" ? d.title : d.title.en
            ));
          d3.select(event.currentTarget).attr("r", 7);
          window.__tip = t;
        })
        .on("mouseout", (event) => {
          window.__tip?.remove();
          d3.select(event.currentTarget).attr("r", 4);
        });
    });
  });
}

// ============================================================
// 📤📊 Export handlers
// ============================================================
function exportSearchCsv() {
  if (!lastSearchResults.length) { toast("ยังไม่มีผลลัพธ์"); return; }
  const rows = lastSearchResults.map((r) => ({
    id: r.id,
    title_en: typeof r.title === "object" ? r.title.en : r.title,
    title_th: typeof r.title === "object" ? r.title.th : "",
    text_en: typeof r.text === "object" ? r.text.en : r.text,
    text_th: typeof r.text === "object" ? r.text.th : "",
    score: r.score.toFixed(4),
  }));
  downloadCsv("search_results.csv",
    toCsv(rows, ["id","title_en","title_th","text_en","text_th","score"]));
  toast("ดาวน์โหลดแล้ว 📤");
}

function exportDupCsv() {
  if (!lastDupResults.length) { toast("ยังไม่มีผลลัพธ์"); return; }
  const rows = lastDupResults.map((p) => ({
    doc_a_id: p.doc_a.id,
    doc_a_title: typeof p.doc_a.title === "object" ? p.doc_a.title.en : p.doc_a.title,
    doc_b_id: p.doc_b.id,
    doc_b_title: typeof p.doc_b.title === "object" ? p.doc_b.title.en : p.doc_b.title,
  }));
  downloadCsv("duplicates.csv",
    toCsv(rows, ["doc_a_id","doc_a_title","doc_b_id","doc_b_title"]));
  toast("ดาวน์โหลดแล้ว 📤");
}

// ============================================================
// Wiring
// ============================================================
function bind() {
  document.getElementById("searchBtn").addEventListener("click", doSearch);
  document.getElementById("searchQuery").addEventListener("keydown", (e) => {
    if (e.key === "Enter") doSearch();
  });
  document.getElementById("askBtn").addEventListener("click", doAsk);
  document.getElementById("classifyBtn").addEventListener("click", doClassify);
  document.getElementById("similarBtn").addEventListener("click", doSimilar);
  document.getElementById("dupBtn").addEventListener("click", doDuplicates);
  document.getElementById("suggestInput").addEventListener("input", onSuggestInput);
  document.getElementById("clusterBtn").addEventListener("click", doClusters);

  document.getElementById("exportSearchCsv").addEventListener("click", exportSearchCsv);
  document.getElementById("exportDupCsv").addEventListener("click", exportDupCsv);

  document.getElementById("shareSearch").addEventListener("click", () => {
    const q = document.getElementById("searchQuery").value.trim();
    if (!q) { toast("ยังไม่มีคำค้นหา"); return; }
    shareLink({ q, tab: "search" });
  });

  document.getElementById("historyBtn").addEventListener("click", openHistory);
  document.getElementById("closeHistory").addEventListener("click", closeHistory);
  document.getElementById("clearHistory").addEventListener("click", () => {
    localStorage.removeItem(HISTORY_KEY);
    renderHistory();
    toast("ล้างประวัติแล้ว");
  });

  // Redraw D3 on resize
  window.addEventListener("resize", () => {
    const svg = document.getElementById("clusterSvg");
    if (svg && svg.querySelector("g")) {
      // re-render with last data (simple approach: re-click)
      if (document.querySelector('[data-panel="clusters"]').classList.contains("hidden") === false) {
        doClusters();
      }
    }
  });
}

// ============================================================
// Boot
// ============================================================
initTabs();
initTheme();
renderHistory();
bind();
readShareParams();