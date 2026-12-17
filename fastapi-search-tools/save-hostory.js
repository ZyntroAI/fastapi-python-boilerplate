function saveHistoryItem(query, tab = "search") {
  if (!query?.trim()) return;                    // ← กัน query ว่าง
  const items = loadHistory().filter(
    (i) => i.query !== query                       // ← dedupe: ลบของเก่าออกก่อน
  );
  items.unshift({ query, tab, ts: Date.now() });  // ← ใส่ของใหม่ไว้บนสุด
  localStorage.setItem(
    HISTORY_KEY,
    JSON.stringify(items.slice(0, 30))             // ← จำกัด 30 รายการ
  );
  renderHistory();                                 // ← อัปเดต UI ทันที
}