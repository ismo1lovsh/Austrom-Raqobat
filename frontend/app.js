// Donishmand AI — iste'molchi ilovasi (PWA, vanilla JS)
const $ = (s, el = document) => el.querySelector(s);
const DEVICE = localStorage.getItem("dev") || (() => { const d = crypto.randomUUID(); localStorage.setItem("dev", d); return d; })();
let USER_ID = localStorage.getItem("uid") || "";
let ME = null;
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const I = {
  home: '<path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>', plus: '<path d="M12 5v14M5 12h14"/>',
  list: '<path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/>', shield: '<path d="M12 3l7 3v6c0 4.5-3 7.6-7 9-4-1.4-7-4.5-7-9V6z"/>',
  user: '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4.4 3.6-7 8-7s8 2.6 8 7"/>',
  mic: '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/>', send: '<path d="M22 2L11 13M22 2l-7 20-4-9-9-4z"/>',
  cam: '<path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/>', doc: '<path d="M14 3H6v18h12V7z"/><path d="M14 3v4h4M9 12h6M9 16h6"/>',
  pin: '<path d="M12 22s7-6.2 7-12a7 7 0 0 0-14 0c0 5.8 7 12 7 12z"/><circle cx="12" cy="10" r="2.5"/>', store: '<path d="M3 9l2-5h14l2 5M3 9h18v2a3 3 0 0 1-6 0 3 3 0 0 1-6 0 3 3 0 0 1-6 0zM5 13v8h14v-8"/>',
  check: '<path d="M20 6L9 17l-5-5"/>', back: '<path d="M15 18l-6-6 6-6"/>', dl: '<path d="M12 3v12M7 10l5 5 5-5M5 21h14"/>', alert: '<path d="M12 3L2 20h20z"/><path d="M12 10v4M12 17h.01"/>',
  stop: '<rect x="6" y="6" width="12" height="12" rx="2"/>', vol: '<path d="M11 5L6 9H2v6h4l5 4zM15.5 8.5a5 5 0 0 1 0 7M19 5a10 10 0 0 1 0 14"/>',
  lock: '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>', scale: '<path d="M12 3v18M5 21h14M6 7h12M6 7l-3 7a3 3 0 0 0 6 0zM18 7l-3 7a3 3 0 0 0 6 0z"/>',
  kb: '<rect x="2" y="5" width="20" height="14" rx="3"/><path d="M6 9h.01M10 9h.01M14 9h.01M18 9h.01M6 13h.01M18 13h.01M8 16h8M10 13h4"/>',
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/><path d="M3 12a9 9 0 0 1 2.6-6.4M3 4v4h4"/>',
  voloff: '<path d="M11 5L6 9H2v6h4l5 4zM22 9l-6 6M16 9l6 6"/>',
  copy: '<rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15V5a2 2 0 0 1 2-2h10"/>', hand: '<path d="M7 11V6a2 2 0 0 1 4 0v5M11 10V4a2 2 0 0 1 4 0v6M15 10V6a2 2 0 0 1 4 0v7a7 7 0 0 1-7 7h-1a7 7 0 0 1-6-3.4L3 13a2 2 0 0 1 3.4-2L7 12"/>',
  star: '<path d="M12 3l2.8 5.7 6.2.9-4.5 4.4 1 6.2L12 17.3 6.5 20.2l1-6.2L3 9.6l6.2-.9z"/>',
};
const ic = (n, s = 22, w = 2) => `<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round">${I[n]}</svg>`;

// idoralar va muammo turlari nomlari (4 til)
const ORG = {
  SES: ["Sanitariya-epidemiologik osoyishtalik va jamoat salomatligi qo'mitasi", "Комитет санитарно-эпидемиологического благополучия и общественного здоровья", "Committee for Sanitary-Epidemiological Welfare and Public Health"],
  SOLIQ: ["Soliq qo'mitasi", "Налоговый комитет", "Tax Committee"],
  RAQOBAT: ["Raqobatni rivojlantirish va iste'molchilar huquqlarini himoya qilish qo'mitasi", "Комитет по развитию конкуренции и защите прав потребителей", "Committee for Competition Development and Consumer Protection"],
  OZSTANDART: ["Texnik jihatdan tartibga solish agentligi (O'zstandart)", "Агентство по техническому регулированию (Узстандарт)", "Technical Regulation Agency (Uzstandard)"] };
const ORGQ = { SES: ["Sanitariya qo'mitasi", "Санэпид комитет", "Sanitary Committee"], SOLIQ: ["Soliq qo'mitasi", "Налоговый комитет", "Tax Committee"],
  RAQOBAT: ["Raqobat qo'mitasi", "Комитет по конкуренции", "Competition Committee"], OZSTANDART: ["O'zstandart", "Узстандарт", "Uzstandard"] };
const TUR = { muddati_otgan: ["Muddati o'tgan mahsulot", "Просроченный товар", "Expired product"], sanitariya: ["Sanitariya buzilishi", "Нарушение санитарии", "Sanitary violation"],
  chek_berilmadi: ["Chek berilmadi", "Не выдан чек", "No receipt"], karta_qabul_qilinmadi: ["Karta qabul qilinmadi", "Не приняли карту", "Card refused"],
  sifatsiz_tovar: ["Sifatsiz tovar", "Некачественный товар", "Defective goods"], pul_qaytarilmadi: ["Pul qaytarilmadi", "Не вернули деньги", "No refund"],
  kafolat_rad: ["Kafolat rad etildi", "Отказ по гарантии", "Warranty refused"], notogri_reklama: ["Noto'g'ri reklama", "Недостоверная реклама", "Misleading ad"],
  narx_farqi: ["Narx farqi", "Разница в цене", "Price mismatch"], yetkazilmadi: ["Yetkazilmadi", "Не доставлено", "Not delivered"],
  tarozi: ["Tarozidan urish", "Обвес", "Short weight"], sertifikatsiz: ["Sertifikatsiz tovar", "Товар без сертификата", "Uncertified goods"] };
const L3 = arr => LANG === "uzc" ? lat2cyr(arr[0]) : arr[{ uz: 0, ru: 1, en: 2 }[LANG]];
const orgName = o => L3(ORG[o] || [o, o, o]);
const orgShort = o => L3(ORGQ[o] || [o, o, o]);
const turName = k => L3(TUR[k] || [k, k, k]);
const ORG_TAG = { SES: "t-em", SOLIQ: "t-blu", RAQOBAT: "t-sf", OZSTANDART: "t-vio" };
const SEV_TAG = { past: "t-gr", "o'rta": "t-sf", yuqori: "t-red" };

