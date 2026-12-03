// 4 xil ko'rinish: o'zbek (lotin), o'zbek (kirill), rus, ingliz
const LANGS = [["uz", "UZ"], ["uzc", "ЎЗ"], ["ru", "RU"], ["en", "EN"]];

function lat2cyr(s) {
  if (!s) return s;
  const pairs = [["O'", "Ў"], ["o'", "ў"], ["G'", "Ғ"], ["g'", "ғ"], ["O‘", "Ў"], ["o‘", "ў"], ["G‘", "Ғ"], ["g‘", "ғ"],
    ["Sh", "Ш"], ["SH", "Ш"], ["sh", "ш"], ["Ch", "Ч"], ["CH", "Ч"], ["ch", "ч"], ["Yo", "Ё"], ["yo", "ё"], ["Yu", "Ю"], ["yu", "ю"],
    ["Ya", "Я"], ["ya", "я"], ["Ye", "Е"], ["ye", "е"], ["ng", "нг"]];
  const one = { a: "а", b: "б", d: "д", e: "е", f: "ф", g: "г", h: "ҳ", i: "и", j: "ж", k: "к", l: "л", m: "м", n: "н", o: "о", p: "п", q: "қ", r: "р", s: "с", t: "т", u: "у", v: "в", x: "х", y: "й", z: "з", "'": "ъ", "’": "ъ" };
  let out = "", i = 0;
  // HTML teglari va {o'zgaruvchi}larni o'zgartirmaymiz
  while (i < s.length) {
    if (s[i] === "<") { const j = s.indexOf(">", i); out += s.slice(i, j + 1); i = j + 1; continue; }
    if (s[i] === "{") { const j = s.indexOf("}", i); out += s.slice(i, j + 1); i = j + 1; continue; }
    let hit = false;
    for (const [l, c] of pairs) if (s.startsWith(l, i)) { out += c; i += l.length; hit = true; break; }
    if (hit) continue;
    const ch = s[i], lo = ch.toLowerCase();
    if (lo === "e" && (i === 0 || /[\s"(«-]/.test(s[i - 1]))) { out += ch === lo ? "э" : "Э"; i++; continue; }
    if (one[lo]) { out += ch === lo ? one[lo] : one[lo].toUpperCase(); i++; continue; }
    out += ch; i++;
  }
  return out;
}

const T = {
  brand_sub: ["Iste'molchi himoyasi", "Защита потребителей", "Consumer protection"],
  nav_home: ["Bosh sahifa", "Главная", "Home"], nav_new: ["Murojaat", "Обращение", "Complaint"],
  nav_my: ["Murojaatlarim", "Мои обращения", "My complaints"], nav_rights: ["Huquqlar", "Права", "Rights"],
  hello: ["Assalomu alaykum! Men Donishmand boboman.", "Здравствуйте! Я — Донишманд бобо.", "Hello! I am Donishmand bobo."],
  hello_sub: ["Xarid bilan bog'liq muammoingizni ayting — maslahat beraman va murojaatni kerakli idoraga yo'naltiraman.",
    "Расскажите о проблеме с покупкой — я дам совет и направлю обращение в нужный орган.",
    "Tell me about a problem with a purchase — I will advise you and route your complaint to the right authority."],
  mic_hint: ["Bosing va gapiring", "Нажмите и говорите", "Tap and speak"], mic_stop: ["To'xtatish", "Остановить", "Stop"],
  ask_ph: ["Savolingizni yozing…", "Напишите вопрос…", "Type your question…"],
  q1: ["Muddati o'tgan mahsulot sotishdi", "Продали просроченный товар", "I was sold an expired product"],
  q2: ["Chek bermadi", "Не дали чек", "No receipt was given"], q3: ["Pulimni qaytarishmayapti", "Не возвращают деньги", "They won't refund me"],
  q4: ["Reklama aldadi", "Реклама обманула", "Misleading advert"],
  file_complaint: ["Murojaat yuborish", "Отправить обращение", "File a complaint"],
  thinking: ["Bobo o'ylayapti…", "Бобо думает…", "Bobo is thinking…"], listening: ["Eshityapman…", "Слушаю…", "Listening…"],
  sources: ["Manba", "Источник", "Source"], advisory: ["Maslahat tavsiyaviy xarakterda", "Совет носит рекомендательный характер", "Advice is for guidance only"],
  // wizard
  w_title: ["Yangi murojaat", "Новое обращение", "New complaint"],
  s1: ["Nima bo'ldi?", "Что случилось?", "What happened?"], s2: ["Dalil", "Доказательства", "Evidence"], s3: ["Joy", "Место", "Place"], s4: ["AI natija", "Результат AI", "AI result"],
  s1_ph: ["Masalan: bugun do'kondan sut oldim, muddati o'tib ketgan ekan, chek ham berishmadi…",
    "Например: сегодня купил молоко, срок годности истёк, чек не дали…", "E.g.: I bought milk today, it was past its expiry date and no receipt was given…"],
  or_speak: ["yoki ovoz bilan ayting", "или скажите голосом", "or say it out loud"],
  next: ["Davom etish", "Далее", "Next"], back: ["Orqaga", "Назад", "Back"], skip: ["O'tkazib yuborish", "Пропустить", "Skip"],
  photo_label: ["Yorliqni rasmga olish", "Сфотографировать этикетку", "Photograph the label"],
  upload_doc: ["Chek / kafolat yuklash (rasm yoki PDF)", "Загрузить чек / гарантию (фото или PDF)", "Upload receipt / warranty (photo or PDF)"],
  reading: ["AI hujjatni o'qiyapti…", "AI читает документ…", "AI is reading the document…"],
  ocr_fail: ["Avtomatik o'qib bo'lmadi — sanani o'zingiz kiriting", "Не удалось распознать — введите дату вручную", "Couldn't read it — enter the date manually"],
  exp_date: ["Yaroqlilik muddati", "Срок годности", "Expiry date"], no_receipt: ["Chek berilmadi / fiskal emas", "Чек не выдан / не фискальный", "No receipt / not fiscal"],
  check: ["Tekshirish", "Проверить", "Check"], expired: ["Muddati o'tgan", "Просрочено", "Expired"], days_ago: ["kun oldin", "дн. назад", "days ago"],
  valid: ["Muddati o'tmagan", "Срок не истёк", "Not expired"],
  locate: ["Joylashuvimni aniqlash", "Определить моё местоположение", "Detect my location"],
  near_title: ["Yaqin atrofdagi savdo nuqtalari", "Торговые точки рядом", "Nearby stores"],
  demo_loc: ["Joylashuv olinmadi — demo uchun Chilonzor tumani ko'rsatildi", "Геолокация недоступна — для демо показан Чиланзар", "Location unavailable — showing Chilonzor for the demo"],
  m: ["m", "м", "m"], sample: ["namuna", "образец", "sample"],
  routing: ["Yo'naltirish (AI tavsiyasi)", "Маршрутизация (рекомендация AI)", "Routing (AI recommendation)"],
  type: ["Muammo turi", "Тип проблемы", "Problem type"], severity: ["Jiddiylik", "Серьёзность", "Severity"], confidence: ["Ishonch", "Уверенность", "Confidence"],
  keywords: ["Qaror asoslari", "Основания решения", "Decision cues"], human: ["Yakuniy qarorni mas'ul xodim qabul qiladi", "Окончательное решение принимает сотрудник", "A responsible officer makes the final decision"],
  claim: ["Sotuvchiga talabnoma", "Претензия продавцу", "Claim to the seller"], download: ["Yuklab olish", "Скачать", "Download"],
  send: ["Yuborish", "Отправить", "Send"], sent: ["Murojaat yuborildi!", "Обращение отправлено!", "Complaint sent!"],
  sent_sub: ["Qo'mitaning rasmiy boshqarmasiga yuborildi. Holatini shu yerda kuzatasiz.", "Направлено в официальное управление комитета. Статус можно отслеживать здесь.", "Sent to the committee's official department. Track its status here."],
  empty_my: ["Hali murojaat yo'q", "Обращений пока нет", "No complaints yet"],
  st_yuborildi: ["Yuborildi", "Отправлено", "Sent"], st_boshqarmada: ["Rasmiy boshqarmada", "В управлении", "At the department"],
  st_organda: ["O'rganilmoqda", "На рассмотрении", "Under review"], st_mchj_javob: ["Javob berildi", "Получен ответ", "Answered"],
  st_hal_qilindi: ["Hal qilindi", "Решено", "Resolved"], st_rad_etildi: ["Rad etildi", "Отклонено", "Rejected"],
  st_xabar: ["Sizga xabar", "Уведомление", "Notification"],
  legal: ["Qonuniy asos", "Правовое основание", "Legal basis"],
  chat_claim: ["Ariza — shu yerning o'zida", "Заявление — прямо здесь", "Complaint — right here"],
  claim_send: ["Arizani yuborish", "Отправить заявление", "Send complaint"],
  claim_sent: ["Arizangiz yuborildi", "Ваше заявление отправлено", "Your complaint was sent"],
  attach: ["Rasm / chek qo'shish", "Добавить фото / чек", "Attach photo / receipt"],
  more_detail: ["Batafsil (4 qadam)", "Подробно (4 шага)", "Detailed form (4 steps)"],
  art25: ["Murojaat 5 kun ichida vakolatli organga yuboriladi va sizga xabar beriladi (O'RQ-445, 25-modda)", "Обращение будет направлено в уполномоченный орган в течение 5 дней, вы получите уведомление (ЗРУ-445, ст. 25)", "The complaint is forwarded to the competent body within 5 days and you are notified (Law ZRU-445, art. 25)"],
  nav_profile: ["Profil", "Профиль", "Profile"],
  login_oneid: ["OneID orqali kirish", "Войти через OneID", "Sign in with OneID"],
  oneid_demo_note: ["Demo rejim: sintetik OneID profili ishlatiladi", "Демо-режим: используется синтетический профиль OneID", "Demo mode: a synthetic OneID profile is used"],
  logout: ["Chiqish", "Выйти", "Sign out"], born: ["Tug'ilgan sana", "Дата рождения", "Date of birth"], address: ["Yashash joyi", "Место жительства", "Residence"],
  plans_t: ["Tariflar", "Тарифы", "Plans"], credits: ["Kredit", "Кредиты", "Credits"], per_month: ["so'm/oy", "сум/мес", "UZS/mo"], free: ["Bepul", "Бесплатно", "Free"],
  choose: ["Tanlash", "Выбрать", "Choose"], current: ["Joriy tarif", "Текущий тариф", "Current plan"], buy_pack: ["+100 kredit (10 000 so'm)", "+100 кредитов (10 000 сум)", "+100 credits (10,000 UZS)"],
  plans_note: ["Murojaat yuborish har doim bepul. Narxlar taxminiy (demo), to'lov — Click/Payme orqali keyingi bosqichda.", "Отправка обращений всегда бесплатна. Цены ориентировочные (демо), оплата через Click/Payme — на следующем этапе.", "Filing complaints is always free. Prices are indicative (demo); Click/Payme payments come next."],
  check_t: ["Mantiqiy tekshiruv", "Логическая проверка", "Logic check"], valid_ok: ["Murojaat asosli", "Обращение обосновано", "Complaint is well-founded"],
  arzimas: ["Jiddiy huquqbuzarlik emas", "Не серьёзное нарушение", "Not a serious violation"], tegishli_emas: ["Iste'molchi huquqlariga tegishli emas", "Не относится к правам потребителей", "Not a consumer-rights matter"],
  deal_t: ["Sotuvchi bilan kelishish", "Договориться с продавцом", "Settle with the seller"], copy: ["Nusxa olish", "Копировать", "Copy"], copied: ["Nusxa olindi", "Скопировано", "Copied"],
  rewrite: ["Muammo jiddiyroq — batafsil yozaman", "Проблема серьёзнее — опишу подробнее", "It's more serious — I'll describe it"],
  gov_claim: ["Davlat organiga ariza", "Заявление в госорган", "Application to the authority"],
  legal_eval: ["Huquqiy baho (Pro)", "Правовая оценка (Pro)", "Legal assessment (Pro)"], locked_pro: ["Pro tarifida", "В тарифе Pro", "In Pro plan"],
  need_login: ["Ariza OneID ma'lumotlaringiz bilan imzolanadi — avval kiring", "Заявление подписывается данными OneID — сначала войдите", "The application is signed with your OneID data — sign in first"],
  login_send: ["OneID bilan kirib yuborish", "Войти через OneID и отправить", "Sign in with OneID and send"],
  evidence: ["Dalillar", "Доказательства", "Evidence"], sealed: ["muhrlangan", "опечатано", "sealed"],
  rate_t: ["Holatni baholang", "Оцените решение", "Rate the outcome"],
  rate_note: ["Iltimos, faqat insof bilan baholang — bahongiz sotuvchining reytingiga ta'sir qiladi.", "Пожалуйста, оценивайте честно — оценка влияет на рейтинг продавца.", "Please rate honestly — your rating affects the seller's score."],
  rate_send: ["Bahoni yuborish", "Отправить оценку", "Send rating"], rated: ["Sizning bahoyingiz", "Ваша оценка", "Your rating"],
  listen: ["Bobo tushuntirsin", "Пусть бобо объяснит", "Let bobo explain"], law_t: ["Murojaatlar qonuni", "Закон об обращениях", "Law on appeals"],
  advocate: ["AI advokat (Premium)", "AI-адвокат (Premium)", "AI advocate (Premium)"],
  st_dalil: ["Dalil saqlandi", "Доказательства сохранены", "Evidence saved"],
  deadline28: ["Ko'rib chiqish muddati (28-modda)", "Срок рассмотрения (ст. 28)", "Review deadline (art. 28)"],
  price_t: ["Narx tekshiruvi", "Проверка цен", "Price check"],
  price_sub: ["Chekdagi narxni belgilangan referent narx bilan solishtiramiz", "Сравниваем цену в чеке с установленной референтной ценой", "We compare the receipt price with the official reference price"],
  soon: ["Tez kunda", "Скоро", "Coming soon"], active: ["Faol", "Активно", "Active"],
  pharmacy: ["Dorixona", "Аптека", "Pharmacy"], upload_receipt: ["Chekni yuklash (rasm yoki PDF)", "Загрузить чек (фото или PDF)", "Upload receipt (photo or PDF)"],
  manual_t: ["Qo'lda tekshirish", "Проверить вручную", "Check manually"], drug_ph: ["Dori nomi (masalan: Золан)", "Название лекарства", "Drug name"],
  paid: ["To'langan narx", "Оплачено", "Paid"], ref_price: ["Referent narx", "Референтная цена", "Reference price"], qty: ["Soni", "Кол-во", "Qty"],
  check_btn: ["Tekshirish", "Проверить", "Check"], over: ["Qimmat sotilgan", "Завышена", "Overpriced"], normal: ["Me'yorda", "В норме", "OK"],
  choose_drug: ["Qaysi biri? Tanlang", "Какое именно? Выберите", "Which one? Choose"], not_found: ["Ro'yxatda topilmadi", "Не найдено в списке", "Not in list"],
  diff_found: ["Narx tafovuti aniqlandi", "Обнаружено завышение цены", "Price violation detected"], all_ok: ["Narxlar me'yorda", "Цены в норме", "Prices are fine"],
  extra_paid: ["ortiqcha to'lov", "переплата", "overpaid"], src_ref: ["Manba: referent narxlar ro'yxati", "Источник: список референтных цен", "Source: reference price list"],
  ask_bobo: ["Bobodan so'rash", "Спросить бобо", "Ask bobo"], chat_sub: ["Ovozli huquqiy maslahatchi", "Голосовой правовой советник", "Voice legal advisor"],
  cam_t: ["Chekni tekshirish", "Проверить чек", "Scan receipt"], cam_sub: ["Kamera bilan chek yoki yorliq", "Чек или этикетка камерой", "Receipt or label by camera"],
  price_short: ["Dori narxi referent narxdanmi?", "Цена лекарства по референту?", "Is the drug price fair?"],
  new_short: ["4 qadamda ariza", "Заявление за 4 шага", "Complaint in 4 steps"], rights_short: ["Ovozli tushuntirish", "С голосовым объяснением", "With voice explanation"],
  cam_mode_drug: ["💊 Dori cheki — narx", "💊 Чек аптеки — цена", "💊 Pharmacy receipt — price"], cam_mode_label: ["🧾 Yorliq / chek — murojaat", "🧾 Этикетка / чек — жалоба", "🧾 Label / receipt — complaint"],
  cam_hint: ["Chekni ramka ichiga joylang va tugmani bosing", "Поместите чек в рамку и нажмите кнопку", "Fit the receipt in the frame and press the button"],
  cam_none: ["Kamera ochilmadi — rasmni tanlang", "Камера недоступна — выберите фото", "Camera unavailable — choose a photo"], from_gallery: ["Galereyadan", "Из галереи", "From gallery"],
  history: ["Suhbatlar tarixi", "История чатов", "Chat history"], new_chat: ["Yangi suhbat", "Новый чат", "New chat"],
  msgs: ["xabar", "сообщ.", "messages"], no_history: ["Hali suhbat yo'q", "Пока нет чатов", "No chats yet"],
  hist_cloud: ["OneID hisobingizda saqlanadi — istalgan qurilmadan ko'rinadi", "Сохраняется в аккаунте OneID — доступно с любого устройства", "Saved to your OneID account — available on any device"],
  hist_local: ["Faqat shu qurilmada saqlanadi. OneID bilan kirsangiz, hamma qurilmada ko'rinadi.", "Хранится только на этом устройстве. Войдите через OneID — будет на всех устройствах.", "Stored on this device only. Sign in with OneID to see it everywhere."],
  sound_on: ["Ovoz yoqilgan", "Звук включён", "Sound on"], sound_off: ["Ovoz o'chirilgan", "Звук выключен", "Sound off"],
  biz_answer: ["Sotuvchi javobi", "Ответ продавца", "Seller's reply"], timeline: ["Holat", "Статус", "Status"],
  rights_t: ["Iste'molchi huquqlari", "Права потребителя", "Consumer rights"], duties_t: ["Iste'molchi majburiyatlari", "Обязанности потребителя", "Consumer duties"],
  search: ["Qidirish…", "Поиск…", "Search…"],
  sev_past: ["Past", "Низкая", "Low"], "sev_o'rta": ["O'rta", "Средняя", "Medium"], sev_yuqori: ["Yuqori", "Высокая", "High"],
  voice_off: ["Ovoz xizmati sozlanmagan — matn bilan yozing", "Голосовой сервис не настроен — напишите текстом", "Voice service not configured — please type"],
  need_text: ["Avval muammoni yozing yoki ayting", "Сначала опишите проблему", "Describe the problem first"],
  pick_store: ["Savdo nuqtasini tanlang", "Выберите торговую точку", "Choose the store"],
};
let LANG = localStorage.getItem("lang") || "uz";
function t(k) {
  const v = T[k]; if (!v) return k;
  if (LANG === "uzc") return lat2cyr(v[0]);
  return v[{ uz: 0, ru: 1, en: 2 }[LANG]];
}
function tx(s) { return LANG === "uzc" ? lat2cyr(s) : s; } // ma'lumotlar (o'zbekcha) uchun
