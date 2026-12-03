// Raqobat qo'mitasi monitoring paneli
const $ = s => document.querySelector(s);
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const get = p => fetch(p).then(r => r.json());
const ORG = { SES: ["Sanitariya q.", "t-em", "#0B6E4F"], SOLIQ: ["Soliq q.", "t-blu", "#2F6FB5"], RAQOBAT: ["Raqobat q.", "t-sf", "#E39B2D"], OZSTANDART: ["O'zstandart", "t-vio", "#6B4FB3"] };
const SEV = { past: "t-gr", "o'rta": "t-sf", yuqori: "t-red" };
const ST = { dalil: "Dalil saqlandi", xabar: "Murojaatchiga xabar", yuborildi: "Yuborildi", boshqarmada: "Boshqarmada", organda: "O'rganilmoqda", mchj_javob: "MChJ javob berdi", hal_qilindi: "Hal qilindi", rad_etildi: "Rad etildi" };
const RANG = { qizil: "#D9473A", sariq: "#E3A21A", yashil: "#2E9B62" };
let TAX = null;
const fmt = ts => new Date(ts * 1000).toLocaleString("uz-UZ", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" });
function toast(m) { const e = $("#toast"); e.textContent = m; e.classList.add("on"); setTimeout(() => e.classList.remove("on"), 3000); }

document.querySelectorAll("#side .tb").forEach(b => b.onclick = () => go(b.dataset.tab));
function go(tab) {
  document.querySelectorAll("#side .tb").forEach(b => b.classList.toggle("on", b.dataset.tab === tab));
  ({ home, list, map, alerts, model, laws, narxm })[tab === "narx" ? "narxm" : tab]();
}

async function home() {
  const s = await get("/api/panel/stats");
  $("#an").textContent = s.ogohlantirish;
  const mx = Math.max(...s.kunlik, 1);
  const tot = Object.values(s.organ).reduce((a, b) => a + b, 0);
  const turs = Object.entries(s.tur).sort((a, b) => b[1] - a[1]);
  const tm = Math.max(...turs.map(x => x[1]));
  $("#main").innerHTML = `<div class="h1">Umumiy ko'rinish</div><p class="mut">Iste'molchi murojaatlari — avtomatik tasniflangan va yo'naltirilgan</p>
  <div class="kpis" style="margin-top:16px">
   <div class="card kpi"><small>Jami murojaat</small><b>${s.jami}</b></div><div class="card kpi"><small>Oxirgi 24 soat</small><b>${s.bugun}</b></div>
   <div class="card kpi"><small>Javob berilgan / hal</small><b>${Math.round(100 * s.hal / Math.max(1, s.jami))}%</b></div>
   <div class="card kpi"><small>15 kunlik muddat o'tgan (28-m.)</small><b style="color:var(--cor)">${s.m28_otgan}</b></div><div class="card kpi"><small>Xaridor bahosi (o'rtacha)</small><b>${s.baho ?? "—"} ★</b></div></div>
  <div class="card" style="margin-top:16px;display:flex;gap:28px;align-items:center;flex-wrap:wrap"><div style="flex:1;min-width:300px"><div class="h2">MChJlar reytingi</div>
    <p class="sm mut" style="margin-top:4px">Rang shikoyatlar soniga emas, ularni qanchalik bartaraf etganiga qarab: hal qilish ulushi (45%), muddatida javob (25%), iste'molchi bahosi (30%).</p></div>
    <div class="kpi"><small>Yaxshi</small><b style="color:#2E9B62">${s.reyting.yashil}</b></div><div class="kpi"><small>O'rtacha</small><b style="color:#E3A21A">${s.reyting.sariq}</b></div><div class="kpi"><small>Past</small><b style="color:#D9473A">${s.reyting.qizil}</b></div></div>
  <div class="g2"><div class="card"><div class="h2">Kunlik murojaatlar (14 kun)</div>
    <svg viewBox="0 0 700 220" style="width:100%;margin-top:10px">${s.kunlik.map((v, i) => `<rect x="${i * 50 + 6}" y="${200 - 180 * v / mx}" width="38" height="${180 * v / mx}" rx="6" fill="${i === 13 ? "#0B6E4F" : "#BFE3D0"}"/><text x="${i * 50 + 25}" y="${195 - 180 * v / mx}" text-anchor="middle" font-size="12" font-weight="700" fill="#1D2521">${v}</text>`).join("")}<line x1="0" y1="200" x2="700" y2="200" stroke="#E7DDCB"/></svg></div>
   <div class="card"><div class="h2">Organlar bo'yicha</div>${Object.entries(s.organ).map(([o, v]) => `<div class="hbar"><span><span class="tag ${ORG[o][1]}">${ORG[o][0]}</span></span><div class="bar"><i style="width:${100 * v / tot}%;background:${ORG[o][2]}"></i></div><b>${v}</b></div>`).join("")}
    <div class="h2" style="margin-top:18px">Tumanlar</div>${Object.entries(s.tuman).sort((a, b) => b[1] - a[1]).slice(0, 6).map(([k, v]) => `<div class="hbar"><span>${esc(k)}</span><div class="bar"><i style="width:${100 * v / Math.max(...Object.values(s.tuman))}%"></i></div><b>${v}</b></div>`).join("")}</div></div>
  <div class="card" style="margin-top:16px;display:flex;gap:28px;align-items:center;flex-wrap:wrap"><div style="flex:1;min-width:300px"><div class="h2">Vakolatli organga yuborish nazorati</div>
    <p class="sm mut" style="margin-top:4px">"Jismoniy va yuridik shaxslarning murojaatlari to'g'risida"gi Qonun (O'RQ-445), 25-modda: vakolatiga kirmaydigan murojaat besh kunlik muddatdan kechiktirmay vakolatli organga yuboriladi va murojaatchiga yozma yoki elektron xabar beriladi.</p></div>
    <div class="kpi"><small>Muddatida</small><b style="color:var(--em)">${s.m25.muddatida}</b></div><div class="kpi"><small>Kutilmoqda</small><b>${s.m25.kutilmoqda}</b></div><div class="kpi"><small>Kechikkan</small><b style="color:var(--cor)">${s.m25.kechikkan}</b></div></div>
  <div class="card" style="margin-top:16px"><div class="h2">Muammo turlari</div><div style="columns:2;margin-top:6px">${turs.map(([k, v]) => `<div class="hbar"><span>${esc(TAX.turlar[k] || k)}</span><div class="bar"><i style="width:${100 * v / tm}%;background:#E39B2D"></i></div><b>${v}</b></div>`).join("")}</div></div>`;
}

let F = { organ: "", tur: "", jiddiylik: "", tuman: "", status: "", q: "", business_id: "" };
async function list() {
  const sel = (k, opts) => `<select data-k="${k}"><option value="">${{ organ: "Organ", tur: "Tur", jiddiylik: "Jiddiylik", tuman: "Tuman", status: "Holat" }[k]}: barchasi</option>${opts.map(([v, l]) => `<option value="${esc(v)}" ${F[k] === v ? "selected" : ""}>${esc(l)}</option>`).join("")}</select>`;
  $("#main").innerHTML = `<div class="h1">Murojaatlar</div><div class="flt">${sel("organ", Object.keys(ORG).map(o => [o, ORG[o][0]]))}${sel("tur", Object.entries(TAX.turlar))}${sel("jiddiylik", [["yuqori", "yuqori"], ["o'rta", "o'rta"], ["past", "past"]])}${sel("tuman", TAX.tumanlar.map(x => [x, x]))}${sel("status", Object.entries(ST))}
    <input type="text" placeholder="Matn bo'yicha qidirish" data-k="q" value="${esc(F.q)}" style="flex:1;min-width:200px">${F.business_id ? `<button class="tag t-red" id="clrb">MChJ filtri ✕</button>` : ""}</div><div id="tb"></div>`;
  document.querySelectorAll(".flt [data-k]").forEach(e => e.onchange = () => { F[e.dataset.k] = e.value; rows(); });
  if ($("#clrb")) $("#clrb").onclick = () => { F.business_id = ""; list(); };
  rows();
}
async function rows() {
  const qs = new URLSearchParams(F).toString();
  const items = await get("/api/panel/complaints?" + qs);
  $("#tb").innerHTML = `<div class="sm mut" style="margin-bottom:8px">${items.length} ta natija</div><table><tr><th>№ / vaqt</th><th>Murojaat</th><th>AI yo'naltirish</th><th>Jiddiylik</th><th>MChJ / tuman</th><th>Holat</th></tr>
   ${items.map(c => `<tr class="r" data-id="${c.id}"><td><b>${c.code}</b><br><span class="sm mut">${fmt(c.created)}</span></td>
    <td style="max-width:420px">${esc(c.text.slice(0, 140))}${c.text.length > 140 ? "…" : ""}<br><span class="sm mut">${esc(TAX.turlar[c.tur])}${c.demo ? " · namuna" : ""}</span></td>
    <td>${(c.organlar || []).map(o => `<span class="tag ${ORG[o][1]}">${ORG[o][0]}</span>`).join(" ")}<br><span class="sm mut">ishonch ${Math.round(c.ishonch * 100)}%${c.decision ? " · ✓ inspektor" : ""}</span></td>
    <td><span class="tag ${SEV[c.jiddiylik]}">${c.jiddiylik}</span></td><td>${esc(c.business?.nom || "—")}<br><span class="sm mut">${esc(c.tuman || "")}</span></td><td>${ST[c.status]}</td></tr>`).join("")}</table>`;
  document.querySelectorAll("tr.r").forEach(r => r.onclick = () => drawer(+r.dataset.id, items.find(x => x.id === +r.dataset.id)));
}
function drawer(id, c) {
  const a = c.ai || {};
  const pr = (a.ehtimollar?.organ || []).map(([o, p]) => `<div class="hbar"><span><span class="tag ${ORG[o][1]}">${ORG[o][0]}</span></span><div class="bar"><i style="width:${p * 100}%;background:${ORG[o][2]}"></i></div><b>${Math.round(p * 100)}%</b></div>`).join("");
  $("#drawer").innerHTML = `<div class="row" style="justify-content:space-between"><div class="h2">№ ${c.code}</div><button class="tag t-gr" id="cls">Yopish ✕</button></div>
   <div class="row" style="justify-content:flex-end;margin-top:10px"><button class="tag t-blu" id="vqp" style="padding:8px 12px">🖨 Varaqani chop etish / PDF</button></div>
   <div style="margin-top:8px;overflow-x:auto">${Varaqa.html(c)}</div>
   <div class="row" style="margin-top:10px;flex-wrap:wrap"><span class="tag t-gr">${esc(TAX.turlar[c.tur])}</span><span class="tag ${SEV[c.jiddiylik]}">${c.jiddiylik}</span><span class="tag t-gr">${esc(c.business?.nom || "")}</span></div>
   ${(c.files || []).length ? `<div class="row" style="margin-top:10px">${c.files.map(f => `<a href="/api/uploads/${f}" target="_blank" class="tag t-blu">Dalil</a>`).join("")}</div>` : ""}
   <div class="card" style="margin-top:14px;border:2px solid var(--sf)"><span class="tag t-sf">AI TAVSIYASI</span>
    ${(a.yo_nalish || []).map(y => `<div style="margin-top:8px"><b>${esc(y.nomi)}</b> <span class="sm mut">— ${esc(y.sabab)}</span></div>`).join("")}
    <div class="sm mut" style="margin-top:10px">Organ ehtimollari (model):</div>${pr}
    ${a.kalit_sozlar?.length ? `<div class="sm mut" style="margin-top:6px">Asos: ${a.kalit_sozlar.map(k => `<span class="tag t-gr">${esc(k)}</span>`).join(" ")}</div>` : ""}
    ${a.inson_tekshiruvi ? `<div class="tag t-red" style="margin-top:8px">Past ishonch — inson tekshiruvi tavsiya etiladi</div>` : ""}</div>
   <div class="card" style="margin-top:12px"><div class="stl">Inspektor qarori</div>
    <div class="row" style="margin-top:10px;flex-wrap:wrap">${Object.keys(ORG).map(o => `<button class="tag ${o === c.organ ? ORG[o][1] : "t-gr"} og" data-o="${o}" style="padding:8px 12px">${ORG[o][0]}</button>`).join("")}</div>
    <textarea id="izoh" rows="2" placeholder="Izoh (ixtiyoriy)" style="margin-top:10px"></textarea>
    <div class="grid2" style="margin-top:10px"><button class="btn" id="ok">Tasdiqlash</button><button class="btn sec" id="close">Tasdiqlash va yopish</button></div>
    ${c.decision ? `<div class="sm mut" style="margin-top:8px">Oldingi qaror: ${esc(c.decision.amal)} (${ORG[c.decision.organ]?.[0]})</div>` : ""}</div>
   ${c.korib_muddati ? `<div class="card" style="margin-top:12px"><div class="stl">O'RQ-445, 28-modda · ko'rib chiqish 15 kun</div><div style="margin-top:6px">${c.status === "hal_qilindi" ? `<span class="tag t-em">Hal qilingan</span>` : Date.now() / 1000 > c.korib_muddati ? `<span class="tag t-red">Muddat o'tgan (${fmt(c.korib_muddati)})</span>` : `<span class="tag t-sf">Muddat: ${fmt(c.korib_muddati)}</span>`}</div></div>` : ""}
   ${(c.dalillar || []).length ? `<div class="card" style="margin-top:12px"><div class="stl">Dalillar (SHA-256 bilan muhrlangan)</div>${c.dalillar.map(d => `<div class="kv"><a href="/api/uploads/${d.fayl}" target="_blank">${esc(d.nom || d.fayl)}</a><span class="sm mut">${esc((d.sha256 || "").slice(0, 16))}…</span></div>`).join("")}</div>` : ""}
   ${c.baho ? `<div class="card" style="margin-top:12px"><div class="stl">Iste'molchi bahosi</div><b style="color:#E39B2D;font-size:20px">${"★".repeat(c.baho)}${"☆".repeat(5 - c.baho)}</b> ${esc(c.baho_izoh || "")}</div>` : ""}
   ${c.murojaat ? `<details class="card" style="margin-top:12px"><summary class="stl">Ariza matni (6-modda talablari bo'yicha)</summary><p style="white-space:pre-wrap;font-size:13px;margin-top:8px">${esc(c.murojaat)}</p></details>` : ""}
   ${c.yonaltirish_muddati ? `<div class="card" style="margin-top:12px"><div class="stl">O'RQ-445, 25-modda · 5 kunlik muddat</div><div style="margin-top:6px">${c.yonaltirildi_at ? (c.yonaltirildi_at <= c.yonaltirish_muddati ? `<span class="tag t-em">Muddatida yuborilgan · ${fmt(c.yonaltirildi_at)}</span>` : `<span class="tag t-red">Kechikib yuborilgan · ${fmt(c.yonaltirildi_at)}</span>`) : (Date.now() / 1000 > c.yonaltirish_muddati ? `<span class="tag t-red">Muddat o'tgan!</span>` : `<span class="tag t-sf">Muddat: ${fmt(c.yonaltirish_muddati)}</span>`)}</div></div>` : ""}
   <div class="stl" style="margin-top:16px">Tarix</div>${(c.events || []).map(e => `<div class="kv"><span>${ST[e.status]}<br><span class="sm mut">${esc(e.matn)}</span></span><span class="sm mut">${fmt(e.t)}</span></div>`).join("")}
   ${c.biz_reply ? `<div class="card" style="margin-top:10px"><span class="tag t-em">MChJ javobi</span><p style="margin-top:6px">${esc(c.biz_reply)}</p></div>` : ""}`;
  $("#drawer").classList.add("on");
  let organ = c.organ;
  document.querySelectorAll(".og").forEach(b => b.onclick = () => { organ = b.dataset.o; document.querySelectorAll(".og").forEach(x => x.className = `tag ${x.dataset.o === organ ? ORG[organ][1] : "t-gr"} og`); });
  const send = async yopish => { await fetch(`/api/panel/decision/${id}`, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ organ, yopish, izoh: $("#izoh").value }) }); toast("Qaror saqlandi"); $("#drawer").classList.remove("on"); rows(); };
  $("#ok").onclick = () => send(false); $("#close").onclick = () => send(true); $("#cls").onclick = () => $("#drawer").classList.remove("on");
  $("#vqp").onclick = () => Varaqa.print(c);
}

let LMAP = null;
async function map() {
  const bs = await get("/api/panel/map");
  const cnt = r => bs.filter(b => b.rang === r).length;
  $("#main").innerHTML = `<div class="row" style="justify-content:space-between"><div class="h1">MChJlar xaritasi</div>
   <div class="row"><span class="tag" style="background:#FBE0DA;color:#B4321C">● Past reyting ${cnt("qizil")}</span><span class="tag t-sf">● O'rtacha ${cnt("sariq")}</span><span class="tag t-em">● Yaxshi ${cnt("yashil")}</span></div></div>
   <p class="sm mut" style="margin-top:4px">Rang — shikoyatlarni bartaraf etish darajasi (hal qilish, muddatida javob, xaridor bahosi). Doira hajmi — shikoyatlar soni.</p>
   <div id="pmap" style="margin-top:12px"></div>`;
  const pc = v => v == null ? "—" : Math.round(v * 100) + "%";
  const pop = b => `<b>${esc(b.nom)}</b><br>${esc(b.tuman)} · STIR ${b.stir} (namuna)<br>Reyting: <b>${b.ball ?? "—"}/100</b><br>Hal qilingan: ${pc(b.hal_ulushi)} · muddatida: ${pc(b.muddatida_ulushi)} · baho: ${b.baho ?? "—"}<br>90 kunda ${b.jami} ta shikoyat`;
  if (window.L) {
    LMAP = L.map("pmap").setView([41.30, 69.26], 12);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", { maxZoom: 19, attribution: "© OpenStreetMap" }).addTo(LMAP);
    bs.forEach(b => L.circleMarker([b.lat, b.lng], { radius: 6 + Math.min(10, b.jami / 2), color: "#fff", weight: 2, fillColor: RANG[b.rang], fillOpacity: .9 }).bindPopup(pop(b)).addTo(LMAP));
  } else {
    // xarita kutubxonasi yuklanmasa — sodda SVG ko'rinish
    const x = v => (v - 69.13) / (69.39 - 69.13) * 1000, y = v => (41.39 - v) / (41.39 - 41.18) * 700;
    $("#pmap").innerHTML = `<svg viewBox="0 0 1000 700" style="width:100%;height:100%;background:#F4EFE4;border-radius:18px">${bs.map(b => `<circle cx="${x(b.lng)}" cy="${y(b.lat)}" r="${6 + Math.min(10, b.jami / 2)}" fill="${RANG[b.rang]}" stroke="#fff" stroke-width="2"><title>${esc(b.nom)} — reyting ${b.ball ?? '—'}</title></circle>`).join("")}</svg>`;
  }
}

async function alerts() {
  const al = await get("/api/panel/alerts");
  $("#an").textContent = al.length;
  $("#main").innerHTML = `<div class="h1">Ogohlantirishlar</div><p class="mut">Qoidalar: 24 soatda ≥4 shikoyat · 7 kunda ≥3 yuqori jiddiylik · ≥3 javobsiz murojaat</p>` +
    al.map(a => `<div class="card al" style="margin-top:10px;border-left:6px solid ${a.daraja === "yuqori" ? "#D9473A" : "#E3A21A"}">
     <div style="flex:1"><b>${esc(a.matn)}</b><div class="sm mut">${esc(a.business.tuman)} · ${esc(a.business.soha)} · 30 kunda ${a.stat.soni} ta, xavf balli ${a.stat.ball}</div></div>
     <span class="tag ${a.daraja === "yuqori" ? "t-red" : "t-sf"}">${a.daraja}</span><button class="btn" style="width:auto;padding:10px 16px" data-b="${a.business.id}">Murojaatlar</button></div>`).join("");
  document.querySelectorAll("[data-b]").forEach(b => b.onclick = () => { F = { organ: "", tur: "", jiddiylik: "", tuman: "", status: "", q: "", business_id: b.dataset.b }; go("list"); });
}

async function model() {
  const m = await get("/api/panel/model");
  const nm = { organ: "Organ (yo'naltirish)", tur: "Muammo turi", jiddiylik: "Jiddiylik" };
  const cm = t => { const T = m.tasks[t], n = T.labels.length, mx = Math.max(...T.confusion.flat());
    const lab = l => t === "organ" ? ORG[l][0] : t === "tur" ? (TAX.turlar[l] || l).split(" ")[0] : l;
    return `<div class="cm" style="grid-template-columns:110px repeat(${n},1fr)"><div></div>${T.labels.map(l => `<div style="min-height:24px;color:var(--mut)">${esc(lab(l))}</div>`).join("")}
     ${T.confusion.map((r, i) => `<div style="justify-content:start;color:var(--mut)">${esc(lab(T.labels[i]))}</div>` + r.map((v, j) => `<div style="background:${i === j ? `rgba(11,110,79,${.15 + .85 * v / mx})` : v ? `rgba(217,87,63,${.15 + .6 * v / mx})` : "#F6F2EA"};color:${v / mx > .5 ? "#fff" : "#1D2521"}">${v}</div>`).join("")).join("")}</div>`; };
  $("#main").innerHTML = `<div class="h1">AI model</div><p class="mut">${esc(m.method)} · o'qitish: ${m.n_train} · test: ${m.n_test} (sintetik ma'lumotlar) · ${esc(m.trained_at)}</p>
   <div class="kpis" style="grid-template-columns:repeat(3,1fr);margin-top:14px">${Object.keys(nm).map(t => `<div class="card kpi"><small>${nm[t]}</small><b>${(m.tasks[t].accuracy * 100).toFixed(1)}%</b><span class="sm mut">aniqlik · macro-F1 ${(m.tasks[t].f1_macro * 100).toFixed(1)}%</span></div>`).join("")}</div>
   <div class="g2"><div class="card"><div class="h2">Xatolar matritsasi — organ</div><p class="sm mut">Qator — haqiqiy, ustun — model tavsiyasi (test to'plami)</p><div style="margin-top:10px">${cm("organ")}</div>
     <div class="h2" style="margin-top:20px">Jiddiylik</div><div style="margin-top:10px">${cm("jiddiylik")}</div>
     ${m.tasks.asos ? `<div class="h2" style="margin-top:20px">Mantiqiy tekshiruv (asosli / arzimas / tegishli emas)</div><p class="sm mut">Aniqlik ${(m.tasks.asos.accuracy * 100).toFixed(1)}% — sintetik shablonlar bir-biridan oson ajraladi; real ma'lumotda qayta baholanadi.</p><div style="margin-top:10px">${cm("asos")}</div>` : ""}</div>
    <div class="card"><div class="h2">Jonli sinov</div><p class="sm mut">Murojaat matnini kiriting — model qanday yo'naltirishini ko'ring</p>
     <textarea id="lt" rows="4" style="margin-top:10px">Kecha supermarketdan kolbasa oldim, muddati o'tgan ekan, chek ham berishmadi</textarea><button class="btn" id="lb" style="margin-top:10px">Tasniflash</button><div id="lr"></div>
     <div class="h2" style="margin-top:20px">Ishlash tamoyili</div>
     <ol class="sm" style="margin:8px 0 0 18px;line-height:1.7"><li>Matn normallashtiriladi (kirill → lotin, apostroflar)</li><li>TF-IDF: so'z va belgi n-gramlari (imlo xatolariga chidamli)</li><li>Logistic Regression: organ, tur, jiddiylik ehtimollari</li><li>Qo'shimcha qoidalar: ikkinchi muammo (masalan, chek yo'q → Soliq)</li><li>OCR dalili: yorliqdagi muddat kod bilan solishtiriladi</li><li>Ishonch &lt; 60% → inson tekshiruvi; yakuniy qaror — inspektorda</li></ol></div></div>
   <div class="card" style="margin-top:16px"><div class="h2">Muammo turi — sinflar bo'yicha F1</div><div style="columns:2;margin-top:8px">${Object.entries(m.tasks.tur.per_class).map(([k, v]) => `<div class="hbar"><span>${esc(TAX.turlar[k] || k)}</span><div class="bar"><i style="width:${v.f1 * 100}%"></i></div><b>${(v.f1 * 100).toFixed(0)}%</b></div>`).join("")}</div></div>`;
  $("#lb").onclick = async () => {
    const r = await fetch("/api/classify", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ text: $("#lt").value }) }).then(r => r.json());
    $("#lr").innerHTML = `<div style="margin-top:12px">${r.yo_nalish.map(y => `<div class="route" style="padding:10px"><span class="tag ${ORG[y.organ][1]}">${ORG[y.organ][0]}</span><span>${esc(y.sabab)}</span></div>`).join("")}
     <div class="sm" style="margin-top:8px">Tur: <b>${esc(r.tur_nomi)}</b> · jiddiylik: <span class="tag ${SEV[r.jiddiylik]}">${r.jiddiylik}</span> · ishonch ${Math.round(r.ishonch * 100)}%</div>
     ${r.ehtimollar.organ.map(([o, p]) => `<div class="hbar"><span><span class="tag ${ORG[o][1]}">${ORG[o][0]}</span></span><div class="bar"><i style="width:${p * 100}%;background:${ORG[o][2]}"></i></div><b>${Math.round(p * 100)}%</b></div>`).join("")}
     <div class="sm mut">Asos: ${r.kalit_sozlar.map(k => `<span class="tag t-gr">${esc(k)}</span>`).join(" ")}</div></div>`;
  };
}

async function narxm() {
  const d = await get("/api/panel/narx");
  const som = v => Math.round(v).toLocaleString("ru-RU") + " so'm";
  $("#main").innerHTML = `<div class="h1">Narx monitoringi</div><p class="mut">Iste'molchi cheklaridagi narx referent (cheklangan chakana) narx bilan solishtiriladi. Ro'yxat: ${d.dori_soni.toLocaleString("ru-RU")} ta dori qadog'i.</p>
   <div class="row" style="margin-top:12px;flex-wrap:wrap">${d.kategoriyalar.map(k => `<span class="tag ${k.holat === "faol" ? "t-em" : "t-gr"}" style="padding:8px 12px">${esc(k.nom)} · ${k.holat === "faol" ? "faol" : "tez kunda"}</span>`).join("")}</div>
   <div class="g2"><div class="card"><div class="h2">Dorixonalar — narx oshirish holatlari</div>
     <table style="margin-top:10px"><tr><th>Dorixona</th><th>Holatlar</th><th>O'rtacha oshirish</th><th>Ortiqcha summa</th></tr>
     ${d.dorixonalar.map(r => `<tr><td><b>${esc(r.business?.nom || "—")}</b><br><span class="sm mut">${esc(r.business?.tuman || "")} · namuna</span></td><td><b style="color:${r.n >= 5 ? "var(--cor)" : "inherit"}">${r.n}</b></td><td>+${r.foiz}%</td><td>${som(r.summa)}</td></tr>`).join("")}</table></div>
    <div class="card"><div class="h2">Oxirgi aniqlanganlar</div>${d.oxirgilar.map(r => `<div class="kv"><span><b>${esc(r.nom)}</b><br><span class="sm mut">${esc(r.business?.nom || "")} · ${fmt(r.created)}</span></span>
      <span style="text-align:right"><span class="sm mut">${som(r.referent)} →</span> <b style="color:var(--cor)">${som(r.tolangan)}</b><br><span class="tag t-red">+${r.foiz}%</span></span></div>`).join("")}</div></div>`;
}

async function laws() {
  const d = await get("/api/panel/qonunlar");
  $("#main").innerHTML = `<div class="h1">Qonunlar bazasi</div><p class="mut">Bobo javoblari va huquqiy baho shu yerdagi rasmiy matnlarga (moddama-modda) asoslanadi. Manba: lex.uz.</p>
   <div class="g2"><div class="card"><div class="h2">Yuklangan hujjatlar</div>
     ${d.fayllar.length ? d.fayllar.map(f => `<div class="kv"><span><b>${esc(f.qonun)}</b><br><span class="sm mut">${esc(f.fayl)}${f.url ? ` · <a href="${esc(f.url)}" target="_blank">lex.uz</a>` : ""}</span></span><span>${f.moddalar} modda <button class="tag t-red dl" data-f="${esc(f.fayl)}">✕</button></span></div>`).join("") : `<p class="mut" style="margin-top:8px">Hali yuklanmagan</p>`}
     ${d.holat?.jarayon ? `<p class="sm" style="margin-top:8px"><span class="spin dk" style="width:14px;height:14px"></span> Katalogdagi qonunlar lex.uz dan yuklanmoqda…</p>` : ""}
     ${(d.holat?.xabar || []).map(x => `<div class="sm ${x.startsWith("XATO") ? "" : "mut"}" style="margin-top:4px;${x.startsWith("XATO") ? "color:var(--cor)" : ""}">${esc(x)}</div>`).join("")}
     <div class="h2" style="margin-top:18px">Katalog (data/catalog.json)</div>${(d.katalog || []).map(k => { const ok = d.fayllar.some(f => f.fayl === k.short); return `<div class="kv"><span class="sm"><b>${esc(k.short)}</b> · ${esc(k.nom)}</span><span><span class="tag ${ok ? "t-em" : "t-sf"}">${ok ? "bazada" : "yuklanmagan"}</span> <a class="sm" href="${esc(k.url)}" target="_blank">lex.uz</a></span></div>`; }).join("")}
     <div class="h2" style="margin-top:18px">Tekshirilgan qisqa bayonlar</div>${d.qisqa_bayonlar.map(x => `<div class="kv"><span class="sm">${esc(x.manba)}</span></div>`).join("")}
     <div class="h2" style="margin-top:18px">lex.uz havolasidan yuklash</div>
     <div class="row" style="margin-top:8px"><input type="text" id="lu" placeholder="https://lex.uz/uz/docs/-..." style="flex:1"><button class="btn" id="lb2" style="width:auto;padding:12px 18px">Yuklash</button></div>
     <p class="sm mut" style="margin-top:6px">Havola qo'yilsa, dastur qonunni lex.uz dan o'zi olib, moddalarga ajratadi.</p>
     <label class="up" style="margin-top:16px"><span class="ic" style="background:var(--eml);color:var(--em)">+</span>Qonun matnini yuklash (.txt, .docx, .pdf)<input type="file" id="lf" accept=".txt,.docx,.pdf"></label>
     <p class="sm mut" style="margin-top:6px">Birinchi qator — qonun nomi; moddalar «1-modda. Sarlavha» ko'rinishida bo'lsin.</p></div>
    <div class="card"><div class="h2">Qidiruvni sinash</div><input type="text" id="lq" placeholder="Masalan: sifatsiz tovarni qaytarish" style="margin-top:10px"><div id="lr"></div></div></div>`;
  $("#lb2").onclick = async () => { const b = $("#lb2"); b.disabled = true; b.innerHTML = '<span class="spin"></span>';
    const r = await fetch("/api/panel/qonunlar/lex", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ url: $("#lu").value }) });
    const j = await r.json(); toast(r.ok ? `${j.qonun}: ${j.moddalar} modda yuklandi` : j.detail); laws(); };
  $("#lf").onchange = async e => { const fd = new FormData(); fd.append("file", e.target.files[0]); const r = await fetch("/api/panel/qonunlar", { method: "POST", body: fd }); const j = await r.json(); toast(r.ok ? `${j.qonun}: ${j.moddalar} modda` : j.detail); laws(); };
  document.querySelectorAll(".dl").forEach(b => b.onclick = async () => { await fetch("/api/panel/qonunlar/" + encodeURIComponent(b.dataset.f), { method: "DELETE" }); laws(); });
  $("#lq").onchange = async e => { const r = await get("/api/panel/qonun-sinov?q=" + encodeURIComponent(e.target.value));
    $("#lr").innerHTML = r.map(x => `<div class="card" style="margin-top:10px;padding:12px"><span class="tag t-em">${esc(x.manba)}</span><p class="sm" style="margin-top:6px">${esc(x.matn)}</p></div>`).join("") || `<p class="mut">Topilmadi</p>`; };
}

(async () => { TAX = await get("/api/taxonomy"); home(); get("/api/panel/alerts").then(a => $("#an").textContent = a.length); })();