async function api(path, opt = {}) {
  const o = { ...opt, headers: { "x-device": DEVICE, "x-user": USER_ID, ...(opt.headers || {}) } };
  if (o.json) { o.body = JSON.stringify(o.json); o.method = o.method || "POST"; o.headers["content-type"] = "application/json"; delete o.json; }
  const r = await fetch(path, o);
  if (!r.ok) { let m = r.statusText; try { m = (await r.json()).detail || m } catch (e) { } const er = new Error(m); er.status = r.status; throw er; }
  return (r.headers.get("content-type") || "").includes("json") ? r.json() : r.blob();
}
function toast(m) { const e = $("#toast"); e.textContent = m; e.classList.add("on"); clearTimeout(e._t); e._t = setTimeout(() => e.classList.remove("on"), 3500); }
const fmt = ts => new Date(ts * 1000).toLocaleString(LANG === "en" ? "en-GB" : LANG === "ru" ? "ru-RU" : "uz-UZ", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" });
const copyText = async s => { try { await navigator.clipboard.writeText(s); toast(t("copied")); } catch (e) { } };

// ---------------------------------------------------------------- OneID
async function loadMe() { if (!USER_ID) { ME = null; return; } try { ME = await api("/api/me"); } catch (e) { ME = null; USER_ID = ""; localStorage.removeItem("uid"); } }
async function login() {
  const s = await api("/api/auth/oneid/start");
  if (s.url) { location.href = s.url; return; }
  ME = await api("/api/auth/oneid/demo", { method: "POST" }); USER_ID = ME.id; localStorage.setItem("uid", USER_ID); await loadMe();
  toast("OneID: " + ME.fio); syncChats();
}
function logout() { USER_ID = ""; ME = null; localStorage.removeItem("uid"); CHATS = CHATS.filter(c => !c.remote); route(); }
const PLAN_ORDER = ["standart", "pro", "premium"];
const hasPlan = p => ME && PLAN_ORDER.indexOf(ME.plan) >= PLAN_ORDER.indexOf(p);

// ---------------------------------------------------------------- shell
function shell() {
  $("#brandSub").textContent = t("brand_sub");
  $("#langs").innerHTML = LANGS.map(([k, l]) => `<button class="${k === LANG ? "on" : ""}" data-l="${k}">${l}</button>`).join("");
  $("#langs").onclick = e => { const l = e.target.dataset.l; if (!l) return; LANG = l; localStorage.setItem("lang", l); document.documentElement.lang = l === "uzc" ? "uz-Cyrl" : l; route(); };
  const h = location.hash || "#home";
  const items = [["#home", "home", "nav_home"], ["#rights", "shield", "nav_rights"], ["#chat", "mic", ""], ["#my", "list", "nav_my"], ["#profile", "user", "nav_profile"]];
  $("#nav").innerHTML = items.map(([href, i, k]) => href === "#chat"
    ? `<a href="#chat" class="micnav ${h.startsWith(href) ? "on" : ""}" id="navmic"><span class="pc">${ic("mic", 30, 2.2)}</span></a>`
    : `<a href="${href}" class="${h.startsWith(href) || (href === "#my" && h.startsWith("#c/")) ? "on" : ""}">${ic(i)}${t(k)}</a>`).join("");
  $("#navmic").onclick = e => { e.preventDefault(); if (location.hash.startsWith("#chat")) { const m = $("#mic"); m && m.click(); } else { newChat(); AUTO_MIC = true; location.hash = "#chat"; } };
  document.body.classList.toggle("chatmode", h.startsWith("#chat"));
}
async function route() {
  if (location.hash.startsWith("#oneid=")) { USER_ID = location.hash.slice(7); localStorage.setItem("uid", USER_ID); location.hash = "#profile"; return; }
  shell(); stopSpeak();
  const h = location.hash || "#home";
  if (h.startsWith("#new")) return wizard();
  if (h.startsWith("#my")) return myList();
  if (h.startsWith("#c/")) return detail(+h.slice(3));
  if (h.startsWith("#rights")) return rights();
  if (h.startsWith("#profile")) return profile();
  if (h.startsWith("#narx")) return narxPage();
  if (h.startsWith("#chat")) return chatPage();
  if (h.startsWith("#kamera")) return kameraPage();
  return home();
}
window.addEventListener("hashchange", route);

// ---------------------------------------------------------------- ovoz
let rec = null;
// Eski Donishmand'dagidek: xom PCM to'g'ridan-to'g'ri yoziladi (siqishsiz), 16 kHz ga o'rtacha qiymat bilan tushiriladi
function pcmToWav(bufs, rate) {
  const len = bufs.reduce((n, x) => n + x.length, 0), all = new Float32Array(len); let o = 0;
  for (const x of bufs) { all.set(x, o); o += x.length; }
  let peak = 0, sq = 0; for (let i = 0; i < len; i++) { const v = Math.abs(all[i]); if (v > peak) peak = v; sq += all[i] * all[i]; }
  const rms_db = 20 * Math.log10(Math.sqrt(sq / Math.max(1, len)) + 1e-9);
  const sr = 16000, ratio = rate / sr, n = Math.floor(len / ratio), pcm = new Int16Array(n);
  for (let i = 0; i < n; i++) {
    const a = Math.floor(i * ratio), z = Math.min(len, Math.floor((i + 1) * ratio)); let sum = 0;
    for (let j = a; j < z; j++) sum += all[j];
    const v = Math.max(-1, Math.min(1, sum / Math.max(1, z - a))); pcm[i] = v < 0 ? v * 0x8000 : v * 0x7fff;
  }
  const buf = new ArrayBuffer(44 + n * 2), out = new DataView(buf), w = (p, str) => { for (let i = 0; i < str.length; i++) out.setUint8(p + i, str.charCodeAt(i)); };
  w(0, "RIFF"); out.setUint32(4, 36 + n * 2, true); w(8, "WAVE"); w(12, "fmt "); out.setUint32(16, 16, true); out.setUint16(20, 1, true); out.setUint16(22, 1, true);
  out.setUint32(24, sr, true); out.setUint32(28, sr * 2, true); out.setUint16(32, 2, true); out.setUint16(34, 16, true); w(36, "data"); out.setUint32(40, n * 2, true);
  new Int16Array(buf, 44).set(pcm);
  const blob = new Blob([buf], { type: "audio/wav" }); blob.dur = n / sr; blob.peak = peak; blob.rms_db = rms_db;
  return blob;
}
let BROWSER_STT = sessionStorage.getItem("bstt") === "1";
function browserSTT(btn, onText) {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) return false;
  const r = new SR(); r.lang = { uz: "uz-UZ", uzc: "uz-UZ", ru: "ru-RU", en: "en-US" }[LANG]; r.interimResults = false;
  btn.classList.add("rec"); btn.innerHTML = ic("stop", 26);
  r.onresult = e => onText(e.results[0][0].transcript, null);
  r.onerror = e => toast("Mikrofon: " + e.error);
  r.onend = () => { btn.classList.remove("rec"); btn.innerHTML = ic("mic", 28); rec = null; const n = $("#navmic"); n && n.classList.remove("rec"); };
  rec = { stop: () => r.stop() }; r.start(); return true;
}
async function recordToggle(btn, onText, small) {
  const ICN = () => ic("mic", small ? 20 : 28), STP = () => ic("stop", small ? 18 : 26);
  const nav = $("#navmic"); const syncNav = on => nav && nav.classList.toggle("rec", on);
  if (rec) { rec.stop(); return; }
  if (BROWSER_STT && browserSTT(btn, onText)) { syncNav(true); return; }
  let stream;
  try { stream = await navigator.mediaDevices.getUserMedia({ audio: { channelCount: 1, echoCancellation: true, noiseSuppression: true } }); }
  catch (e) { toast("Mikrofonga ruxsat berilmadi"); return; }
  const ctx = new (window.AudioContext || window.webkitAudioContext)();
  try { await ctx.resume(); } catch (e) {}
  const src = ctx.createMediaStreamSource(stream), proc = ctx.createScriptProcessor(4096, 1, 1), bufs = [];
  proc.onaudioprocess = e => bufs.push(new Float32Array(e.inputBuffer.getChannelData(0)));
  src.connect(proc); proc.connect(ctx.destination);
  rec = { stop: async () => {
    rec = null; proc.disconnect(); src.disconnect(); stream.getTracks().forEach(x => x.stop());
    const rate = ctx.sampleRate; try { await ctx.close(); } catch (e) {}
    btn.classList.remove("rec"); syncNav(false); btn.innerHTML = '<span class="spin"></span>';
    try {
      const wav = pcmToWav(bufs, rate);
      if (wav.dur < 0.8) throw new Error("Juda qisqa — tugmani bosib, gapirib bo'lgach yana bosing");
      if (wav.peak < 0.01) throw new Error("Mikrofondan ovoz kelmadi — mikrofon yoqilganini tekshiring");
      const fd = new FormData(); fd.append("audio", wav, "ovoz.wav"); fd.append("lang", LANG === "uzc" ? "uz" : LANG);
      const r = await api("/api/stt", { method: "POST", body: fd });
      const words = (r.text || "").split(/\s+/).filter(Boolean).length;
      onText(r.text || "", { rms_db: wav.rms_db, peak: wav.peak, tezlik: words / Math.max(1, wav.dur) });
    } catch (e) {
      if (/sozlanmagan/.test(e.message)) toast(t("voice_off"));
      else if (/VoiceLab|tanib/.test(e.message) && (window.SpeechRecognition || window.webkitSpeechRecognition)) {
        BROWSER_STT = true; sessionStorage.setItem("bstt", "1"); toast("Server ovozni tanimadi — endi brauzer orqali taniymiz, qayta ayting");
      } else toast(e.message);
    }
    btn.innerHTML = ICN();
  } };
  btn.classList.add("rec"); btn.innerHTML = STP(); syncNav(true);
}
// Ovoz: bir vaqtda faqat BITTA javob o'qiladi (oxirgisi). Chatdan/ilovadan chiqilsa, ekran o'chsa — darhol to'xtaydi.
let audio = null, speakTimer = null, speakQueue = [], SPK = 0, ttsCtl = null;
function setSpeaking(on) { document.querySelectorAll(".bobo").forEach(b => b.classList.toggle("speaking", on)); }
function stopSpeak() {
  SPK++; speakQueue = [];
  if (ttsCtl) { try { ttsCtl.abort(); } catch (e) {} ttsCtl = null; }
  if (audio) { const a = audio; audio = null; a.onended = a.onplay = a.onpause = null; try { a.pause(); a.removeAttribute("src"); a.load(); } catch (e) {} }
  try { window.speechSynthesis && speechSynthesis.cancel(); } catch (e) {}
  clearTimeout(speakTimer); setSpeaking(false);
}
async function speak(text, onDone, force) {
  stopSpeak();
  const my = SPK;
  if (MUTE && !force) { onDone && onDone(); return; }
  if (document.hidden) return;
  try {
    ttsCtl = new AbortController();
    const blob = await api("/api/tts", { json: { text, lang: LANG }, signal: ttsCtl.signal });
    if (my !== SPK || document.hidden) return;           // shu orada boshqa javob boshlangan yoki ilovadan chiqilgan
    const url = URL.createObjectURL(blob), a = new Audio(url);
    audio = a;
    a.onplay = () => my === SPK && setSpeaking(true); a.onpause = () => setSpeaking(false);
    a.onended = () => { URL.revokeObjectURL(url); if (my !== SPK) return; audio = null; setSpeaking(false); onDone && onDone(); };
    await a.play();
    if (my !== SPK) { a.pause(); }
  } catch (e) {
    if (my !== SPK || e.name === "AbortError") return;
    if (e.status && e.status !== 503) toast("Ovoz: " + e.message);
    setSpeaking(true); speakTimer = setTimeout(() => { if (my !== SPK) return; setSpeaking(false); onDone && onDone(); }, Math.min(14000, 600 + text.length * 55));
  }
}
// ilovadan chiqilsa, boshqa ilovaga o'tilsa, ekran o'chsa yoki sahifa yopilsa — ovoz to'xtaydi
document.addEventListener("visibilitychange", () => { if (document.hidden) stopSpeak(); });
window.addEventListener("pagehide", stopSpeak);
window.addEventListener("blur", () => { if (document.hidden) stopSpeak(); });
function boboHTML(size = 200) {
  return `<div class="av bobo" style="width:${size}px;height:${size}px"><video class="idle" src="assets/bobo_idle.mp4" poster="assets/bobo.jpg" autoplay muted loop playsinline></video><video class="talk" src="assets/bobo_talk.mp4" autoplay muted loop playsinline></video></div>`;
}

