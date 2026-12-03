// Murojaat varaqasi — qo'mitaga keladigan rasmiy shakl (Call markaz murojaati formatida), Donishmand AI orqali.
// Ilova (murojaatchining o'zi), qo'mita paneli (to'liq) va MChJ kabineti (anonim) — bir xil ko'rinishda.
(function () {
  const e = s => String(s ?? "").replace(/[&<>"]/g, m => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[m]));
  const p2 = n => String(n).padStart(2, "0");
  const vaqt = ts => { if (!ts) return "—"; const d = new Date(ts * 1000); return `${p2(d.getDate())}.${p2(d.getMonth() + 1)}.${d.getFullYear()} ${p2(d.getHours())}:${p2(d.getMinutes())}:${p2(d.getSeconds())}`; };
  const CSS = `
.vq{background:#fff;color:#1d2330;font-family:'Noto Sans','DM Sans',Arial,sans-serif;border:1px solid #d9dde3;border-collapse:collapse;width:100%;font-size:14.5px;line-height:1.45}
.vq td{border:1px solid #d9dde3;padding:10px 12px;vertical-align:top}
.vq .hd{font-weight:700;font-size:15.5px;line-height:1.4;width:50%}
.vq .lg{text-align:center}
.vq .n{width:38px;text-align:left}
.vq .k{width:44%}
.vq .mz b{font-weight:700}
.vq .an{color:#6b7280;font-style:italic}
.vq .ok{display:inline-block;margin-top:4px;padding:2px 8px;border-radius:6px;background:#e3f3ea;color:#0b6e4f;font-size:12px;font-weight:600}
.vq-logo{display:inline-flex;align-items:center;gap:12px}
.vq-logo .c{width:74px;height:74px;border-radius:50%;border:3px solid #3b4aa8;padding:3px;box-sizing:border-box}
.vq-logo .c img{width:100%;height:100%;border-radius:50%;object-fit:cover}
.vq-logo .t{font:700 26px/1 Georgia,serif;color:#3b4aa8;text-align:left;letter-spacing:.02em}
.vq-logo .t small{display:block;font:600 13px/1.4 Arial,sans-serif;letter-spacing:.12em;color:#5b66b8;margin-top:4px}
.vq-sha{font-family:monospace;font-size:12px;color:#6b7280;word-break:break-all}
.vq.m{font-size:14px}.vq.m .k2{display:block;font-size:12.5px;color:#6b7280;margin-bottom:3px}
.vq.m .vq-logo .c{width:52px;height:52px}.vq.m .vq-logo .t{font-size:20px}`;
  if (!document.getElementById("vq-css")) { const st = document.createElement("style"); st.id = "vq-css"; st.textContent = CSS; document.head.appendChild(st); }

  function html(c, opt = {}) {
    if (opt.mobil === undefined) opt = { ...opt, mobil: window.innerWidth < 640 };
    const m = c.muallif || {}, an = !!opt.anonim;
    const AN = `<span class="an">Anonim — shaxsiy ma'lumotlar faqat Raqobat qo'mitasida</span>`;
    const b = c.business || {}, a = c.ai || {};
    const rows = [
      ["Murojaat tartib raqami", e(c.code)],
      ["Operator raqami", "Donishmand AI — avtomatik qabul (operator ishtirokisiz)"],
      ["Murojaat tushgan sana va vaqt", vaqt(c.created)],
      ["Tashkilotga kelib tushgan sana va vaqt", vaqt(c.tashkilotga_at || (c.created && c.created + 60))],
      ["Murojaat muallifi F.I.O.", an ? AN : `${e(m.fio || "—")}${m.oneid ? `<br><span class="ok">OneID orqali tasdiqlangan</span>` : ""}`],
      ["Jismoniy yoki yuridik shaxsning manzili", an ? AN : e(m.manzil || "—")],
      ["Murojaatchi jinsi, tug'ilgan yili va bandligi", an ? AN : [m.jinsi, m.tugilgan, m.bandlik].map(x => e(x || "—")).join("<br>")],
      ["Telefon raqami", an ? AN : e(m.telefon || "—")],
      ["Qo'shimcha telefon raqami", an ? AN : e(m.qoshimcha_telefon || "—")],
    ];
    const mazmun = e(c.mazmun || c.text || "");
    const ext = [
      ["Murojaat obyekti (sotuvchi)", b.nom ? `${e(b.nom)}${b.stir ? `<br>STIR: ${e(b.stir)}` : ""}${b.manzil ? `<br>${e(b.manzil)}` : ""}` : "—"],
      ["AI tasnifi (tavsiyaviy)", `${e(c.tur_nomi || a.tur_nomi || c.tur || "—")}<br>Jiddiylik: ${e(c.jiddiylik || "—")}${(a.yo_nalish || []).length ? `<br>Yo'naltirish: ${a.yo_nalish.map(y => e(y.qisqa || y.nomi)).join(", ")}` : ""}${c.ishonch ? ` · ishonch ${Math.round(c.ishonch * 100)}%` : ""}`],
      ["Dalillar", (c.dalillar || []).length ? c.dalillar.map(d => `${e(d.nom || d.fayl)}<br><span class="vq-sha">SHA-256: ${e((d.sha256 || "").slice(0, 32))}…</span>`).join("<br>") : "—"],
    ];
    const logo = (opt.root || "") + "assets/bobo.jpg";
    const LOGO = `<span class="vq-logo"><span class="c"><img src="${logo}" alt=""></span><span class="t">DONISHMAND<small>AI · MUROJAAT</small></span></span>`;
    const HD = "Raqobatni rivojlantirish va iste'molchilar huquqlarini himoya qilish qo'mitasiga Donishmand AI orqali kelib tushgan murojaat";
    if (opt.mobil) {  // telefon: 2 ustun — raqam | nomi + qiymati
      return `<table class="vq m">
        <tr><td colspan="2" class="lg">${LOGO}</td></tr><tr><td colspan="2" class="hd" style="width:auto">${HD}</td></tr>
        ${rows.map((r, i) => `<tr><td class="n">${i + 1}</td><td><span class="k2">${r[0]}</span>${r[1]}</td></tr>`).join("")}
        <tr><td class="n">10</td><td class="mz"><b>Murojaatning qisqacha mazmuni:</b> ${mazmun}</td></tr>
        ${ext.map((r, i) => `<tr><td class="n">${11 + i}</td><td><span class="k2">${r[0]}</span>${r[1]}</td></tr>`).join("")}
      </table>`;
    }
    return `<table class="vq">
      <tr><td colspan="2" class="hd">${HD}</td><td class="lg">${LOGO}</td></tr>
      ${rows.map((r, i) => `<tr><td class="n">${i + 1}</td><td class="k">${r[0]}</td><td>${r[1]}</td></tr>`).join("")}
      <tr><td class="n">10</td><td colspan="2" class="mz"><b>Murojaatning qisqacha mazmuni:</b> ${mazmun}</td></tr>
      ${ext.map((r, i) => `<tr><td class="n">${11 + i}</td><td class="k">${r[0]}</td><td>${r[1]}</td></tr>`).join("")}
    </table>`;
  }

  function print(c, opt = {}) {
    const w = window.open("", "_blank");
    if (!w) return;
    const root = location.origin + "/";
    w.document.write(`<!DOCTYPE html><html><head><meta charset="utf-8"><title>Murojaat ${e(c.code)}</title><style>body{margin:24px}${CSS}@media print{body{margin:0}}</style></head><body>${html(c, { ...opt, root, mobil: false })}<script>window.onload=()=>setTimeout(()=>print(),300)<\/script></body></html>`);
    w.document.close();
  }

  window.Varaqa = { html, print };
})();
