function renderHistory() {
  const list = document.getElementById("historyList");
  const items = loadHistory();

  if (!items.length) {
    list.innerHTML =
      `<li class="text-slate-400 text-xs p-2">ยังไม่มีประวัติ</li>`;
    return;
  }

  list.innerHTML = items.map((i) => `
    <li class="history-item"
        data-query="${escapeHtml(i.query)}"
        data-tab="${i.tab}">
      <div>${escapeHtml(i.query)}</div>
      <div class="text-xs text-slate-400">
        ${new Date(i.ts).toLocaleString()}
      </div>
    </li>
  `).join("");

  // ผูก event ให้แต่ละรายการ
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