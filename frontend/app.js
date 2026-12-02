// Donishmand AI — iste'molchi ilovasi (PWA, vanilla JS)
const $ = (s, el = document) => el.querySelector(s);
const DEVICE = localStorage.getItem("dev") || (() => { const d = crypto.randomUUID(); localStorage.setItem("dev", d); return d; })();
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const I = {
  home: '<path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>', plus: '<path d="M12 5v14M5 12h14"/>',
  list: '<path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/>', shield: '<path d="M12 3l7 3v6c0 4.5-3 7.6-7 9-4-1.4-7-4.5-7-9V6z"/>',
  mic: '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/>', send: '<path d="M22 2L11 13M22 2l-7 20-4-9-9-4z"/>',
  cam: '<path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/>', doc: '<path d="M14 3H6v18h12V7z"/><path d="M14 3v4h4M9 12h6M9 16h6"/>',
  pin: '<path d="M12 22s7-6.2 7-12a7 7 0 0 0-14 0c0 5.8 7 12 7 12z"/><circle cx="12" cy="10" r="2.5"/>', store: '<path d="M3 9l2-5h14l2 5M3 9h18v2a3 3 0 0 1-6 0 3 3 0 0 1-6 0 3 3 0 0 1-6 0zM5 13v8h14v-8"/>',
  check: '<path d="M20 6L9 17l-5-5"/>', back: '<path d="M15 18l-6-6 6-6"/>', dl: '<path d="M12 3v12M7 10l5 5 5-5M5 21h14"/>', alert: '<path d="M12 3L2 20h20z"/><path d="M12 10v4M12 17h.01"/>',
  stop: '<rect x="6" y="6" width="12" height="12" rx="2"/>',
};
const ic = (n, s = 22, w = 2) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round">${I[n]}</svg>`;

// ma'lumot nomlari tarjimasi
const ORG = { SES: ["SES — sanitariya nazorati", "СЭС — санитарный надзор", "SES — sanitary inspection"], SOLIQ: ["Soliq organlari", "Налоговые органы", "Tax authority"],
  RAQOBAT: ["Raqobat qo'mitasi", "Комитет по конкуренции", "Competition Committee"], OZSTANDART: ["O'zstandart agentligi", "Агентство «Узстандарт»", "Uzstandard agency"] };
const TUR = { muddati_otgan: ["Muddati o'tgan mahsulot", "Просроченный товар", "Expired product"], sanitariya: ["Sanitariya buzilishi", "Нарушение санитарии", "Sanitary violation"],
  chek_berilmadi: ["Chek berilmadi", "Не выдан чек", "No receipt"], karta_qabul_qilinmadi: ["Karta qabul qilinmadi", "Не приняли карту", "Card refused"],
  sifatsiz_tovar: ["Sifatsiz tovar", "Некачественный товар", "Defective goods"], pul_qaytarilmadi: ["Pul qaytarilmadi", "Не вернули деньги", "No refund"],
  kafolat_rad: ["Kafolat rad etildi", "Отказ по гарантии", "Warranty refused"], notogri_reklama: ["Noto'g'ri reklama", "Недостоверная реклама", "Misleading ad"],
  narx_farqi: ["Narx farqi", "Разница в цене", "Price mismatch"], yetkazilmadi: ["Yetkazilmadi", "Не доставлено", "Not delivered"],
  tarozi: ["Tarozidan urish", "Обвес", "Short weight"], sertifikatsiz: ["Sertifikatsiz tovar", "Товар без сертификата", "Uncertified goods"] };
const L3 = arr => LANG === "uzc" ? lat2cyr(arr[0]) : arr[{ uz: 0, ru: 1, en: 2 }[LANG]];
const orgName = o => L3(ORG[o] || [o, o, o]);
const turName = k => L3(TUR[k] || [k, k, k]);
const ORG_TAG = { SES: "t-em", SOLIQ: "t-blu", RAQOBAT: "t-sf", OZSTANDART: "t-vio" };
const SEV_TAG = { past: "t-gr", "o'rta": "t-sf", yuqori: "t-red" };

