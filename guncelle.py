<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Premier Lig İstatistik</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 980px; margin: 2rem auto; padding: 0 1rem; }
    .filtreler { display: flex; flex-wrap: wrap; gap: 10px; margin: 14px 0; }
    input, select { padding: 8px 10px; border: 1px solid #cbd5e1; border-radius: 6px; }
    table { width: 100%; border-collapse: collapse; }
    th, td { border-bottom: 1px solid #e2e8f0; padding: 8px; text-align: left; font-size: 14px; }
    th { background: #f8fafc; }
  </style>
</head>
<body>
  <h1>Premier Lig — Sezonun Tüm Oynanan Maçları</h1>
  <p id="meta">Yükleniyor...</p>
  <div class="filtreler">
    <input id="arama" type="text" placeholder="Takım ara..." />
    <select id="takim"><option value="">Tüm Takımlar</option></select>
    <select id="siralama">
      <option value="desc">En Yeni → En Eski</option>
      <option value="asc">Sezon Başı → Son</option>
    </select>
    <select id="ozel">
      <option value="all">Tüm Maçlar</option>
      <option value="cards">4+ Kart Puanı</option>
      <option value="corners">10+ Korner</option>
    </select>
  </div>
  <table>
    <thead>
      <tr><th>#</th><th>Tarih</th><th>Ev Sahibi</th><th>Skor</th><th>Deplasman</th><th>Korner</th><th>Sarı</th><th>Kırmızı</th></tr>
    </thead>
    <tbody id="tablo"></tbody>
  </table>
  <script>
    let maclar = [];
    const n = v => Number.isFinite(parseFloat(v)) ? parseFloat(v) : 0;
    function ciz() {
      const q = arama.value.toLowerCase().trim(), t = takim.value, o = ozel.value;
      let liste = maclar.filter(m => {
        const h = m.home || "", a = m.away || "";
        if (q && !h.toLowerCase().includes(q) && !a.toLowerCase().includes(q)) return false;
        if (t && h !== t && a !== t) return false;
        if (o === "cards" && (n(m.home_yellow)+n(m.away_yellow)+(n(m.home_red)+n(m.away_red))*2) < 4) return false;
        if (o === "corners" && (n(m.home_corners)+n(m.away_corners)) < 10) return false;
        return true;
      });
      if (siralama.value === "desc") liste = liste.slice().reverse();
      tablo.innerHTML = liste.map((m, i) => `<tr><td>${m.id ?? i+1}</td><td>${m.date||"-"}</td><td>${m.home||"-"}</td><td><strong>${m.score||"-"}</strong></td><td>${m.away||"-"}</td><td>${m.home_corners||"-"}-${m.away_corners||"-"}</td><td>${m.home_yellow||"-"}-${m.away_yellow||"-"}</td><td>${m.home_red||"-"}-${m.away_red||"-"}</td></tr>`).join("");
    }
    fetch("./stats.json?t=" + Date.now()).then(r => r.json()).then(d => {
      maclar = d.matches || d.recent_matches || [];
      meta.textContent = `Oynanan maç: ${maclar.length}`;
      const set = new Set(maclar.flatMap(m => [m.home, m.away]).filter(Boolean));
      [...set].sort().forEach(x => takim.innerHTML += `<option value="${x}">${x}</option>`);
      ciz();
    });
    [arama, takim, siralama, ozel].forEach(e => e.addEventListener("input", ciz));
    [takim, siralama, ozel].forEach(e => e.addEventListener("change", ciz));
  </script>
</body>
</html>
