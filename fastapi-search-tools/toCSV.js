function toCsv(rows, headers) {
  // escape: ห่อด้วย " และ escape " ข้างในเป็น ""
  const esc = (v) => `"${String(v ?? "").replace(/"/g, '""')}"`;

  const lines = [headers.map(esc).join(",")];
  rows.forEach((r) => lines.push(headers.map((h) => esc(r[h])).join(",")));

  return lines.join("\n");
}