async function api(path, opt = {}) {
  const o = { ...opt, headers: { "x-device": DEVICE, ...(opt.headers || {}) } };
  if (o.json) { o.body = JSON.stringify(o.json); o.method = o.method || "POST"; o.headers["content-type"] = "application/json"; delete o.json; }
  const r = await fetch(path, o);
  if (!r.ok) { let m = r.statusText; try { m = (await r.json()).detail || m } catch (e) { } throw new Error(m); }
  return (r.headers.get("content-type") || "").includes("json") ? r.json() : r.blob();
}
function toast(m) { const e = $("#toast"); e.textContent = m; e.classList.add("on"); clearTimeout(e._t); e._t = setTimeout(() => e.classList.remove("on"), 3200); }
const fmt = ts => new Date(ts * 1000).toLocaleString(LANG === "en" ? "en-GB" : LANG === "ru" ? "ru-RU" : "uz-UZ", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" });

// ---------------------------------------------------------------- shell
function shell() {
  $("#brandSub").textContent = t("brand_sub");
  $("#langs").innerHTML = LANGS.map(([k, l]) => `<button class="${k === LANG ? "on" : ""}" data-l="${k}">${l}</button>`).join("");
  $("#langs").onclick = e => { const l = e.target.dataset.l; if (!l) return; LANG = l; localStorage.setItem("lang", l); document.documentElement.lang = l === "uzc" ? "uz-Cyrl" : l; route(); };
  const h = location.hash || "#home";
  const items = [["#home", "home", "nav_home"], ["#new", "plus", "nav_new"], ["#my", "list", "nav_my"], ["#rights", "shield", "nav_rights"]];
  $("#nav").innerHTML = items.map(([href, i, k]) => href === "#new"
    ? `<a href="${href}" class="plus ${h.startsWith(href) ? "on" : ""}"><span class="pc">${ic(i, 26, 2.4)}</span>${t(k)}</a>`
    : `<a href="${href}" class="${h.startsWith(href) || (href === "#my" && h.startsWith("#c/")) ? "on" : ""}">${ic(i)}${t(k)}</a>`).join("");
}
function route() {
  shell(); stopSpeak();
  const h = location.hash || "#home";
  if (h.startsWith("#new")) return wizard();
  if (h.startsWith("#my")) return myList();
  if (h.startsWith("#c/")) return detail(+h.slice(3));
  if (h.startsWith("#rights")) return rights();
  return home();
}
window.addEventListener("hashchange", route);

// ---------------------------------------------------------------- ovoz
let rec = null;
// VoiceLab WAV qabul qiladi: brauzer yozgan webm/ogg ni 16 kHz mono WAV ga o'giramiz
async function toWav(blob) {
  const ctx = new (window.AudioContext || window.webkitAudioContext)();
  const buf = await ctx.decodeAudioData(await blob.arrayBuffer()); ctx.close();
  const sr = 16000, ch = buf.getChannelData(0), ratio = buf.sampleRate / sr, n = Math.floor(ch.length / ratio);
  let peak = 0; for (let i = 0; i < ch.length; i++) peak = Math.max(peak, Math.abs(ch[i]));
  const gain = peak > 0.001 ? Math.min(20, 0.9 / peak) : 1; // past ovozni kuchaytirish
  const pcm = new Int16Array(n);
  for (let i = 0; i < n; i++) { const v = Math.max(-1, Math.min(1, ch[Math.floor(i * ratio)] * gain)); pcm[i] = v < 0 ? v * 0x8000 : v * 0x7fff; }
  const out = new DataView(new ArrayBuffer(44 + n * 2)), w = (o, str) => [...str].forEach((c, i) => out.setUint8(o + i, c.charCodeAt(0)));
  w(0, "RIFF"); out.setUint32(4, 36 + n * 2, true); w(8, "WAVE"); w(12, "fmt "); out.setUint32(16, 16, true); out.setUint16(20, 1, true); out.setUint16(22, 1, true);
  out.setUint32(24, sr, true); out.setUint32(28, sr * 2, true); out.setUint16(32, 2, true); out.setUint16(34, 16, true); w(36, "data"); out.setUint32(40, n * 2, true);
  pcm.forEach((v, i) => out.setInt16(44 + i * 2, v, true));
  const b = new Blob([out], { type: "audio/wav" }); b.dur = n / sr; b.peak = peak;
  return b;
}
// zaxira: brauzerning o'z nutq tanish xizmati (Chrome/Edge)
let BROWSER_STT = sessionStorage.getItem("bstt") === "1";
function browserSTT(btn, onText) {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) return false;
  const r = new SR(); r.lang = { uz: "uz-UZ", uzc: "uz-UZ", ru: "ru-RU", en: "en-US" }[LANG]; r.interimResults = false;
  btn.classList.add("rec"); btn.innerHTML = ic("stop", 26);
  r.onresult = e => onText(e.results[0][0].transcript);
  r.onerror = e => toast("Mikrofon: " + e.error);
  r.onend = () => { btn.classList.remove("rec"); btn.innerHTML = ic("mic", 28); rec = null; };
  rec = { stop: () => r.stop() }; r.start(); return true;
}
async function recordToggle(btn, onText) {
  if (rec) { rec.stop(); return; }
  if (BROWSER_STT && browserSTT(btn, onText)) return;
  let stream;
  try { stream = await navigator.mediaDevices.getUserMedia({ audio: { channelCount: 1, echoCancellation: true, noiseSuppression: true, autoGainControl: true } }); }
  catch (e) { toast("Mikrofonga ruxsat berilmadi"); return; }
  const chunks = [], mr = new MediaRecorder(stream);
  mr.ondataavailable = e => chunks.push(e.data);
  mr.onstop = async () => {
    stream.getTracks().forEach(x => x.stop()); rec = null; btn.classList.remove("rec"); btn.innerHTML = ic("mic", 28);
    btn.innerHTML = '<span class="spin"></span>';
    try {
      const wav = await toWav(new Blob(chunks, { type: mr.mimeType || "audio/webm" }));
      if (wav.dur < 0.8) throw new Error("Juda qisqa — tugmani bosib, gapirib bo'lgach yana bosing");
      if (wav.peak < 0.01) throw new Error("Mikrofondan ovoz kelmadi — Windows sozlamalarida mikrofonni tekshiring");
      const fd = new FormData(); fd.append("audio", wav, "ovoz.wav"); fd.append("lang", LANG === "uzc" ? "uz" : LANG);
      const r = await api("/api/stt", { method: "POST", body: fd }); onText(r.text || "");
    } catch (e) {
      if (/sozlanmagan/.test(e.message)) toast(t("voice_off"));
      else if (/VoiceLab|tanib/.test(e.message) && (window.SpeechRecognition || window.webkitSpeechRecognition)) {
        BROWSER_STT = true; sessionStorage.setItem("bstt", "1"); toast("Server ovozni tanimadi — endi brauzer orqali taniymiz, qayta ayting");
      } else toast(e.message);
    }
    btn.innerHTML = ic("mic", 28);
  };
  mr.start(); rec = mr; btn.classList.add("rec"); btn.innerHTML = ic("stop", 26);
}
let audio = null, speakTimer = null;
function setSpeaking(on) { document.querySelectorAll(".bobo").forEach(b => b.classList.toggle("speaking", on)); }
function stopSpeak() { if (audio) { audio.pause(); audio = null; } clearTimeout(speakTimer); setSpeaking(false); }
async function speak(text) {
  stopSpeak();
  try {
    const blob = await api("/api/tts", { json: { text, lang: LANG } });
    audio = new Audio(URL.createObjectURL(blob));
    audio.onplay = () => setSpeaking(true); audio.onended = audio.onpause = () => setSpeaking(false);
    await audio.play();
  } catch (e) {
    // ovoz xizmati bo'lmasa ham bobo "gapiradi" (matn o'qilish vaqti)
    setSpeaking(true); speakTimer = setTimeout(() => setSpeaking(false), Math.min(12000, 600 + text.length * 55));
  }
}

