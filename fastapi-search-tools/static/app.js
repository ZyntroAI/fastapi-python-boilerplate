const API = ""; // same origin

// ---------- Tabs ----------
document.querySelectorAll(".tab-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
    document.querySelectorAll(".panel").forEach((p) => p.classList.add("hidden"));
    btn.classList.add("active");
    document.querySelector(`[data-panel="${btn.dataset.tab}"]`).classList.remove("hidden");
  });
});
document.querySelector(".tab-btn").classList.add("active");
document.querySelector(".panel").classList.remove("hidden");

// ---------- Helpers ----------
const lang = () => document.getElementById("lang").value;
const apiKey = () => document.getElementById("apiKey").value;

async function post(path, body) {
  const res = await fetch(API + path, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "x-api-key": apiKey(),
    },
    body: JSON.stringify({ ...body, lang: lang() }),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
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

function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  }[c]));
}

// ---------- Search ----------
document.getElementById("searchBtn").addEventListener("click", async () => {
  const query = document.getElementById("searchQuery").value.trim();
  if (!query) return;
  const box = document.getElementById("searchResults");
  box.innerHTML = `<div class="text-slate-500 text-sm">กำลังค้นหา...</div>`;
  try {
    const data = await post("/search", { query, top_k: 5 });
    box.innerHTML = data.results.map((r) => `
      <div class="card">
        <div class="card-title">${renderBilingual(r.title)}</div>
        <div class="text-sm text-slate-700">${renderBilingual(r.text)}</div>
        <div class="card-meta">score: ${r.score.toFixed(3)} · id: ${r.id}</div>
      </div>
    `).join("");
  } catch (e) {
    box.innerHTML = `<div class="text-red-500 text-sm">${escapeHtml(e.message)}</div>`;
  }
});

// ---------- Ask ----------
document.getElementById("askBtn").addEventListener("click", async () => {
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
        headers: {
          "Content-Type": "application/json",
          "x-api-key": apiKey(),
        },
        body: JSON.stringify({ question, lang: lang(), stream: true }),
      });
      answerBox.textContent = "";
      const reader = res.body.getReader();
      const decoder = new TextDecoder();
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        answerBox.textContent += decoder.decode(value);
      }
    } else {
      const data = await post("/ask", { question });
      answerBox.textContent =
        `EN: ${data.answer.en}\n\nTH: ${data.answer.th}`;
      sourcesBox.textContent =
        "Sources: " + data.sources.map((s) => `[${s.id}]`).join(" ");
    }
  } catch (e) {
    answerBox.textContent = "Error: " + e.message;
  }
});

// ---------- Classify ----------
document.getElementById("classifyBtn").addEventListener("click", async () => {
  const text = document.getElementById("classifyText").value.trim();
  if (!text) return;
  const box = document.getElementById("classifyResults");
  try {
    const data = await post("/classify", { text });
    box.innerHTML = data.suggested_tags.map((t) => `
      <div class="card mb-2 flex justify-between">
        <span>${escapeHtml(t.tag)}</span>
        <span class="text-slate-500 text-sm">${t.confidence}</span>
      </div>
    `).join("");
  } catch (e) {
    box.innerHTML = `<div class="text-red-500 text-sm">${escapeHtml(e.message)}</div>`;
  }
});

// ---------- Similar ----------
document.getElementById("similarBtn").addEventListener("click", async () => {
  const id = document.getElementById("similarId").value;
  if (!id) return;
  const box = document.getElementById("similarResults");
  try {
    const res = await fetch(`${API}/similar/${id}?lang=${lang()}`, {
      headers: { "x-api-key": apiKey() },
    });
    const data = await res.json();
    box.innerHTML = data.similar.map((d) => `
      <div class="card">
        <div class="card-title">${renderBilingual(d.title)}</div>
        <div class="card-meta">score: ${d.score.toFixed(3)} · id: ${d.id}</div>
      </div>
    `).join("");
  } catch (e) {
    box.innerHTML = `<div class="text-red-500 text-sm">${escapeHtml(e.message)}</div>`;
  }
});

// ---------- Duplicates ----------
document.getElementById("dupBtn").addEventListener("click", async () => {
  const threshold = parseFloat(document.getElementById("dupThreshold").value);
  const box = document.getElementById("dupResults");
  try {
    const data = await post("/duplicates", { threshold });
    if (!data.duplicate_pairs.length) {
      box.innerHTML = `<div class="text-slate-500 text-sm">ไม่พบ duplicates</div>`;
      return;
    }
    box.innerHTML = data.duplicate_pairs.map((p) => `
      <div class="card mb-2 text-sm">
        <div>${renderBilingual(p.doc_a.title)} <span class="text-slate-400">(id ${p.doc_a.id})</span></div>
        <div class="text-center text-slate-400">↕</div>
        <div>${renderBilingual(p.doc_b.title)} <span class="text-slate-400">(id ${p.doc_b.id})</span></div>
      </div>
    `).join("");
  } catch (e) {
    box.innerHTML = `<div class="text-red-500 text-sm">${escapeHtml(e.message)}</div>`;
  }
});

// ---------- Suggest (debounced) ----------
let suggestTimer;
document.getElementById("suggestInput").addEventListener("input", (e) => {
  clearTimeout(suggestTimer);
  const partial = e.target.value.trim();
  if (!partial) return;
  suggestTimer = setTimeout(async () => {
    const box = document.getElementById("suggestResults");
    try {
      const data = await post("/suggest", { partial });
      box.innerHTML = data.suggestions.map((s) =>
        `<li class="border-b py-1 text-sm">${renderBilingual(s)}</li>`
      ).join("");
    } catch (e) { /* ignore */ }
  }, 250);
});

// ---------- Clusters ----------
document.getElementById("clusterBtn").addEventListener("click", async () => {
  const num_clusters = parseInt(document.getElementById("clusterN").value, 10);
  const box = document.getElementById("clusterResults");
  try {
    const data = await post("/clusters", { num_clusters });
    box.innerHTML = Object.entries(data.clusters).map(([label, docs]) => `
      <div class="card">
        <div class="card-title">Cluster ${label} <span class="text-slate-400 text-sm">(${docs.length})</span></div>
        <ul class="mt-2 space-y-1 text-sm">
          ${docs.map((d) => `<li>${renderBilingual(d.title)}</li>`).join("")}
        </ul>
      </div>
    `).join("");
  } catch (e) {
    box.innerHTML = `<div class="text-red-500 text-sm">${escapeHtml(e.message)}</div>`;
  }
});