// ---------------------------------------------------------------- bosh sahifa (bobo suhbati)
// suhbatlar tarixi (qurilmada saqlanadi)
let CHATS = JSON.parse(localStorage.getItem("chats") || "[]");
let CHAT_ID = localStorage.getItem("chat_id") || null;
let CHAT = (CHATS.find(c => c.id === CHAT_ID) || {}).messages || [];
let MODE = "bobo";
const saveChat = () => {
  if (!CHAT.length) return;
  const clean = CHAT.slice(-60).map(x => { const y = { ...x }; delete y._st; return y; });
  if (!CHAT_ID) { CHAT_ID = "c" + Date.now(); localStorage.setItem("chat_id", CHAT_ID); }
  let c = CHATS.find(x => x.id === CHAT_ID);
  if (!c) { c = { id: CHAT_ID, created: Date.now() }; CHATS.unshift(c); }
  c.messages = clean; c.updated = Date.now();
  c.title = (clean.find(m => m.role === "user") || {}).content?.slice(0, 60) || "Suhbat";
  CHATS.sort((a, b) => b.updated - a.updated); CHATS = CHATS.slice(0, 40);
  try { localStorage.setItem("chats", JSON.stringify(CHATS)); } catch (e) { CHATS = CHATS.slice(0, 15); localStorage.setItem("chats", JSON.stringify(CHATS)); }
  pushChat(c);
};
// OneID bilan kirgan bo'lsa — serverga ham (istalgan qurilmadan ko'rinadi)
let pushT = {};
function pushChat(c) {
  if (!ME || !c) return;
  clearTimeout(pushT[c.id]);
  pushT[c.id] = setTimeout(() => api("/api/chats/" + c.id, { method: "PUT", json: { title: c.title, messages: c.messages, created: c.created, updated: c.updated } }).catch(() => { }), 600);
}
async function syncChats() {
  if (!ME) return;
  try {
    const srv = await api("/api/chats");
    const ids = new Set(srv.map(x => x.id));
    CHATS.filter(c => !ids.has(c.id) && (c.messages || []).length).forEach(pushChat);   // qurilmadagilarni yuklash
    srv.forEach(x => { const l = CHATS.find(c => c.id === x.id);
      if (!l) CHATS.push({ id: x.id, title: x.title, created: x.created, updated: x.updated, soni: x.soni, remote: true });
      else if (x.updated > (l.updated || 0)) Object.assign(l, { title: x.title, updated: x.updated, soni: x.soni, remote: true }); });
    CHATS.sort((a, b) => b.updated - a.updated);
  } catch (e) { }
}
function newChat() { saveChat(); CHAT = []; CHAT_ID = null; TEXTMODE = false; localStorage.removeItem("chat_id"); stopSpeak(); }
async function openChat(id) {
  const c = CHATS.find(x => x.id === id); if (!c) return;
  if (c.remote && ME) { try { const r = await api("/api/chats/" + id); c.messages = r.messages; c.remote = false; } catch (e) { } }
  CHAT = c.messages || []; CHAT_ID = id; localStorage.setItem("chat_id", id);
}
async function historyPanel() {
  await syncChats();
  const d = document.createElement("div"); d.className = "hist";
  const draw = () => { d.innerHTML = `<div class="hp"><div class="row" style="justify-content:space-between"><b class="L" style="font-size:19px">${t("history")}</b><button class="ib" id="hx">✕</button></div>
    <button class="btn" id="hn" style="margin-top:12px">${ic("plus", 18)} ${t("new_chat")}</button>
    <div class="sm mut" style="margin-top:8px">${ME ? "☁ " + t("hist_cloud") : t("hist_local")}</div>
    <div style="margin-top:10px">${CHATS.length ? CHATS.map(c => `<div class="hi ${c.id === CHAT_ID ? "on" : ""}" data-id="${c.id}"><div style="flex:1;min-width:0"><b>${esc(c.title)}</b><div class="sm mut">${new Date(c.updated).toLocaleString("ru-RU", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" })} · ${c.messages ? c.messages.length : (c.soni || 0)} ${t("msgs")}${c.remote ? " · ☁" : ""}</div></div><button class="tag t-gr" data-del="${c.id}">✕</button></div>`).join("")
      : `<p class="mut" style="text-align:center;margin-top:20px">${t("no_history")}</p>`}</div></div>`;
    d.querySelector("#hx").onclick = () => d.remove();
    d.querySelector("#hn").onclick = () => { newChat(); d.remove(); chatPage(); };
    d.querySelectorAll(".hi").forEach(x => x.onclick = async e => { if (e.target.dataset.del) return; await openChat(x.dataset.id); d.remove(); chatPage(); });
    d.querySelectorAll("[data-del]").forEach(b => b.onclick = () => { if (ME) api("/api/chats/" + b.dataset.del, { method: "DELETE" }).catch(() => { }); CHATS = CHATS.filter(c => c.id !== b.dataset.del); localStorage.setItem("chats", JSON.stringify(CHATS)); if (b.dataset.del === CHAT_ID) { CHAT = []; CHAT_ID = null; localStorage.removeItem("chat_id"); } draw(); });
  };
  d.onclick = e => { if (e.target === d) d.remove(); };
  draw(); document.body.appendChild(d);
}
let TEXTMODE = false, AUTO_MIC = false, MUTE = localStorage.getItem("ovoz_ochiq") === "0";
function tile(href, icon, title, sub, color, badge = "") {
  return `<a href="${href}" class="tile"><span class="ti" style="background:${color[0]};color:${color[1]}">${icon}</span><b>${title}</b><span class="sm mut">${sub}</span>${badge}</a>`;
}
async function home() {
  $("#view").innerHTML = `
  <a href="#chat" class="card hello" id="hellocard" style="text-decoration:none;color:inherit">${boboHTML(86)}
    <div style="flex:1"><b class="L" style="font-size:19px">${t("hello")}</b><div class="sm mut" style="margin-top:4px">${t("hello_sub")}</div>
    <span class="btn" style="margin-top:10px;padding:10px;font-size:14.5px">${ic("mic", 18)} ${t("ask_bobo")}</span></div></a>
  <div class="tiles">
    ${tile("#kamera", ic("cam", 26), t("cam_t"), t("cam_sub"), ["var(--eml)", "var(--em)"])}
    ${tile("#narx", ic("scale", 26), t("price_t"), t("price_short"), ["var(--sfl)", "#9A5B07"], `<span class="tag t-em" style="font-size:11px">💊 ${t("active")}</span>`)}
    ${tile("#new", ic("send", 26), t("file_complaint"), t("new_short"), ["var(--blul)", "var(--blu)"])}
    ${tile("#rights", ic("shield", 26), t("rights_t"), t("rights_short"), ["var(--viol)", "var(--vio)"])}
  </div>
  <div id="last"></div>`;
  $(".hello .bobo").style.margin = "0";
  $("#hellocard").onclick = e => { e.preventDefault(); newChat(); location.hash = "#chat"; };
  try {
    const my = await api("/api/my");
    if (my.length && $("#last")) { const c = my[0];
      $("#last").innerHTML = `<div class="stl" style="margin-top:16px">${t("nav_my")}</div><a class="card item" href="#c/${c.id}"><div class="row" style="justify-content:space-between"><span class="tag t-gr">№ ${c.code}</span><span class="tag ${ST_TAG[c.status]}">${t("st_" + c.status)}</span></div><div style="margin-top:6px;font-weight:600">${esc(c.text.slice(0, 90))}…</div></a>`; }
  } catch (e) { }
}
function chatPage() {
  $("#view").innerHTML = `
  <div class="chathead"><a href="#home" class="ib">${ic("back", 20)}</a><div class="av sm bobo" style="width:38px;height:38px;margin:0;border-width:2px"><video class="idle" src="assets/bobo_idle.mp4" autoplay muted loop playsinline></video><video class="talk" src="assets/bobo_talk.mp4" autoplay muted loop playsinline></video></div>
    <div style="flex:1"><b class="L">Donishmand bobo</b><div class="sm mut" id="cst">${MODE === "advokat" ? t("advocate") : t("chat_sub")}</div></div>
    ${hasPlan("premium") ? `<button class="ib ${MODE === "advokat" ? "on" : ""}" id="adv" title="${t("advocate")}">${ic("scale", 19)}</button>` : ""}
    <button class="ib" id="hist" title="${t("history")}">${ic("clock", 19)}</button><button class="ib" id="mute" title="🔊">${ic("vol", 19)}</button></div>
  <div id="chatEmpty"></div>
  <div class="chat" id="chat"></div>
  <div class="composer" id="cmp">
    <div class="vmode"><button type="button" class="ib" id="kb" title="Aa">${ic("kb", 20)}</button>
      <div class="micwrap"><span class="ripple"></span><span class="ripple r2"></span><button type="button" class="bigmic" id="mic">${ic("mic", 32, 2.2)}</button></div>
      <button type="button" class="ib" id="clr2" title="+">${ic("plus", 20)}</button></div>
    <div class="vlabel" id="vl">${t("mic_hint")}</div>
    <form class="tmode ask" id="ask"><button type="button" class="ib" id="vm" style="background:var(--eml);color:var(--em)">${ic("mic", 20)}</button><input id="q" placeholder="${t("ask_ph")}" autocomplete="off"><button>${ic("send", 20)}</button></form>
  </div>`;
  const empty = () => { $("#chatEmpty").innerHTML = CHAT.length ? "" : `<div class="hero">${boboHTML(170)}<div class="h2">${t("hello")}</div><p class="mut sm" style="margin-top:6px">${t("hello_sub")}</p>
      <div class="chips" style="justify-content:center;flex-wrap:wrap">${["q1", "q2", "q3", "q4"].map(k => `<button class="chip" data-q="${esc(t(k))}">${t(k)}</button>`).join("")}</div></div>`;
    $("#chatEmpty").querySelectorAll("[data-q]").forEach(b => b.onclick = () => ask(b.dataset.q)); };
  empty(); drawChat();
  const setMute = () => { $("#mute").innerHTML = ic(MUTE ? "voloff" : "vol", 19); $("#mute").title = MUTE ? t("sound_off") : t("sound_on"); $("#mute").style.color = MUTE ? "var(--cor)" : ""; };
  setMute();
  $("#mute").onclick = () => { MUTE = !MUTE; localStorage.setItem("ovoz_ochiq", MUTE ? "0" : "1"); if (MUTE) stopSpeak(); setMute(); toast(MUTE ? t("sound_off") : t("sound_on")); };
  $("#clr2").onclick = () => { newChat(); chatPage(); };
  $("#hist").onclick = historyPanel;
  const setMode = m => { TEXTMODE = m; $("#cmp").classList.toggle("text", m); if (m) setTimeout(() => $("#q").focus(), 50); };
  setMode(TEXTMODE);
  $("#kb").onclick = () => setMode(true); $("#vm").onclick = () => setMode(false);
  if ($("#adv")) $("#adv").onclick = () => { MODE = MODE === "advokat" ? "bobo" : "advokat"; chatPage(); };
  $("#ask").onsubmit = e => { e.preventDefault(); const v = $("#q").value.trim(); if (v) { $("#q").value = ""; $("#chatEmpty").innerHTML = ""; ask(v); } };
  const micBtn = $("#mic");
  const st = new MutationObserver(() => { const r = micBtn.classList.contains("rec"); $("#cmp").classList.toggle("rec", r); $("#vl").textContent = r ? t("listening") : t("mic_hint"); });
  st.observe(micBtn, { attributes: true, attributeFilter: ["class"] });
  micBtn.onclick = () => recordToggle(micBtn, (txt, ovoz) => { if (txt) { $("#chatEmpty").innerHTML = ""; ask(txt, ovoz); } });
  if (AUTO_MIC) { AUTO_MIC = false; setTimeout(() => micBtn.click(), 200); }
}
function drawChat(typing) {
  const el = $("#chat"); if (!el) return;
  el.innerHTML = CHAT.map((m, i) => m.role === "user" ? `<div class="ub">${esc(m.content)}</div>` :
    `<div class="bb" ${m.tinch ? 'style="border:2px solid var(--sf)"' : ""}>${m.tinch ? `<span class="tag t-sf" style="margin-bottom:6px">${ic("hand", 14)}</span> ` : ""}${esc(m.content).replace(/\n/g, "<br>")}
      ${m.manbalar?.length ? `<div class="src">${m.manbalar.slice(0, 3).map(s => `<span class="tag t-gr" title="${esc(s.manba)}">${t("legal")}: ${esc(tx(s.qisqa || s.manba))} — ${esc(tx(s.nom))}</span>`).join("")}</div>` : ""}
      ${m.kelishuv ? `<div class="card" style="margin-top:10px;padding:12px;border:2px solid var(--sf)"><div class="stl">${ic("hand", 14)} ${t("deal_t")}</div><p class="sm" style="margin-top:6px">${esc(m.kelishuv)}</p><button class="btn sec cpk" data-i="${i}" style="margin-top:8px">${ic("copy", 18)} ${t("copy")}</button></div>` : ""}
      ${m.link ? `<div class="cta"><a class="btn" href="#c/${m.link}" style="text-decoration:none">${t("timeline")}</a></div>` : ""}
      ${m.taklif && !m.sent ? claimCard(m, i) : ""}
      <div class="row" style="justify-content:space-between;margin-top:6px"><span class="sm mut">${t("advisory")}</span><button class="tag t-sf sayit" data-i="${i}" title="🔊">${ic("vol", 15)}</button></div></div>`).join("") + (typing ? `<div class="bb typing"><span></span><span></span><span></span></div>` : "");
  el.querySelectorAll(".cc").forEach(bindClaim);
  el.querySelectorAll(".cpk").forEach(b => b.onclick = () => copyText(CHAT[+b.dataset.i].kelishuv));
  el.querySelectorAll(".sayit").forEach(b => b.onclick = () => speak(CHAT[+b.dataset.i].content, null, true));
  window.scrollTo({ top: document.body.scrollHeight, behavior: "smooth" });
}
async function ask(q, ovoz) {
  CHAT.push({ role: "user", content: q }); drawChat(true); if ($("#vl")) $("#vl").textContent = t("thinking");
  try {
    const r = await api("/api/chat", { json: { messages: CHAT.map(m => ({ role: m.role, content: m.content, tinch: m.tinch })), lang: LANG, ovoz, rejim: MODE } });
    CHAT.push({ role: "assistant", content: r.javob, manbalar: r.manbalar, taklif: r.murojaat_taklifi, kelishuv: r.kelishuv, tinch: r.tinch });
    speak(r.javob);
  } catch (e) { CHAT.push({ role: "assistant", content: "⚠ " + e.message }); if (e.status === 402) setTimeout(() => location.hash = "#profile", 1500); }
  saveChat(); drawChat(); if ($("#vl")) $("#vl").textContent = t("mic_hint");
}
// chat ichidagi ariza kartasi
function claimCard(m, i) {
  const tk = m.taklif;
  return `<div class="card cc" data-i="${i}" style="margin-top:10px;padding:12px;border:2px solid var(--em)">
    <div class="stl">${t("chat_claim")}</div>
    <div class="row" style="flex-wrap:wrap;margin-top:8px">${tk.yo_nalish.map(y => `<span class="tag ${ORG_TAG[y.organ]}">${orgShort(y.organ)}</span>`).join("")}<span class="tag ${SEV_TAG[tk.jiddiylik] || "t-gr"}">${t("sev_" + (tk.jiddiylik || "o'rta"))}</span></div>
    <textarea class="cct" rows="3" style="margin-top:8px">${esc(tk.matn)}</textarea>
    <select class="ccs" style="margin-top:8px"><option value="">${t("pick_store")}…</option></select>
    <label class="up" style="margin-top:8px;padding:10px"><span class="ic" style="background:var(--eml);color:var(--em);width:36px;height:36px">${ic("cam", 18)}</span><span class="ccf">${t("attach")}</span><input type="file" accept="image/*,application/pdf" class="ccu"></label>
    ${tk.yo_nalish.some(y => y.organ !== "RAQOBAT") ? `<div class="sm mut" style="margin-top:8px">${t("art25")}</div>` : ""}
    ${ME ? `<div class="sm mut" style="margin-top:6px">${ic("user", 14)} ${esc(ME.fio)} · OneID</div>` : `<div class="sm mut" style="margin-top:6px">${t("need_login")}</div>`}
    <button class="btn ccb" style="margin-top:10px">${ic("send", 18)} ${ME ? t("claim_send") : t("login_send")}</button>
    <a href="#new" class="sm" style="display:block;text-align:center;margin-top:8px;color:var(--em)" data-more="1">${t("more_detail")}</a></div>`;
}
function geo(cb) {
  const demo = () => cb(41.2770, 69.2050, true);
  if (!navigator.geolocation) return demo();
  navigator.geolocation.getCurrentPosition(p => { const { latitude: la, longitude: lo } = p.coords; (la < 41.15 || la > 41.42 || lo < 69.1 || lo > 69.45) ? demo() : cb(la, lo, false); }, demo, { timeout: 5000 });
}
function bindClaim(card) {
  const m = CHAT[+card.dataset.i], st = m._st || (m._st = { dalillar: [], ocr: null, near: [] });
  const sel = card.querySelector(".ccs");
  const fill = () => { sel.innerHTML = `<option value="">${t("pick_store")}…</option>` + st.near.map(b => `<option value="${b.id}" ${st.biz === b.id ? "selected" : ""}>${esc(b.nom)} · ${b.masofa} ${t("m")}</option>`).join(""); };
  if (st.near.length) fill(); else geo(async (la, lo) => { st.lat = la; st.lng = lo; st.near = await api(`/api/businesses/near?lat=${la}&lng=${lo}`); st.biz = st.near[0]?.id; fill(); });
  sel.onchange = () => st.biz = +sel.value || null;
  card.querySelector("[data-more]").onclick = () => sessionStorage.setItem("draft", card.querySelector(".cct").value);
  card.querySelector(".ccu").onchange = async e => {
    const f = e.target.files[0]; if (!f) return; card.querySelector(".ccf").innerHTML = `<span class="spin dk"></span> ${t("reading")}`;
    const fd = new FormData(); fd.append("file", f);
    try { const r = await api("/api/ocr", { method: "POST", body: fd }); st.dalillar.push(r.dalil); if (r.ocr?.ok) st.ocr = r.ocr;
      card.querySelector(".ccf").textContent = `✓ ${f.name} · ${t("sealed")}` + (r.ocr?.muddati_otgan ? ` · ${t("expired")}` : ""); } catch (err) { toast(err.message); card.querySelector(".ccf").textContent = t("attach"); }
  };
  card.querySelector(".ccb").onclick = async () => {
    const b = card.querySelector(".ccb"); b.disabled = true; b.innerHTML = '<span class="spin"></span>';
    try {
      if (!ME) await login();
      const text = card.querySelector(".cct").value.trim();
      const c = await api("/api/complaints", { json: { text, ocr: st.ocr, dalillar: st.dalillar, business_id: st.biz, lat: st.lat, lng: st.lng, lang: LANG } });
      m.sent = true; delete m._st;
      const msg = `${t("claim_sent")}: № ${c.code}. ${c.ai.yo_nalish.map(y => orgShort(y.organ)).join(", ")}.` + (c.ai.yo_nalish.some(y => y.organ !== "RAQOBAT") ? ` ${t("art25")}.` : "");
      CHAT.push({ role: "assistant", content: msg, link: c.id }); speak(msg); saveChat(); drawChat();
    } catch (e) { toast(e.message); b.disabled = false; b.textContent = t("claim_send"); }
  };
}

// ---------------------------------------------------------------- murojaat (4 qadam)
let W = null;
function wizard() {
  if (!W) W = { step: 1, text: sessionStorage.getItem("draft") || "", dalillar: [], ocr: null, ocrList: [], lat: null, lng: null, biz: null, near: [], preview: null };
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
      <div id="evs">${W.ocrList.map(evHTML).join("")}</div>` + nav(W.dalillar.length ? t("next") : t("skip"));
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
    api("/api/complaints/preview", { json: { text: W.text, ocr: W.ocr, business_id: W.biz?.id, dalillar: W.dalillar } }).then(p => { W.preview = p; drawResult(head, nav); })
      .catch(e => toast(e.message));
  }
}
function evHTML(e) {
  const o = e.ocr || {};
  const img = /\.(jpg|jpeg|png|webp|heic)$/i.test(e.fayl) ? `<img src="/api/uploads/${e.fayl}">` : `<div class="up" style="margin:0;width:64px;height:64px;justify-content:center">${ic("doc")}</div>`;
  const seal = e.dalil ? `<div class="sm mut" style="margin-top:4px">🔒 SHA-256 ${e.dalil.sha256.slice(0, 12)}… · ${t("sealed")}</div>` : "";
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
  return `<div class="card ev" style="padding:12px">${img}<div style="flex:1;min-width:0">${body}${seal}</div></div>`;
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
    Object.assign(tmp, r, { loading: false }); W.dalillar.push(r.dalil); mergeOcr();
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
      <span style="flex:1"><b>${esc(b.nom)}</b><br><span class="sm mut">${esc(tx(b.tuman))} · ${b.masofa} ${t("m")}</span><br><span class="sm mut">STIR ${b.stir}</span></span><span class="tag t-gr">${t("sample")}</span></button>`).join("") : "";
  document.querySelectorAll(".store").forEach(s => s.onclick = () => { W.biz = W.near.find(b => b.id === +s.dataset.id); drawStores(); $("#nx").disabled = false; focusBiz(); });
  if (MAP) { mk.forEach(m => m.remove()); mk = W.near.map(b => L.circleMarker([b.lat, b.lng], { radius: W.biz?.id === b.id ? 10 : 7, color: "#fff", weight: 2, fillColor: W.biz?.id === b.id ? "#0B6E4F" : "#B9AC93", fillOpacity: 1 }).addTo(MAP));
    if (W.lat) mk.push(L.circleMarker([W.lat, W.lng], { radius: 8, color: "#fff", weight: 3, fillColor: "#2F6FB5", fillOpacity: 1 }).addTo(MAP)); }
}
function focusBiz() { if (MAP && W.biz) MAP.flyTo([W.biz.lat, W.biz.lng], 16, { duration: .6 }); }
function locate() {
  geo(async (lat, lng, demo) => {
    W.lat = lat; W.lng = lng; if ($("#locNote")) $("#locNote").textContent = demo ? t("demo_loc") : "";
    W.near = await api(`/api/businesses/near?lat=${lat}&lng=${lng}`); if (!W.biz) W.biz = W.near[0];
    if (MAP) MAP.setView([lat, lng], 15); if ($("#stores")) { drawStores(); $("#nx").disabled = !W.biz; }
  });
}
function drawResult(head, nav) {
  const p = W.preview, a = p.ai, mt = a.mantiqiy;
  const checkCard = `<div class="card" style="margin-top:10px;border:2px solid ${mt.asos === "asosli" ? "var(--em)" : "var(--sf)"}">
    <div class="row" style="justify-content:space-between"><span class="stl">${t("check_t")}</span><span class="tag ${mt.asos === "asosli" ? "t-em" : "t-sf"}">${mt.asos === "asosli" ? t("valid_ok") : t(mt.asos)} · ${Math.round(mt.ishonch * 100)}%</span></div>
    ${mt.izoh ? `<p style="margin-top:8px">${esc(tx(mt.izoh))}</p>` : ""}</div>`;
  if (mt.asos !== "asosli") {
    $("#view").innerHTML = head + checkCard + (p.kelishuv ? `<div class="card" style="margin-top:12px"><div class="stl">${ic("hand", 14)} ${t("deal_t")}</div>
      <textarea id="kel" rows="5" style="margin-top:8px">${esc(tx(p.kelishuv))}</textarea><button class="btn" id="cpk" style="margin-top:8px">${ic("copy", 18)} ${t("copy")}</button></div>` : "") +
      `<button class="btn sec" id="rw" style="margin-top:14px">${t("rewrite")}</button>`;
    if ($("#cpk")) $("#cpk").onclick = () => copyText($("#kel").value);
    $("#rw").onclick = () => { W.step = 1; wizard(); };
    return;
  }
  $("#view").innerHTML = head + checkCard + `
    <div class="sm mut" style="margin-top:10px">${t("routing")}</div>
    ${a.yo_nalish.map(y => `<div class="route"><span class="tag ${ORG_TAG[y.organ]}" style="font-size:13px">${orgShort(y.organ)}</span><div><div class="o">${orgName(y.organ)}</div><div class="sm mut">${turName(Object.keys(TUR).find(k => TUR[k][0] === y.sabab) || "") || esc(y.sabab)}</div></div></div>`).join("")}
    <div class="card" style="margin-top:12px">
      <div class="kv"><span>${t("type")}</span><b>${turName(a.tur)}</b></div>
      <div class="kv"><span>${t("severity")}</span><span class="tag ${SEV_TAG[a.jiddiylik]}">${t("sev_" + a.jiddiylik)}</span></div>
      <div class="kv"><span>${t("confidence")}</span><span style="flex:1;max-width:160px"><div class="bar"><i style="width:${Math.round(a.ishonch * 100)}%"></i></div></span><b>${Math.round(a.ishonch * 100)}%</b></div>
      ${a.kalit_sozlar?.length ? `<div class="kv"><span>${t("keywords")}</span><span>${a.kalit_sozlar.map(k => `<span class="tag t-gr">${esc(k)}</span>`).join(" ")}</span></div>` : ""}
      <div class="kv"><span>MChJ</span><b>${esc(W.biz?.nom || "—")}</b></div>
      <div class="sm mut" style="margin-top:8px">${ic("alert", 14)} ${t("human")}</div>
    </div>
    <button class="btn ${hasPlan("pro") ? "ghost" : "sec"}" id="hb" style="margin-top:12px">${ic(hasPlan("pro") ? "scale" : "lock", 18)} ${t("legal_eval")}</button><div id="hbr"></div>
    <div class="stl" style="margin-top:16px">${t("gov_claim")}</div>
    ${ME ? "" : `<div class="sm mut" style="margin-top:6px">${t("need_login")}</div>`}
    <textarea id="mur" class="claim" style="margin-top:8px">${esc(tx(p.murojaat))}</textarea>
    <div class="stl" style="margin-top:16px">${t("claim")}</div>
    <textarea id="claim" class="claim" style="margin-top:8px;min-height:180px">${esc(tx(p.talabnoma))}</textarea>
    <button class="btn sec" id="dlc" style="margin-top:8px">${ic("dl", 18)} ${t("download")} (.txt)</button>` + nav(`${ic("send", 18)} ${ME ? t("send") : t("login_send")}`);
  $("#bk").onclick = () => { W.step = 3; wizard(); };
  $("#hb").onclick = legalEval;
  $("#dlc").onclick = () => { const b = new Blob([$("#mur").value + "\n\n\n" + $("#claim").value], { type: "text/plain;charset=utf-8" }); const u = URL.createObjectURL(b); const x = document.createElement("a"); x.href = u; x.download = "ariza_va_talabnoma.txt"; x.click(); };
  $("#nx").onclick = async () => {
    $("#nx").disabled = true; $("#nx").innerHTML = '<span class="spin"></span>';
    try {
      if (!ME) { await login(); const pv = await api("/api/complaints/preview", { json: { text: W.text, ocr: W.ocr, business_id: W.biz?.id, dalillar: W.dalillar } }); $("#mur").value = pv.murojaat; $("#claim").value = pv.talabnoma; }
      const c = await api("/api/complaints", { json: { text: W.text, ocr: W.ocr, dalillar: W.dalillar, business_id: W.biz?.id, lat: W.lat, lng: W.lng, talabnoma: $("#claim").value, murojaat: $("#mur").value, lang: LANG } });
      W = null;
      $("#view").innerHTML = `<div class="ok"><div class="c">${ic("check", 44, 3)}</div><div class="h1">${t("sent")}</div><p class="mut" style="margin-top:8px">${t("sent_sub")}</p>
        <div class="tag t-gr" style="margin-top:12px">№ ${c.code}</div></div><a class="btn" href="#c/${c.id}" style="text-decoration:none">${t("timeline")}</a>`;
    } catch (e) { toast(e.message); $("#nx").disabled = false; $("#nx").textContent = t("send"); }
  };
}
async function legalEval() {
  if (!hasPlan("pro")) { toast(t("locked_pro")); location.hash = "#profile"; return; }
  $("#hbr").innerHTML = `<div style="text-align:center;padding:16px"><span class="spin dk"></span></div>`;
  try {
    const r = await api("/api/huquqiy-baho", { json: { text: W.text, ocr: W.ocr, lang: LANG } });
    const li = arr => (arr || []).map(x => `<li>${esc(x)}</li>`).join("");
    $("#hbr").innerHTML = `<div class="card" style="margin-top:10px;border:2px solid var(--vio)"><div class="row" style="justify-content:space-between"><span class="stl">${ic("scale", 14)} ${t("legal_eval")}</span><span class="tag t-vio">${esc(r.asoslilik || "")}</span></div>
      <p style="margin-top:8px">${esc(r.xulosa || "")}</p>
      ${r.qonuniy_asoslar?.length ? `<div class="sm" style="margin-top:8px"><b>${t("legal")}:</b><ul style="margin-left:18px">${li(r.qonuniy_asoslar)}</ul></div>` : ""}
      ${r.kuchli?.length ? `<div class="sm" style="margin-top:6px"><b>+</b><ul style="margin-left:18px">${li(r.kuchli)}</ul></div>` : ""}
      ${r.zaif?.length ? `<div class="sm" style="margin-top:6px"><b>−</b><ul style="margin-left:18px">${li(r.zaif)}</ul></div>` : ""}
      ${r.kerakli_dalillar?.length ? `<div class="sm" style="margin-top:6px"><b>${t("evidence")}:</b><ul style="margin-left:18px">${li(r.kerakli_dalillar)}</ul></div>` : ""}
      ${r.tavsiya ? `<p class="sm" style="margin-top:8px"><b>→</b> ${esc(r.tavsiya)}</p>` : ""}<div class="sm mut" style="margin-top:6px">${t("advisory")}</div></div>`;
  } catch (e) { $("#hbr").innerHTML = ""; toast(e.message); }
}

// ---------------------------------------------------------------- murojaatlarim
const ST_TAG = { xabar: "t-blu", dalil: "t-gr", yuborildi: "t-gr", boshqarmada: "t-blu", organda: "t-sf", mchj_javob: "t-em", hal_qilindi: "t-em", rad_etildi: "t-red" };
async function myList() {
  $("#view").innerHTML = `<div class="h2">${t("nav_my")}</div><div id="ls"><div style="text-align:center;padding:30px"><span class="spin dk"></span></div></div>`;
  const items = await api("/api/my");
  $("#ls").innerHTML = items.length ? items.map(c => `<a class="card item" href="#c/${c.id}">
      <div class="row" style="justify-content:space-between"><span class="tag t-gr">№ ${c.code}</span><span class="tag ${ST_TAG[c.status]}">${t("st_" + c.status)}</span></div>
      <div style="margin-top:8px;font-weight:600">${esc(c.text.slice(0, 110))}${c.text.length > 110 ? "…" : ""}</div>
      <div class="row sm mut" style="margin-top:8px;flex-wrap:wrap">${(c.organlar || []).map(o => `<span class="tag ${ORG_TAG[o]}">${orgShort(o)}</span>`).join("")} · ${fmt(c.created)}${(c.dalillar || []).length ? ` · 🔒 ${c.dalillar.length}` : ""}${c.baho ? ` · ${"★".repeat(c.baho)}` : ""}</div></a>`).join("")
    : `<div class="card" style="text-align:center;margin-top:12px"><p class="mut">${t("empty_my")}</p><a class="btn" href="#new" style="margin-top:12px;text-decoration:none">${t("file_complaint")}</a></div>`;
}
async function detail(id) {
  $("#view").innerHTML = `<div style="text-align:center;padding:30px"><span class="spin dk"></span></div>`;
  const c = await api("/api/complaints/" + id);
  const order = ["yuborildi", "boshqarmada", "organda", "mchj_javob", "hal_qilindi"];
  const canRate = ["mchj_javob", "hal_qilindi"].includes(c.status) && !c.baho;
  $("#view").innerHTML = `<a href="#my" class="row mut" style="text-decoration:none">${ic("back", 18)} ${t("nav_my")}</a>
    <div class="row" style="justify-content:space-between;margin-top:10px"><div class="h2">№ ${c.code}</div><span class="tag ${ST_TAG[c.status]}">${t("st_" + c.status)}</span></div>
    <div class="card" style="margin-top:12px"><div>${esc(c.text)}</div>
      <div class="row" style="margin-top:10px;flex-wrap:wrap">${(c.organlar || []).map(o => `<span class="tag ${ORG_TAG[o]}">${orgShort(o)}</span>`).join("")}<span class="tag ${SEV_TAG[c.jiddiylik]}">${t("sev_" + c.jiddiylik)}</span></div>
      ${c.business ? `<div class="sm mut" style="margin-top:8px">${ic("store", 14)} ${esc(c.business.nom)} · ${esc(tx(c.business.tuman))}</div>` : ""}
      ${c.korib_muddati ? `<div class="sm mut" style="margin-top:4px">${t("deadline28")}: ${fmt(c.korib_muddati)}</div>` : ""}</div>
    <div class="stl" style="margin-top:16px;display:flex;justify-content:space-between;align-items:center">Murojaat varaqasi <button class="tag t-gr" id="vqp">🖨 PDF / chop etish</button></div>
    <div class="card" style="padding:0;overflow-x:auto">${window.Varaqa ? Varaqa.html(c) : ""}</div>
    ${(c.dalillar || []).length ? `<div class="stl" style="margin-top:16px">${t("evidence")}</div><div class="card">${c.dalillar.map(d => `<div class="ev" style="margin-top:0;align-items:center">${/\.(jpg|jpeg|png|webp)$/i.test(d.fayl) ? `<img src="/api/uploads/${d.fayl}">` : `<a class="tag t-gr" href="/api/uploads/${d.fayl}" target="_blank">PDF</a>`}<div class="sm"><b>${esc(d.nom || d.fayl)}</b><br><span class="mut">🔒 SHA-256 ${esc((d.sha256 || "").slice(0, 16))}… · ${d.vaqt ? fmt(d.vaqt) : ""}</span></div></div>`).join("")}</div>` : ""}
    ${c.biz_reply ? `<div class="card" style="margin-top:12px;border:2px solid var(--em)"><span class="tag t-em">${t("biz_answer")}</span><div style="margin-top:8px">${esc(c.biz_reply)}</div></div>` : ""}
    ${canRate ? `<div class="card" style="margin-top:12px;border:2px solid var(--sf)"><div class="stl">${t("rate_t")}</div><p class="sm mut" style="margin-top:6px">${t("rate_note")}</p>
      <div class="row" id="stars" style="margin-top:10px;gap:6px">${[1, 2, 3, 4, 5].map(i => `<button data-s="${i}" style="color:#D6CDBB">${ic("star", 34, 1.6)}</button>`).join("")}</div>
      <textarea id="rz" rows="2" style="margin-top:10px" placeholder="…"></textarea><button class="btn" id="rs" style="margin-top:10px" disabled>${t("rate_send")}</button></div>` : ""}
    ${c.baho ? `<div class="card" style="margin-top:12px"><span class="stl">${t("rated")}</span> <b style="color:var(--sf);font-size:20px">${"★".repeat(c.baho)}${"☆".repeat(5 - c.baho)}</b></div>` : ""}
    <div class="stl" style="margin-top:18px">${t("timeline")}</div>
    <div class="card tl">${(c.events || []).map(e => `<div class="s"><div class="d"><b>${ic("check", 14, 3)}</b><i></i></div><div class="x"><b>${t("st_" + e.status)}</b><small>${esc(tx(e.matn))} · ${fmt(e.t)}</small></div></div>`).join("")}
      ${order.slice(order.indexOf(c.status) + 1).map(s => `<div class="s" style="opacity:.4"><div class="d"><b style="background:#D6CDBB">·</b><i></i></div><div class="x"><b>${t("st_" + s)}</b></div></div>`).join("")}</div>
    ${c.murojaat ? `<details class="card right"><summary>${ic("doc", 18)} ${t("gov_claim")}</summary><p style="white-space:pre-wrap;font-size:13.5px">${esc(c.murojaat)}</p></details>` : ""}
    ${c.talabnoma ? `<details class="card right"><summary>${ic("doc", 18)} ${t("claim")}</summary><p style="white-space:pre-wrap;font-size:13.5px">${esc(c.talabnoma)}</p></details>` : ""}`;
  $("#vqp") && ($("#vqp").onclick = () => Varaqa.print(c));
  if (canRate) {
    let v = 0;
    document.querySelectorAll("#stars button").forEach(b => b.onclick = () => { v = +b.dataset.s; document.querySelectorAll("#stars button").forEach(x => x.style.color = +x.dataset.s <= v ? "#E39B2D" : "#D6CDBB"); $("#rs").disabled = false; });
    $("#rs").onclick = async () => { await api(`/api/complaints/${id}/baho`, { json: { ball: v, izoh: $("#rz").value } }); toast("✓"); detail(id); };
  }
}

// ---------------------------------------------------------------- huquqlar (ovozli tushuntirish)
let KB = null;
async function rights() {
  KB = KB || await api("/api/huquqlar");
  const lk = LANG === "uzc" ? "uz" : LANG;
  const block = (arr, title) => `<div class="stl" style="margin-top:16px">${title}</div>` + arr.map(x => `<details class="card right" data-id="${x.id}" data-s="${esc((x.uz.join(" ") + x[lk].join(" ") + (x.kalit || "")).toLowerCase())}">
      <summary><span class="tag t-em">${ic("shield", 14)}</span><span style="flex:1">${esc(tx(x[lk][0]))}</span><button class="tag t-sf say" data-id="${x.id}" title="${t("listen")}">${ic("vol", 16)}</button></summary>
      ${x.manba ? `<p class="sm" style="color:var(--em);font-weight:600">${t("legal")}: ${esc(tx(x.manba))}</p>` : ""}<p><b>${{ uz: "Sharh", ru: "Комментарий", en: "Explanation" }[lk]}:</b> ${esc(tx(x[lk][1]))}</p></details>`).join("");
  const all = [...KB.huquqlar, ...KB.majburiyatlar, ...(KB.qonunlar || [])];
  $("#view").innerHTML = `<div class="row" style="gap:14px;align-items:center">${boboHTML(84)}<div style="flex:1"><div class="h2">${t("rights_t")}</div>
      <button class="btn" id="all" style="margin-top:8px;padding:10px">${ic("vol", 18)} ${t("listen")}</button></div></div>
    <input type="text" id="rs" placeholder="${t("search")}" style="margin-top:14px">
    ${block(KB.huquqlar, t("rights_t"))}${block(KB.majburiyatlar, t("duties_t"))}${block(KB.qonunlar || [], t("law_t"))}
    <p class="sm mut" style="margin-top:14px">${esc(tx(KB.manba))}. ${esc(tx(KB.eslatma))}</p>`;
  $(".bobo").style.margin = "0";
  $("#rs").oninput = e => { const q = e.target.value.toLowerCase(); document.querySelectorAll(".right").forEach(d => d.style.display = d.dataset.s.includes(q) ? "" : "none"); };
  const sayOne = x => `${x[lk][0]}. ${x[lk][1]}`; // bobo sarlavha va sharhni oddiy tilda o'qib beradi
  document.querySelectorAll(".say").forEach(b => b.onclick = e => { e.preventDefault(); e.stopPropagation(); const x = all.find(y => y.id === b.dataset.id); document.querySelector(`details[data-id="${x.id}"]`).open = true; speak(sayOne(x), null, true); });
  // barchasini ketma-ket: huquqlar, keyin majburiyatlar
  $("#all").onclick = () => {
    const list = [...KB.huquqlar, ...KB.majburiyatlar]; let i = 0;
    const next = () => { if (i >= list.length || !location.hash.startsWith("#rights")) return; const x = list[i++];
      document.querySelectorAll("details.right").forEach(d => d.open = d.dataset.id === x.id); document.querySelector(`details[data-id="${x.id}"]`)?.scrollIntoView({ behavior: "smooth", block: "center" });
      speak(sayOne(x), next, true); };
    next();
  };
}

// ---------------------------------------------------------------- narx tafovuti (dori-darmon)
let NX = { items: [], biz: null, near: [], res: null, dalil: null };
const som = v => Math.round(v).toLocaleString("ru-RU") + " so'm";
async function narxPage() {
  const C = await api("/api/narx/kategoriyalar");
  const icons = { dori: "💊", maishiy: "📺", oziq: "🥛", qurilish: "🧱", kiyim: "👕", yoqilgi: "⛽" };
  $("#view").innerHTML = `<div class="h2">${t("price_t")}</div><p class="mut sm" style="margin-top:4px">${t("price_sub")}</p>
    <div class="grid2" style="margin-top:12px;grid-template-columns:1fr 1fr 1fr">${C.kategoriyalar.map(k => `<div class="card" style="padding:12px;text-align:center;${k.holat === "faol" ? "border:2px solid var(--em)" : "opacity:.55;filter:grayscale(.6)"}">
      <div style="font-size:26px">${icons[k.id] || "•"}</div><div style="font-weight:700;font-size:13.5px;margin-top:4px">${esc(tx(k.nom))}</div>
      <span class="tag ${k.holat === "faol" ? "t-em" : "t-gr"}" style="margin-top:6px;font-size:11px">${k.holat === "faol" ? t("active") : t("soon")}</span></div>`).join("")}</div>
    <div class="stl" style="margin-top:18px">💊 ${t("pharmacy")}</div>
    <select id="nxb" style="margin-top:8px"><option value="">…</option></select>
    <label class="up" style="margin-top:10px"><span class="ic" style="background:var(--sfl);color:#9A5B07">${ic("doc")}</span><span id="nxf">${t("upload_receipt")}</span><input type="file" accept="image/*,application/pdf" id="nxu"></label>
    <div class="stl" style="margin-top:16px">${t("manual_t")}</div>
    <div style="position:relative"><input type="text" id="nxq" placeholder="${t("drug_ph")}" autocomplete="off" style="margin-top:8px"><div id="nxs"></div></div>
    <div id="nxi"></div>
    <button class="btn" id="nxc" style="margin-top:12px">${ic("check", 18)} ${t("check_btn")}</button>
    <div id="nxr"></div>
    <p class="sm mut" style="margin-top:12px">${t("src_ref")} (${C.dori_soni.toLocaleString("ru-RU")}). ${t("advisory")}.</p>`;
  geo(async (la, lo) => { NX.near = await api(`/api/businesses/near?lat=${la}&lng=${lo}&soha=dorixona`); NX.near.sort((a, b) => (b.soha === "dorixona") - (a.soha === "dorixona"));
    if (!NX.biz) NX.biz = NX.near.find(b => b.soha === "dorixona")?.id; $("#nxb").innerHTML = NX.near.map(b => `<option value="${b.id}" ${b.id === NX.biz ? "selected" : ""}>${esc(b.nom)} · ${b.masofa} ${t("m")}</option>`).join(""); });
  $("#nxb").onchange = e => NX.biz = +e.target.value;
  drawItems(); if (NX.res) drawRes();
  let tm = null;
  $("#nxq").oninput = e => { clearTimeout(tm); const q = e.target.value; tm = setTimeout(async () => {
    if (q.length < 2) { $("#nxs").innerHTML = ""; return; }
    const r = await api("/api/narx/dori?q=" + encodeURIComponent(q));
    $("#nxs").innerHTML = `<div class="card" style="padding:6px;margin-top:4px;max-height:260px;overflow:auto">${r.map(d => `<button class="store" data-id="${d.id}" style="margin-top:4px;padding:8px"><span style="flex:1"><b>${esc(d.marka)}</b><br><span class="sm mut">${esc(d.qadoq.slice(0, 80))}</span></span><b class="sm">${som(d.chakana)}</b></button>`).join("") || `<p class="mut sm">${t("not_found")}</p>`}</div>`;
    $("#nxs").querySelectorAll("[data-id]").forEach(b => b.onclick = () => { const d = r.find(x => x.id === +b.dataset.id); NX.items.push({ ref_id: d.id, nom: d.marka, qadoq: d.qadoq, referent: d.chakana, narx: "", soni: 1 }); $("#nxs").innerHTML = ""; $("#nxq").value = ""; drawItems(); });
  }, 250); };
  $("#nxu").onchange = async e => {
    const f = e.target.files[0]; if (!f) return; $("#nxf").innerHTML = `<span class="spin dk"></span> ${t("reading")}`;
    const fd = new FormData(); fd.append("file", f); fd.append("business_id", NX.biz || 0);
    try {
      const up = new FormData(); up.append("file", f); const o = await api("/api/ocr", { method: "POST", body: up }); NX.dalil = o.dalil;
      NX.res = await api("/api/narx/chek", { method: "POST", body: fd }); $("#nxf").textContent = "✓ " + f.name; drawRes();
    } catch (err) { toast(err.message); $("#nxf").textContent = t("upload_receipt"); }
  };
  $("#nxc").onclick = async () => {
    if (!NX.items.length) return toast(t("drug_ph"));
    NX.res = await api("/api/narx/tekshir", { json: { items: NX.items.map(i => ({ ref_id: i.ref_id, nom: i.nom, narx: +i.narx || 0, soni: +i.soni || 1 })), business_id: NX.biz } });
    drawRes();
  };
}
function drawItems() {
  $("#nxi").innerHTML = NX.items.map((i, k) => `<div class="card" style="margin-top:8px;padding:12px"><div class="row" style="justify-content:space-between"><b>${esc(i.nom)}</b><button class="tag t-gr" data-del="${k}">✕</button></div>
    <div class="sm mut">${esc((i.qadoq || "").slice(0, 90))}</div><div class="sm" style="margin-top:4px">${t("ref_price")}: <b>${som(i.referent)}</b></div>
    <div class="grid2" style="margin-top:8px;grid-template-columns:2fr 1fr"><input type="number" inputmode="numeric" placeholder="${t("paid")}" value="${i.narx}" data-k="${k}" class="nxp"><input type="number" value="${i.soni}" min="1" data-k="${k}" class="nxn"></div></div>`).join("");
  document.querySelectorAll(".nxp").forEach(e => e.oninput = () => NX.items[+e.dataset.k].narx = e.value);
  document.querySelectorAll(".nxn").forEach(e => e.oninput = () => NX.items[+e.dataset.k].soni = e.value);
  document.querySelectorAll("[data-del]").forEach(b => b.onclick = () => { NX.items.splice(+b.dataset.del, 1); drawItems(); });
}
function drawRes() {
  const r = NX.res; if (!r) return;
  const card = x => x.holat === "oshirilgan" || x.holat === "me'yorda" ? `<div class="card" style="margin-top:8px;padding:12px;border:2px solid ${x.holat === "oshirilgan" ? "var(--cor)" : "var(--em)"}">
      <div class="row" style="justify-content:space-between"><b>${esc(x.ref.marka)}</b><span class="tag ${x.holat === "oshirilgan" ? "t-red" : "t-em"}">${x.holat === "oshirilgan" ? `${t("over")} +${x.foiz}%` : t("normal")}</span></div>
      <div class="sm mut">${esc(x.ref.qadoq.slice(0, 90))}</div>
      <div class="kv"><span>${t("ref_price")}</span><b>${som(x.referent)}</b></div><div class="kv"><span>${t("paid")}</span><b style="color:${x.holat === "oshirilgan" ? "var(--cor)" : "inherit"}">${som(x.tolangan)}</b></div>
      ${x.holat === "oshirilgan" ? `<div class="kv"><span>${t("extra_paid")} × ${x.soni}</span><b style="color:var(--cor)">+${som(x.jami_farq)}</b></div>` : ""}</div>`
    : `<div class="card" style="margin-top:8px;padding:12px;border:2px dashed var(--sf)"><b>${esc(x.nom || "")}</b> · ${som(x.tolangan || 0)}<div class="sm mut">${x.holat === "tanlang" ? t("choose_drug") : t("not_found")}</div>
      ${(x.nomzodlar || []).map(d => `<button class="store pick" data-id="${d.id}" data-nom="${esc(x.nom || "")}" data-narx="${x.tolangan}" data-soni="${x.soni || 1}" style="padding:8px"><span style="flex:1"><b>${esc(d.marka)}</b><br><span class="sm mut">${esc(d.qadoq.slice(0, 70))}</span></span><b class="sm">${som(d.chakana)}</b></button>`).join("")}</div>`;
  $("#nxr").innerHTML = (r.oshirilgan ? `<div class="card" style="margin-top:14px;background:#FBE0DA;border:2px solid var(--cor)"><b style="color:#B4321C">⚠ ${t("diff_found")}: ${r.oshirilgan}</b><div class="sm">${t("extra_paid")}: <b>${som(r.jami_ortiqcha)}</b>${r.business ? ` · ${esc(r.business.nom)}` : ""}</div></div>`
      : (r.natijalar.some(x => x.holat === "me'yorda") ? `<div class="card" style="margin-top:14px;background:var(--eml);border:2px solid var(--em)"><b style="color:var(--em)">✓ ${t("all_ok")}</b></div>` : "")) +
    r.natijalar.map(card).join("") +
    (r.murojaat_taklifi ? `<button class="btn" id="nxs2" style="margin-top:12px">${ic("send", 18)} ${ME ? t("claim_send") : t("login_send")} → ${orgShort("RAQOBAT")}</button>` : "");
  document.querySelectorAll(".pick").forEach(b => b.onclick = async () => {
    NX.res = await api("/api/narx/tekshir", { json: { items: [{ ref_id: +b.dataset.id, nom: b.dataset.nom, narx: +b.dataset.narx, soni: +b.dataset.soni }], business_id: NX.biz } });
    drawRes();
  });
  if (r.oshirilgan) speak(`${t("diff_found")}. ${t("extra_paid")}: ${Math.round(r.jami_ortiqcha)} so'm.`);
  if ($("#nxs2")) $("#nxs2").onclick = async () => {
    const b = $("#nxs2"); b.disabled = true; b.innerHTML = '<span class="spin"></span>';
    try {
      if (!ME) await login();
      const c = await api("/api/complaints", { json: { text: r.murojaat_taklifi.matn, business_id: NX.biz, dalillar: NX.dalil ? [NX.dalil] : [], lang: LANG } });
      NX = { items: [], biz: NX.biz, near: NX.near, res: null, dalil: null }; location.hash = "#c/" + c.id;
    } catch (e) { toast(e.message); b.disabled = false; b.textContent = t("claim_send"); }
  };
}

// ---------------------------------------------------------------- kamera: chek / yorliqni suratga olish
let CAM = null, CAMMODE = "dori";
function camStop() { if (CAM) { CAM.getTracks().forEach(x => x.stop()); CAM = null; } }
window.addEventListener("hashchange", () => { if (!location.hash.startsWith("#kamera")) camStop(); });
async function kameraPage() {
  $("#view").innerHTML = `<div class="row" style="justify-content:space-between"><div class="h2">${t("cam_t")}</div><a href="#home" class="ib">${ic("back", 20)}</a></div>
    <div class="seg" style="margin-top:10px"><button data-m="dori" class="${CAMMODE === "dori" ? "on" : ""}">${t("cam_mode_drug")}</button><button data-m="yorliq" class="${CAMMODE === "yorliq" ? "on" : ""}">${t("cam_mode_label")}</button></div>
    <div class="cam"><video id="cv" autoplay playsinline muted></video><div class="frame"><i></i><i></i><i></i><i></i></div><div class="scan" id="csc"></div><div class="flash" id="cfl"></div></div>
    <p class="sm mut" style="text-align:center;margin-top:8px" id="chn">${t("cam_hint")}</p>
    <div class="row" style="justify-content:center;gap:26px;margin-top:6px">
      <label class="ib big" title="${t("from_gallery")}">${ic("doc", 22)}<input type="file" accept="image/*,application/pdf" id="cg" hidden></label>
      <button class="shutter" id="csh"></button><span class="ib big" style="visibility:hidden"></span></div>
    <div id="cres"></div>`;
  document.querySelectorAll(".seg button").forEach(b => b.onclick = () => { CAMMODE = b.dataset.m; document.querySelectorAll(".seg button").forEach(x => x.classList.toggle("on", x === b)); });
  try {
    CAM = await navigator.mediaDevices.getUserMedia({ video: { facingMode: { ideal: "environment" }, width: { ideal: 1920 }, height: { ideal: 1080 } } });
    $("#cv").srcObject = CAM;
  } catch (e) { $("#chn").textContent = t("cam_none"); $("#cv").style.display = "none"; }
  $("#cg").onchange = e => e.target.files[0] && camProcess(e.target.files[0]);
  $("#csh").onclick = () => {
    const v = $("#cv"); if (!CAM || !v.videoWidth) return $("#cg").click();
    const c = document.createElement("canvas"); c.width = v.videoWidth; c.height = v.videoHeight; c.getContext("2d").drawImage(v, 0, 0);
    $("#cfl")?.classList.add("on"); setTimeout(() => $("#cfl")?.classList.remove("on"), 250);
    c.toBlob(b => camProcess(new File([b], "kamera.jpg", { type: "image/jpeg" })), "image/jpeg", 0.92);
  };
}
async function camProcess(file) {
  $("#csc")?.classList.add("on"); $("#cres").innerHTML = `<div style="text-align:center;padding:14px"><span class="spin dk"></span> ${t("reading")}</div>`;
  try {
    const up = new FormData(); up.append("file", file);
    const o = await api("/api/ocr", { method: "POST", body: up });
    if (CAMMODE === "dori") {
      const fd = new FormData(); fd.append("file", file); fd.append("business_id", NX.biz || 0);
      try { NX.res = await api("/api/narx/chek", { method: "POST", body: fd }); NX.dalil = o.dalil; camStop(); location.hash = "#narx"; }
      catch (e) { NX.dalil = o.dalil; toast(e.message); camStop(); location.hash = "#narx"; }
    } else {
      // murojaat ustasiga dalil sifatida o'tkazamiz
      W = { step: 2, text: "", dalillar: [o.dalil], ocr: null, ocrList: [Object.assign({}, o, { loading: false })], lat: null, lng: null, biz: null, near: [], preview: null };
      if (o.ocr?.ok) { W.ocr = { ...o.ocr }; if (o.ocr.muddati_otgan) W.text = `${o.ocr.mahsulot || "Mahsulot"} sotib oldim, yaroqlilik muddati (${o.ocr.yaroqlilik_muddati}) o'tib ketgan.`; }
      camStop(); W.step = W.text ? 2 : 1; location.hash = "#new";
    }
  } catch (e) { toast(e.message); if ($("#cres")) $("#cres").innerHTML = ""; }
  $("#csc")?.classList.remove("on");
}

// ---------------------------------------------------------------- profil: OneID va tariflar
async function profile() {
  await loadMe();
  const P = await api("/api/plans");
  const price = p => p.narx ? `${p.narx.toLocaleString("ru-RU")} ${t("per_month")}` : t("free");
  $("#view").innerHTML = `<div class="h2">${t("nav_profile")}</div>
   ${ME ? `<div class="card" style="margin-top:12px"><div class="row"><div class="av" style="width:54px;height:54px;background:var(--eml);display:grid;place-items:center;color:var(--em)">${ic("user", 28)}</div>
      <div style="flex:1"><b style="font-size:17px">${esc(ME.fio)}</b><div class="sm mut">OneID · ${esc(ME.manba === "oneid-demo" ? t("oneid_demo_note") : "sso.egov.uz")}</div></div></div>
      <div class="kv" style="margin-top:10px"><span>${t("born")}</span><b>${esc(ME.tugilgan)}</b></div><div class="kv"><span>${t("address")}</span><b>${esc(tx(ME.manzil))}</b></div><div class="kv"><span>JSHSHIR</span><b>${esc(ME.jshshir)}</b></div>
      <div class="kv"><span>${t("credits")}</span><span style="flex:1;max-width:170px"><div class="bar"><i style="width:${100 * ME.kredit_qoldi / ME.kredit_limit}%"></i></div></span><b>${ME.kredit_qoldi}/${ME.kredit_limit}</b></div>
      <div class="grid2" style="margin-top:10px"><button class="btn sec" id="pk">${t("buy_pack")}</button><button class="btn ghost" id="lo">${t("logout")}</button></div></div>`
    : `<div class="card" style="margin-top:12px;text-align:center"><p class="mut">${t("need_login")}</p><button class="btn" id="li" style="margin-top:12px">${ic("user", 20)} ${t("login_oneid")}</button><p class="sm mut" style="margin-top:8px">${t("oneid_demo_note")}</p></div>`}
   <div class="stl" style="margin-top:18px">${t("plans_t")}</div>
   ${Object.entries(P.plans).map(([k, p]) => `<div class="card" style="margin-top:10px;${ME?.plan === k ? "border:2px solid var(--em)" : ""}">
      <div class="row" style="justify-content:space-between"><b class="L" style="font-size:20px">${p.nom}</b><b>${price(p)}</b></div>
      <div class="sm mut">${p.kredit} ${t("credits").toLowerCase()} / oy</div>
      <ul class="sm" style="margin:8px 0 0 18px">${p.imkoniyat.map(x => `<li>${esc(tx(x))}</li>`).join("")}</ul>
      ${ME ? (ME.plan === k ? `<span class="tag t-em" style="margin-top:10px">${t("current")}</span>` : `<button class="btn ${k === "premium" ? "" : "ghost"} pl" data-p="${k}" style="margin-top:10px">${t("choose")}</button>`) : ""}</div>`).join("")}
   <div class="card" style="margin-top:10px"><div class="sm">${Object.entries(P.narx).map(([k, v]) => `<div class="kv"><span>${{ chat: "Bobo javobi", huquqiy_baho: "Huquqiy baho", advokat: "AI advokat" }[k]}</span><b>${v} kr</b></div>`).join("")}</div></div>
   <p class="sm mut" style="margin-top:10px">${t("plans_note")}</p>`;
  if ($("#li")) $("#li").onclick = async () => { await login(); profile(); };
  if ($("#lo")) $("#lo").onclick = logout;
  if ($("#pk")) $("#pk").onclick = async () => { ME = await api("/api/kredit/paket", { method: "POST" }); profile(); };
  document.querySelectorAll(".pl").forEach(b => b.onclick = async () => { ME = await api("/api/plan", { json: { plan: b.dataset.p } }); toast(ME.plan_info.nom); profile(); });
}

if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js").catch(() => { });
loadMe().then(route);