// ---------------------------------------------------------------- bosh sahifa
let CHAT = JSON.parse(sessionStorage.getItem("chat") || "[]");
function boboHTML(size = 200) {
  return `<div class="av bobo" style="width:${size}px;height:${size}px"><video class="idle" src="assets/bobo_idle.mp4" poster="assets/bobo.jpg" autoplay muted loop playsinline></video><video class="talk" src="assets/bobo_talk.mp4" autoplay muted loop playsinline></video></div>`;
}
function home() {
  $("#view").innerHTML = `
  <div class="hero">${boboHTML()}
    <div class="h1">${t("hello")}</div><p class="mut" style="margin-top:8px">${t("hello_sub")}</p></div>
  <div class="micbar"><button class="mic" id="mic">${ic("mic", 28)}</button>
    <form class="ask" id="ask"><input id="q" placeholder="${t("ask_ph")}" autocomplete="off"><button>${ic("send", 20)}</button></form></div>
  <div class="chips">${["q1", "q2", "q3", "q4"].map(k => `<button class="chip" data-q="${esc(t(k))}">${t(k)}</button>`).join("")}</div>
  <div class="chat" id="chat"></div>
  <a href="#new" class="btn ghost" style="margin-top:16px;text-decoration:none">${ic("plus", 20)} ${t("file_complaint")}</a>`;
  drawChat();
  $("#ask").onsubmit = e => { e.preventDefault(); const v = $("#q").value.trim(); if (v) { $("#q").value = ""; ask(v); } };
  $(".chips").onclick = e => { const q = e.target.dataset.q; if (q) ask(q); };
  $("#mic").onclick = () => recordToggle($("#mic"), txt => txt && ask(txt));
}
function drawChat(typing) {
  const el = $("#chat"); if (!el) return;
  el.innerHTML = CHAT.map((m, i) => m.role === "user" ? `<div class="ub">${esc(m.content)}</div>` :
    `<div class="bb">${esc(m.content)}
      ${m.manbalar?.length ? `<div class="src">${m.manbalar.slice(0, 2).map(s => `<span class="tag t-gr" title="${esc(s.manba)}">${t("legal")}: ${esc(tx(s.qisqa || s.manba))} — ${esc(tx(s.nom))}</span>`).join("")}</div>` : ""}
      ${m.link ? `<div class="cta"><a class="btn" href="#c/${m.link}" style="text-decoration:none">${t("timeline")}</a></div>` : ""}
      ${m.taklif && !m.sent ? claimCard(m, i) : ""}
      <div class="sm mut" style="margin-top:6px">${t("advisory")}</div></div>`).join("") + (typing ? `<div class="bb typing"><span></span><span></span><span></span></div>` : "");
  el.querySelectorAll(".cc").forEach(bindClaim);
  window.scrollTo({ top: document.body.scrollHeight, behavior: "smooth" });
}
// chat ichidagi ariza kartasi: matn, yo'nalish, yaqin MChJ, ixtiyoriy rasm — bir bosishda yuborish
function claimCard(m, i) {
  const tk = m.taklif;
  return `<div class="card cc" data-i="${i}" style="margin-top:10px;padding:12px;border:2px solid var(--em)">
    <div class="stl">${t("chat_claim")}</div>
    <div class="row" style="flex-wrap:wrap;margin-top:8px">${tk.yo_nalish.map(y => `<span class="tag ${ORG_TAG[y.organ]}">${orgName(y.organ)}</span>`).join("")}<span class="tag ${SEV_TAG[tk.jiddiylik] || "t-gr"}">${t("sev_" + (tk.jiddiylik || "o'rta"))}</span></div>
    <textarea class="cct" rows="3" style="margin-top:8px">${esc(tk.matn)}</textarea>
    <select class="ccs" style="margin-top:8px"><option value="">${t("pick_store")}…</option></select>
    <label class="up" style="margin-top:8px;padding:10px"><span class="ic" style="background:var(--eml);color:var(--em);width:36px;height:36px">${ic("cam", 18)}</span><span class="ccf">${t("attach")}</span><input type="file" accept="image/*,application/pdf" class="ccu"></label>
    ${tk.yo_nalish.some(y => y.organ !== "RAQOBAT") ? `<div class="sm mut" style="margin-top:8px">${t("art25")}</div>` : ""}
    <button class="btn ccb" style="margin-top:10px">${ic("send", 18)} ${t("claim_send")}</button>
    <a href="#new" class="sm" style="display:block;text-align:center;margin-top:8px;color:var(--em)" data-more="1">${t("more_detail")}</a></div>`;
}
function bindClaim(card) {
  const m = CHAT[+card.dataset.i], st = m._st || (m._st = { files: [], ocr: null, near: [] });
  const sel = card.querySelector(".ccs");
  const fill = () => { sel.innerHTML = `<option value="">${t("pick_store")}…</option>` + st.near.map(b => `<option value="${b.id}" ${st.biz === b.id ? "selected" : ""}>${esc(b.nom)} · ${b.masofa} ${t("m")}</option>`).join(""); };
  if (st.near.length) fill(); else {
    const go = async (la, lo) => { st.lat = la; st.lng = lo; st.near = await api(`/api/businesses/near?lat=${la}&lng=${lo}`); st.biz = st.near[0]?.id; fill(); };
    const demo = () => go(41.2770, 69.2050);
    if (navigator.geolocation) navigator.geolocation.getCurrentPosition(p => { const { latitude: la, longitude: lo } = p.coords; (la < 41.15 || la > 41.42 || lo < 69.1 || lo > 69.45) ? demo() : go(la, lo); }, demo, { timeout: 5000 }); else demo();
  }
  sel.onchange = () => st.biz = +sel.value || null;
  card.querySelector("[data-more]").onclick = () => sessionStorage.setItem("draft", card.querySelector(".cct").value);
  card.querySelector(".ccu").onchange = async e => {
    const f = e.target.files[0]; if (!f) return; card.querySelector(".ccf").innerHTML = `<span class="spin dk"></span> ${t("reading")}`;
    const fd = new FormData(); fd.append("file", f);
    try { const r = await api("/api/ocr", { method: "POST", body: fd }); st.files.push(r.fayl); if (r.ocr?.ok) st.ocr = r.ocr;
      card.querySelector(".ccf").textContent = `✓ ${f.name}` + (r.ocr?.muddati_otgan ? ` · ${t("expired")}` : ""); } catch (err) { toast(err.message); card.querySelector(".ccf").textContent = t("attach"); }
  };
  card.querySelector(".ccb").onclick = async () => {
    const b = card.querySelector(".ccb"); b.disabled = true; b.innerHTML = '<span class="spin"></span>';
    try {
      const text = card.querySelector(".cct").value.trim();
      const pv = await api("/api/complaints/preview", { json: { text, ocr: st.ocr, business_id: st.biz, files: st.files } });
      const c = await api("/api/complaints", { json: { text, ocr: st.ocr, files: st.files, business_id: st.biz, lat: st.lat, lng: st.lng, talabnoma: pv.talabnoma, lang: LANG } });
      m.sent = true; delete m._st;
      const msg = `${t("claim_sent")}: № ${c.code}. ${c.ai.yo_nalish.map(y => orgName(y.organ)).join(", ")}.` + (c.ai.yo_nalish.some(y => y.organ !== "RAQOBAT") ? ` ${t("art25")}.` : "");
      CHAT.push({ role: "assistant", content: msg, link: c.id }); speak(msg);
      sessionStorage.setItem("chat", JSON.stringify(CHAT.slice(-20).map(x => { const y = { ...x }; delete y._st; return y; }))); drawChat();
    } catch (e) { toast(e.message); b.disabled = false; b.textContent = t("claim_send"); }
  };
}
async function ask(q) {
  CHAT.push({ role: "user", content: q }); drawChat(true);
  try {
    const r = await api("/api/chat", { json: { messages: CHAT.map(m => ({ role: m.role, content: m.content })), lang: LANG } });
    CHAT.push({ role: "assistant", content: r.javob, manbalar: r.manbalar, taklif: r.murojaat_taklifi });
    speak(r.javob);
  } catch (e) { CHAT.push({ role: "assistant", content: "⚠ " + e.message }); }
  sessionStorage.setItem("chat", JSON.stringify(CHAT.slice(-20).map(x => { const y = { ...x }; delete y._st; return y; }))); drawChat();
}

