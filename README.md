# Donishmand AI — iste'molchilar uchun ovozli huquqiy maslahatchi va murojaatlarni avtomatik yo'naltirish tizimi

**Raqobat qo'mitasi hakatoni · Track 02 — AI for Consumer Protection · AI-1 + AI-2**
Jamoa: **Austrom** (Bojxona qo'mitasi Bojxona instituti)

> Kod hakaton davomida (2–4 dekabr 2026) yozilgan. Barcha ma'lumotlar **sintetik**: MChJ nomlari, STIR raqamlari (`999…`), murojaatlar to'qima va haqiqiy shaxs yoki korxonaga tegishli emas.

## Muammo

Bugun iste'molchi qo'mitaga o'zi keladi. Murojaat rasmiylashtiriladi, hududga yuboriladi, xodimlar o'rganadi, javob yozadi, keyin javob iste'molchiga qaytadi. Bu haftalab vaqt oladi, ko'pchilik esa umuman murojaat qilmaydi. Bundan tashqari, muammolarning bir qismi boshqa idoralar vakolatiga kiradi:
- muddati o'tgan mahsulot → SES;
- chek berilmagani → Soliq.

## Yechim — 3 ta interfeys

| Kim uchun | Manzil | Imkoniyatlar |
|---|---|---|
| **Iste'molchi** (mobil PWA) | `/` | Donishmand bobo bilan ovozli suhbat · 4 qadamli murojaat (matn/ovoz → rasm/chek/PDF → geolokatsiya bo'yicha MChJ → AI natija) · avtomatik talabnoma · holat kuzatish · huquq va majburiyatlar · 4 til (o'zbek lotin/kirill, rus, ingliz) |
| **MChJ** (kabinet) | `/biz` | Yangi shikoyat bildirishnomasi · javob muddati sanog'i · javob yuborish · o'z reytingi |
| **Raqobat qo'mitasi** (panel) | `/panel` | KPI va grafiklar · filtrlangan murojaatlar · AI tavsiyasini tasdiqlash yoki o'zgartirish · MChJ xaritasi (🔴🟡🟢) · ogohlantirishlar · AI model metrikalari va jonli sinov |

## AI qismi

1. **Sintetik dataset**: `data/gen_dataset.py`.
   - 1800 ta belgilangan murojaat: 12 tur, 4 organ, 3 jiddiylik.
   - Shovqin qo'shilgan: kichik harf, apostrofsiz yozuv, imlo xatolari, ikkinchi muammo.
   - 90 ta namunaviy MChJ, Toshkent tumanlari koordinatalari bilan.
2. **O'zimiz o'qitgan ML model**: `ml/train.py`.
   - TF-IDF (so'z 1–2 gram + belgi 2–5 gram) va Logistic Regression.
   - Uchta vazifa: organ, tur, jiddiylik.
3. **Gibrid yo'naltirish**: `backend/ai.py`.
   - Model asosiy organni beradi.
   - Qoidalar ikkinchi muammoni topadi (masalan, «chek bermadi» → Soliq).
   - OCR dalili qo'shiladi: yorliqdagi yaroqlilik muddati bugungi sana bilan **kodda** solishtiriladi.
4. **LLM (Claude)**:
   - chek, yorliq va kafolat talonini o'qish (rasm yoki PDF → JSON);
   - Donishmand bobo javoblari (bilim bazasidan TF-IDF qidiruv natijalariga tayanadi).
5. **Ovoz**: VoiceLab STT/TTS. Bobo videosi gapirganda o'zgaradi.
6. **Xavf balli va ogohlantirishlar**: `backend/db.py`.
   - Jiddiylik bo'yicha vaznli ball va javobsiz murojaatlar.
   - Ogohlantirish qoidalari: 24 soatda ≥4 shikoyat, 7 kunda ≥3 yuqori jiddiylik, ≥3 javobsiz murojaat.
7. **Qonuniy muddat nazorati**: "Jismoniy va yuridik shaxslarning murojaatlari to'g'risida"gi Qonun (O'RQ-445), 25-modda.
   - Vakolatiga kirmaydigan murojaat besh kunlik muddatdan kechiktirmay vakolatli organga yuboriladi.
   - Murojaatchiga elektron xabar beriladi (ilovada «Sizga xabar» voqeasi).
   - Panelda «muddatida / kutilmoqda / kechikkan» nazorati bor.
8. **Chatdan ariza**: bobo muammoni tushunsa, javobni qonun normasiga asoslaydi («Qonuniy asos: …»). Arizani shu yerning o'zida yuborish kartasini chiqaradi: matn, yo'nalish, yaqin MChJ, rasm.
9. **Mantiqiy tekshiruv**: 4-model murojaatni uch toifaga ajratadi — asosli, arzimas, tegishli emas.
   - Arzimas holatda (masalan, suv shishasidagi etiketka) shikoyat qabul qilinmaydi: bobo tushuntiradi va sotuvchiga muloyim kelishuv xatini tayyorlaydi.
   - Sintetik shablonlar bir-biridan oson ajraladi (test aniqligi 100%). Real ma'lumotda qayta baholanadi.
10. **Tinchlantirish**: matn (so'zlar, undov, bosh harflar) va ovoz (balandlik, tezlik) bo'yicha hayajon aniqlanadi. Faqat shunda bobo avval tinchlantiradi va savolni qayta so'raydi; ketma-ket takrorlanmaydi.
11. **Qonunlar bazasi** (eski Donishmand formatida): `data/catalog.json` (lex.uz havolalari) → `data/articles.jsonl` (moddalar) + `data/docs.json`.
   - Ma'muriy javobgarlik kodeksi, Fuqarolik protsessual kodeksi va Konstitutsiya bazada tayyor turadi.
   - Katalogdagi qolganlari (Iste'molchilar huquqlari, Reklama, Murojaatlar qonuni, Fuqarolik kodeksi) server ishga tushganda yoki `python tools/scrape_lex.py --hammasi` bilan lex.uz dan yuklanadi.
   - Qidiruv gibrid (belgi + so'z TF-IDF). Bobo faqat shu moddalarga tayanadi va manbani «hujjat, N-modda» ko'rinishida ko'rsatadi.
12. **Ariza shabloni**: O'RQ-445, 6-modda talablari bo'yicha (F.I.Sh., yashash joyi, organning aniq nomi, mazmun, imzo). Tegishli boshqarmaga yuboriladi; ko'rib chiqish muddati — 28-modda (15 kun / bir oygacha).
13. **Dalillar**: har bir fayl SHA-256 bilan muhrlanadi va murojaat bilan birga saqlanadi.
14. **Baholash va reyting**: hal bo'lgan murojaatni iste'molchi insof bilan 1–5 baholaydi. MChJ rangi shikoyatlar soniga emas, bartaraf etish darajasiga qarab hisoblanadi: hal qilish 45%, muddatida javob 25%, baho 30%.
15. **OneID va tariflar**:
   - OneID orqali kirgan foydalanuvchidan arizada F.I.Sh. so'ralmaydi. Kalitlar bo'lmasa, demo rejimda sintetik profil ishlatiladi.
   - Tariflar: Standart (bepul, 30 kredit), Pro (huquqiy baho), Premium (AI advokat). Kredit sarfi: javob 1, huquqiy baho 5, advokat 10.
   - Murojaat yuborish har doim bepul. Narxlar taxminiy.
16. **Narx tafovuti (dori-darmon)**: referent narxlar ro'yxati — 12 732 ta qadoq, `data/referent_narxlar.csv`.
   - Iste'molchi dorixona chekini yuklaydi (AI qatorlarni o'qiydi) yoki dorini qidirib, to'lagan narxini kiritadi.
   - Tizim narxni referent chakana narx bilan solishtiradi, oshirilgan bo'lsa ogohlantiradi va bir bosishda Raqobat qo'mitasiga ariza yuboradi.
   - Panelda «Narx monitoringi» bo'limi bor.
   - Maishiy texnika, oziq-ovqat va boshqa kategoriyalar «tez kunda» holatida.
17. **Inson nazorati**:
   - AI faqat tavsiya beradi.
   - Ishonch 60% dan past bo'lsa, «inson tekshiruvi» belgisi qo'yiladi.
   - Yakuniy qarorni inspektor tasdiqlaydi.

### Natijalar (sintetik test to'plami, 360 ta)

| Vazifa | Aniqlik | Macro-F1 |
|---|---|---|
| Organ (yo'naltirish) | 96.9% | 97.0% |
| Muammo turi | 93.9% | 93.9% |
| Jiddiylik | 67.5% | 68.2% |

Mantiqiy tekshiruv modeli sintetik test to'plamida 100%, lekin bu shablonlar oddiyligidan. Jiddiylik bo'yicha natija pastroq, chunki ma'lumotda jiddiylik matndan har doim ham aniq ko'rinmaydi. Real ma'lumotlarda qayta o'qitish kerak bo'ladi.

## Ishga tushirish

```bash
pip install -r requirements.txt
cp .env.example .env    # ANTHROPIC_API_KEY, VOICELAB_API_KEY (ixtiyoriy)
uvicorn main:app --app-dir backend --reload
```

Kalitlarsiz ham ishlaydi:
- tasniflash va yo'naltirish to'liq ishlaydi;
- OCR o'rniga sana qo'lda kiritiladi;
- bobo bilim bazasidan javob beradi.

Model fayli bo'lmasa, birinchi ishga tushishda dataset yaratiladi va model avtomatik o'qitiladi.

**Render.com**:
- Build: `pip install -r requirements.txt`
- Start: `uvicorn main:app --app-dir backend --host 0.0.0.0 --port $PORT`
- Env: `PYTHON_VERSION=3.11.9`, kalitlar.

## Tuzilma

```
backend/   main.py (API) · ai.py (model + qoidalar) · db.py (SQLite, xavf, ogohlantirish) · llm.py (OCR, suhbat)
           knowledge.py (huquqlar qidiruvi, talabnoma) · voice.py (VoiceLab) · textnorm.py (kirill/lotin)
data/      gen_dataset.py · complaints_synth.csv · businesses.json · huquqlar.json · taxonomy.json
ml/        train.py · model.joblib · metrics.json
frontend/  index.html + app.js (iste'molchi) · biz.html (MChJ) · panel.html + panel.js (qo'mita) · i18n.js
```

## Cheklovlar va keyingi qadamlar

- Huquqlar bo'limidagi matn umumiy tavsif. Rasmiy qonun matni modda raqamlari bilan qo'shiladi.
- Real murojaatlar asosida qayta o'qitish rejalashtirilgan; transformer (BERT) modeli bilan solishtirish ham.
- Kelgusida:
  - qo'mita va MChJ kabinetiga rasmiy autentifikatsiya;
  - SES va Soliq tizimlari bilan API integratsiyasi;
  - elektron xat orqali MChJga xabar yuborish.