// ---------------------------------------------------------------- murojaat (4 qadam)
let W = null;
function wizard() {
  if (!W) W = { step: 1, text: sessionStorage.getItem("draft") || "", files: [], ocr: null, ocrList: [], lat: null, lng: null, biz: null, near: [], preview: null };
  sessionStorage.removeItem("draft");
  const st = W.step;
  const head = `<div class="row" style="justify-content:space-between"><div class="h2">${t("w_title")}</div><span class="tag t-gr">${st}/4</span></div>
    <div class="steps">${[1, 2, 3, 4].map(i => `<i class="${i <= st ? "on" : ""}"></i>`).join("")}</div>
    <div class="stl">${t("s" + st)}</div>`;
  const nav = (nextLbl = t("next"), dis = false) => `<div class="grid2" style="margin-top:18px">${st > 1 ? `<button class="btn sec" id="bk">${t("back")}</button>` : "<span></span>"}<button class="btn" id="nx" ${dis ? "disabled" : ""}>${nextLbl}</button></div>`;
  if (st === 1) {
    $("#view").innerHTML = head + `<textarea id="tx" rows="6" style="margin-top:10px" placeholder="${t("s1_ph")}">${esc(W.text)}</textarea>
      <div class="row" style="margin-top:12px"><button class="mic" id="mic">${ic("mic", 28)}</button><span class="mut">${t("or_speak")}</span></div>` + nav();
    $("#mic").onclick = () => recordToggle($("#mic"), txt => { $("#tx").value = ($("#tx").value + " " + txt).trim(); });
    $("#nx").onclick = () => { W.text = $("#tx").value.trim(); if (W.text.length < 5) return toast(t("need_text")); W.step = 2; wizard(); };
  }
  if (st === 2) {
    $("#view").innerHTML = head + `
      <label class="up"><span class="ic" style="background:var(--eml);color:var(--em)">${ic("cam")}</span>${t("photo_label")}<input type="file" accept="image/*" capture="environment" id="f1"></label>
      <label class="up"><span class="ic" style="background:var(--sfl);color:#9A5B07">${ic("doc")}</span>${t("upload_doc")}<input type="file" accept="image/*,application/pdf" id="f2"></label>
      <div id="evs">${W.ocrList.map(evHTML).join("")}</div>` + nav(W.files.length ? t("next") : t("skip"));
    ["#f1", "#f2"].forEach(id => $(id).onchange = e => e.target.files[0] && upload(e.target.files[0]));
    bindManual();
    $("#bk").onclick = () => { W.step = 1; wizard(); }; $("#nx").onclick = () => { W.step = 3; wizard(); };
  }
  if (st === 3) {
    $("#view").innerHTML = head + `<button class="btn ghost" id="loc" style="margin-top:10px">${ic("pin", 20)} ${t("locate")}</button>
      <div id="map"></div><div id="locNote" class="sm mut" style="margin-top:6px"></div><div id="stores"></div>` + nav(t("next"), !W.biz);
    initMap(); drawStores();
    $("#loc").onclick = locate; if (!W.near.length) locate();
    $("#bk").onclick = () => { W.step = 2; wizard(); }; $("#nx").onclick = () => { if (!W.biz) return toast(t("pick_store")); W.step = 4; wizard(); };
  }
  if (st === 4) {
    $("#view").innerHTML = head + `<div id="res" style="text-align:center;padding:40px"><span class="spin dk"></span></div>`;
    api("/api/complaints/preview", { json: { text: W.text, ocr: W.ocr, business_id: W.biz?.id, files: W.files } }).then(p => { W.preview = p; drawResult(head, nav); })
      .catch(e => toast(e.message));
  }
}
function evHTML(e) {
  const o = e.ocr || {};
  const img = /\.(jpg|jpeg|png|webp|heic)$/i.test(e.fayl) ? `<img src="/api/uploads/${e.fayl}">` : `<div class="up" style="margin:0;width:64px;height:64px;justify-content:center">${ic("doc")}</div>`;
  let body;
  if (o.ok) {
    const exp = o.muddati_otgan === true ? `<span class="tag t-red">${t("expired")} · ${o.necha_kun} ${t("days_ago")}</span>` : o.muddati_otgan === false ? `<span class="tag t-em">${t("valid")}</span>` : "";
    body = `<b>${esc(o.mahsulot || o.turi || "")}</b> ${exp}
      ${o.yaroqlilik_muddati ? `<div class="kv"><span>${t("exp_date")}</span><b>${esc(o.yaroqlilik_muddati)}</b></div>` : ""}
      ${o.sotuvchi ? `<div class="kv"><span>MChJ</span><b>${esc(o.sotuvchi)}</b></div>` : ""}${o.stir ? `<div class="kv"><span>STIR</span><b>${esc(o.stir)}</b></div>` : ""}
      ${o.summa ? `<div class="kv"><span>Σ</span><b>${esc(o.summa)}</b></div>` : ""}${o.fiskal === false ? `<span class="tag t-red">${t("no_receipt")}</span>` : ""}
      ${o.izoh ? `<div class="sm mut">${esc(o.izoh)}</div>` : ""}`;
  } else if (e.loading) body = `<span class="spin dk"></span> <span class="mut">${t("reading")}</span>`;
  else body = `<div class="sm mut">${t("ocr_fail")}</div><div class="row" style="margin-top:8px"><input type="date" data-f="${e.fayl}" class="md"><button class="tag t-em mdb" data-f="${e.fayl}">${t("check")}</button></div>
      <label class="row sm" style="margin-top:8px"><input type="checkbox" class="mfc" data-f="${e.fayl}"> ${t("no_receipt")}</label>`;
  return `<div class="card ev" style="padding:12px">${img}<div style="flex:1;min-width:0">${body}</div></div>`;
}
function bindManual() {
  document.querySelectorAll(".mdb").forEach(b => b.onclick = async () => {
    const f = b.dataset.f, d = $(`.md[data-f="${f}"]`).value, nf = $(`.mfc[data-f="${f}"]`).checked;
    const r = await api("/api/ocr/manual", { json: { yaroqlilik_muddati: d || null, turi: nf ? "chek" : "yorliq", fiskal: nf ? false : null } });
    const e = W.ocrList.find(x => x.fayl === f); e.ocr = r; mergeOcr(); $("#evs").innerHTML = W.ocrList.map(evHTML).join(""); bindManual();
  });
}
function mergeOcr() {
  const m = {}; W.ocrList.forEach(e => { if (e.ocr?.ok) { if (e.ocr.muddati_otgan) { m.muddati_otgan = true; m.necha_kun = e.ocr.necha_kun; m.yaroqlilik_muddati = e.ocr.yaroqlilik_muddati; }
    if (e.ocr.turi === "chek") { m.turi = "chek"; m.fiskal = e.ocr.fiskal; } if (e.ocr.stir) m.stir = e.ocr.stir; } });
  W.ocr = Object.keys(m).length ? m : null;
}
async function upload(file) {
  const tmp = { fayl: file.name, loading: true }; W.ocrList.push(tmp); $("#evs").innerHTML = W.ocrList.map(evHTML).join("");
  const fd = new FormData(); fd.append("file", file);
  try {
    const r = await api("/api/ocr", { method: "POST", body: fd });
    Object.assign(tmp, r, { loading: false }); W.files.push(r.fayl); mergeOcr();
  } catch (e) { toast(e.message); W.ocrList.pop(); }
  if ($("#evs")) { $("#evs").innerHTML = W.ocrList.map(evHTML).join(""); bindManual(); $("#nx").textContent = t("next"); }
}
let MAP = null, mk = [];
function initMap() {
  if (!window.L) return;
  MAP = L.map("map", { zoomControl: false, attributionControl: false }).setView([W.lat || 41.2768, W.lng || 69.2049], 15);
  L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", { maxZoom: 19 }).addTo(MAP);
}
function drawStores() {
  $("#stores").innerHTML = W.near.length ? `<div class="stl" style="margin-top:14px">${t("near_title")}</div>` + W.near.map(b => `
    <button class="store ${W.biz?.id === b.id ? "on" : ""}" data-id="${b.id}"><span class="ic">${ic("store")}</span>
      <span style="flex:1"><b>${esc(b.nom)}</b><br><span class="sm mut">${esc(tx(b.tuman))} · ${b.masofa} ${t("m")} · STIR ${b.stir}</span></span><span class="tag t-gr">${t("sample")}</span></button>`).join("") : "";
  document.querySelectorAll(".store").forEach(s => s.onclick = () => { W.biz = W.near.find(b => b.id === +s.dataset.id); drawStores(); $("#nx").disabled = false; focusBiz(); });
  if (MAP) { mk.forEach(m => m.remove()); mk = W.near.map(b => L.circleMarker([b.lat, b.lng], { radius: W.biz?.id === b.id ? 10 : 7, color: "#fff", weight: 2, fillColor: W.biz?.id === b.id ? "#0B6E4F" : "#B9AC93", fillOpacity: 1 }).addTo(MAP));
    if (W.lat) mk.push(L.circleMarker([W.lat, W.lng], { radius: 8, color: "#fff", weight: 3, fillColor: "#2F6FB5", fillOpacity: 1 }).addTo(MAP)); }
}
function focusBiz() { if (MAP && W.biz) MAP.flyTo([W.biz.lat, W.biz.lng], 16, { duration: .6 }); }
async function locate() {
  const go = async (lat, lng, demo) => {
    W.lat = lat; W.lng = lng; $("#locNote").textContent = demo ? t("demo_loc") : "";
    W.near = await api(`/api/businesses/near?lat=${lat}&lng=${lng}`); if (!W.biz) W.biz = W.near[0];
    if (MAP) MAP.setView([lat, lng], 15); drawStores(); $("#nx").disabled = !W.biz;
  };
  if (!navigator.geolocation) return go(41.2770, 69.2050, true);
  navigator.geolocation.getCurrentPosition(p => {
    const { latitude: la, longitude: lo } = p.coords;
    // Toshkentdan tashqarida bo'lsa (demo ma'lumotlar faqat Toshkent uchun) — Chilonzor
    if (la < 41.15 || la > 41.42 || lo < 69.1 || lo > 69.45) go(41.2770, 69.2050, true); else go(la, lo, false);
  }, () => go(41.2770, 69.2050, true), { timeout: 6000 });
}
function drawResult(head, nav) {
  const p = W.preview, a = p.ai;
  $("#view").innerHTML = head + `
    <div class="sm mut" style="margin-top:6px">${t("routing")}</div>
    ${a.yo_nalish.map(y => `<div class="route"><span class="tag ${ORG_TAG[y.organ]}" style="font-size:14px">${esc(y.qisqa)}</span><div><div class="o">${orgName(y.organ)}</div><div class="sm mut">${turName(Object.keys(TUR).find(k => TUR[k][0] === y.sabab) || "") || esc(y.sabab)}</div></div></div>`).join("")}
    <div class="card" style="margin-top:12px">
      <div class="kv"><span>${t("type")}</span><b>${turName(a.tur)}</b></div>
      <div class="kv"><span>${t("severity")}</span><span class="tag ${SEV_TAG[a.jiddiylik]}">${t("sev_" + a.jiddiylik)}</span></div>
      <div class="kv"><span>${t("confidence")}</span><span style="flex:1;max-width:160px"><div class="bar"><i style="width:${Math.round(a.ishonch * 100)}%"></i></div></span><b>${Math.round(a.ishonch * 100)}%</b></div>
      ${a.kalit_sozlar?.length ? `<div class="kv"><span>${t("keywords")}</span><span>${a.kalit_sozlar.map(k => `<span class="tag t-gr">${esc(k)}</span>`).join(" ")}</span></div>` : ""}
      <div class="kv"><span>MChJ</span><b>${esc(W.biz?.nom || "—")}</b></div>
      <div class="sm mut" style="margin-top:8px">${ic("alert", 14)} ${t("human")}</div>
    </div>
    <div class="stl" style="margin-top:16px">${t("claim")}</div>
    <textarea id="claim" class="claim" style="margin-top:8px">${esc(tx(p.talabnoma))}</textarea>
    <button class="btn sec" id="dlc" style="margin-top:8px">${ic("dl", 18)} ${t("download")} (.txt)</button>` + nav(`${ic("send", 18)} ${t("send")}`);
  $("#bk").onclick = () => { W.step = 3; wizard(); };
  $("#dlc").onclick = () => { const b = new Blob([$("#claim").value], { type: "text/plain;charset=utf-8" }); const u = URL.createObjectURL(b); const x = document.createElement("a"); x.href = u; x.download = "talabnoma.txt"; x.click(); };
  $("#nx").onclick = async () => {
    $("#nx").disabled = true; $("#nx").innerHTML = '<span class="spin"></span>';
    try {
      const c = await api("/api/complaints", { json: { text: W.text, ocr: W.ocr, files: W.files, business_id: W.biz?.id, lat: W.lat, lng: W.lng, talabnoma: $("#claim").value, lang: LANG } });
      W = null;
      $("#view").innerHTML = `<div class="ok"><div class="c">${ic("check", 44, 3)}</div><div class="h1">${t("sent")}</div><p class="mut" style="margin-top:8px">${t("sent_sub")}</p>
        <div class="tag t-gr" style="margin-top:12px">№ ${c.code}</div></div><a class="btn" href="#c/${c.id}" style="text-decoration:none">${t("timeline")}</a>`;
    } catch (e) { toast(e.message); $("#nx").disabled = false; $("#nx").textContent = t("send"); }
  };
}

// ---------------------------------------------------------------- murojaatlarim
const ST_TAG = { xabar: "t-blu", yuborildi: "t-gr", boshqarmada: "t-blu", organda: "t-sf", mchj_javob: "t-em", hal_qilindi: "t-em", rad_etildi: "t-red" };
async function myList() {
  $("#view").innerHTML = `<div class="h2">${t("nav_my")}</div><div id="ls"><div style="text-align:center;padding:30px"><span class="spin dk"></span></div></div>`;
  const items = await api("/api/my");
  $("#ls").innerHTML = items.length ? items.map(c => `<a class="card item" href="#c/${c.id}">
      <div class="row" style="justify-content:space-between"><span class="tag t-gr">№ ${c.code}</span><span class="tag ${ST_TAG[c.status]}">${t("st_" + c.status)}</span></div>
      <div style="margin-top:8px;font-weight:600">${esc(c.text.slice(0, 110))}${c.text.length > 110 ? "…" : ""}</div>
      <div class="row sm mut" style="margin-top:8px;flex-wrap:wrap">${(c.organlar || []).map(o => `<span class="tag ${ORG_TAG[o]}">${orgName(o)}</span>`).join("")} · ${fmt(c.created)}</div></a>`).join("")
    : `<div class="card" style="text-align:center;margin-top:12px"><p class="mut">${t("empty_my")}</p><a class="btn" href="#new" style="margin-top:12px;text-decoration:none">${t("file_complaint")}</a></div>`;
}
async function detail(id) {
  $("#view").innerHTML = `<div style="text-align:center;padding:30px"><span class="spin dk"></span></div>`;
  const c = await api("/api/complaints/" + id);
  const order = ["yuborildi", "boshqarmada", "organda", "mchj_javob", "hal_qilindi"];
  $("#view").innerHTML = `<a href="#my" class="row mut" style="text-decoration:none">${ic("back", 18)} ${t("nav_my")}</a>
    <div class="row" style="justify-content:space-between;margin-top:10px"><div class="h2">№ ${c.code}</div><span class="tag ${ST_TAG[c.status]}">${t("st_" + c.status)}</span></div>
    <div class="card" style="margin-top:12px"><div>${esc(c.text)}</div>
      <div class="row" style="margin-top:10px;flex-wrap:wrap">${(c.organlar || []).map(o => `<span class="tag ${ORG_TAG[o]}">${orgName(o)}</span>`).join("")}<span class="tag ${SEV_TAG[c.jiddiylik]}">${t("sev_" + c.jiddiylik)}</span></div>
      ${c.business ? `<div class="sm mut" style="margin-top:8px">${ic("store", 14)} ${esc(c.business.nom)} · ${esc(tx(c.business.tuman))}</div>` : ""}
      ${(c.files || []).length ? `<div class="row" style="margin-top:10px">${c.files.map(f => /\.(jpg|jpeg|png|webp)$/i.test(f) ? `<img src="/api/uploads/${f}" style="width:64px;height:64px;border-radius:12px;object-fit:cover">` : `<a class="tag t-gr" href="/api/uploads/${f}" target="_blank">PDF</a>`).join("")}</div>` : ""}</div>
    ${c.biz_reply ? `<div class="card" style="margin-top:12px;border:2px solid var(--em)"><span class="tag t-em">${t("biz_answer")}</span><div style="margin-top:8px">${esc(c.biz_reply)}</div></div>` : ""}
    <div class="stl" style="margin-top:18px">${t("timeline")}</div>
    <div class="card tl">${(c.events || []).map(e => `<div class="s"><div class="d"><b>${ic("check", 14, 3)}</b><i></i></div><div class="x"><b>${t("st_" + e.status)}</b><small>${esc(tx(e.matn))} · ${fmt(e.t)}</small></div></div>`).join("")}
      ${order.slice(order.indexOf(c.status) + 1).map(s => `<div class="s" style="opacity:.4"><div class="d"><b style="background:#D6CDBB">·</b><i></i></div><div class="x"><b>${t("st_" + s)}</b></div></div>`).join("")}</div>
    ${c.talabnoma ? `<details class="card right"><summary>${ic("doc", 18)} ${t("claim")}</summary><p style="white-space:pre-wrap;font-size:13.5px">${esc(c.talabnoma)}</p></details>` : ""}`;
}

// ---------------------------------------------------------------- huquqlar
let KB = null;
async function rights() {
  KB = KB || await api("/api/huquqlar");
  const lk = LANG === "uzc" ? "uz" : LANG;
  const block = (arr, title) => `<div class="stl" style="margin-top:16px">${title}</div>` + arr.map(x => `<details class="card right" data-s="${esc((x.uz.join(" ") + x[lk].join(" ") + x.kalit).toLowerCase())}">
      <summary><span class="tag t-em">${ic("shield", 14)}</span>${esc(tx(x[lk][0]))}</summary><p>${esc(tx(x[lk][1]))}</p></details>`).join("");
  $("#view").innerHTML = `<div class="h2">${t("rights_t")}</div><input type="text" id="rs" placeholder="${t("search")}" style="margin-top:12px">
    ${block(KB.huquqlar, t("rights_t"))}${block(KB.majburiyatlar, t("duties_t"))}
    <p class="sm mut" style="margin-top:14px">${esc(tx(KB.manba))}. ${esc(tx(KB.eslatma))}</p>`;
  $("#rs").oninput = e => { const q = e.target.value.toLowerCase(); document.querySelectorAll(".right").forEach(d => d.style.display = d.dataset.s.includes(q) ? "" : "none"); };
}

if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js").catch(() => { });
route();
