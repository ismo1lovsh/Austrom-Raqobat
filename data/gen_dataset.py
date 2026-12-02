"""Sintetik ma'lumotlar generatori.

Tashkilotchilar haqiqiy murojaatlarni bermaydi, shu sabab model shu skript
yaratgan sintetik murojaatlarda o'qitiladi. Barcha matnlar, MChJ nomlari va
STIR raqamlari to'qima (namuna) — haqiqiy shaxs yoki korxonaga tegishli emas.

Natija:
  data/complaints_synth.csv  — belgilangan murojaatlar (matn, tur, organ, soha, jiddiylik)
  data/businesses.json        — Toshkent bo'yicha namunaviy MChJlar (koordinata bilan)
"""
import csv
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
rnd = random.Random(2026)

# ---------------------------------------------------------------- turlar
# tur -> (organ, soha variantlari, asosiy iboralar)
TURLAR = {
    "muddati_otgan": ("SES", ["oziq-ovqat", "dorixona", "kafe"], [
        "{mahsulot} sotib oldim, yaroqlilik muddati o'tib ketgan ekan",
        "{mahsulot}ning muddati {kun} kun oldin tugagan, lekin sotuvda turibdi",
        "do'konda muddati o'tgan {mahsulot} sotishyapti",
        "olgan {mahsulot}im eskirgan, qadoqdagi sana allaqachon o'tib ketgan",
        "{mahsulot} qadog'idagi muddat {sana} bo'lgan, bugun esa sotishdi",
        "muddati tugagan {mahsulot}ni peshtaxtaga qo'yib qo'yishgan",
        "yorliqdagi yaroqlilik muddati o'tgan, {mahsulot} buzilgan",
        "srogi o'tgan {mahsulot} sotildi",
    ]),
    "sanitariya": ("SES", ["oziq-ovqat", "kafe", "bozor"], [
        "{joy}da sanitariya holati juda yomon, hasharotlar bor",
        "{mahsulot} ichidan qurt chiqdi",
        "{joy}da go'shtni muzlatgichsiz, ochiq havoda sotishyapti",
        "ovqatdan zaharlandik, {joy}da gigiyena qoidalariga rioya qilinmaydi",
        "{mahsulot} hidi buzilgan, achib qolgan",
        "sotuvchi qo'lqopsiz, iflos qo'l bilan non beryapti",
        "{joy} oshxonasida kalamushlarni ko'rdim",
        "{mahsulot} mog'or bosgan holda sotildi",
    ]),
    "chek_berilmadi": ("SOLIQ", ["oziq-ovqat", "kiyim", "elektronika", "kafe", "bozor", "maishiy texnika"], [
        "xarid qildim, lekin sotuvchi chek bermadi",
        "{summa} so'mlik xarid uchun chek berishmadi",
        "chek so'rasam, kassa ishlamayapti deyishdi",
        "do'konda umuman chek berilmaydi",
        "fiskal chek o'rniga qo'lda yozilgan qog'oz berishdi",
        "chek bermay, chegirma qilamiz deyishdi",
        "onlayn kassa yo'q, chek talab qilsam rad etishdi",
        "chekni bermadilar, faqat naqd pul olishdi",
    ]),
    "karta_qabul_qilinmadi": ("SOLIQ", ["oziq-ovqat", "kiyim", "kafe", "elektronika", "bozor"], [
        "plastik karta qabul qilinmadi, faqat naqd pul so'rashdi",
        "terminal bor, lekin karta orqali to'lashga ruxsat berishmadi",
        "karta bilan to'lasam {foiz}% qo'shimcha haq olishdi",
        "faqat naqdga sotamiz deyishdi, terminal o'chirilgan",
        "kartadan o'tkazsangiz qimmatroq bo'ladi deyishdi",
    ]),
    "sifatsiz_tovar": ("RAQOBAT", ["elektronika", "kiyim", "maishiy texnika", "qurilish", "onlayn savdo"], [
        "{tovar} {kun} kundan keyin buzilib qoldi",
        "sotib olgan {tovar}im sifatsiz chiqdi, ishlamayapti",
        "{tovar} reklamada ko'rsatilganidek emas, nuqsonli",
        "yangi {tovar} qutidan singan holda chiqdi",
        "{tovar}ning rangi bir yuvishdayoq ketib qoldi",
        "{tovar} birinchi kunidanoq nosoz ishlayapti",
        "magazindan olgan {tovar} {kun} kunda buzilib qoldi",
        "{tovar}ning sifati juda past, darrov ishdan chiqdi",
    ]),
    "pul_qaytarilmadi": ("RAQOBAT", ["elektronika", "kiyim", "maishiy texnika", "onlayn savdo", "qurilish"], [
        "nosoz {tovar}ni qaytarib, pulimni so'radim, rad etishdi",
        "{tovar}ni almashtirib ham, pulni qaytarib ham berishmayapti",
        "{kun} kundan beri pulimni qaytarishni kutyapman",
        "qaytarilgan {tovar} uchun {summa} so'm hali ham berilmadi",
        "sotilgan tovar qaytarilmaydi deb yozib qo'yishgan, pulni bermadi",
        "qaytarishga olib borsam, qadog'i ochilgan deb olmadi",
        "{tovar} oldim, {kun} kunda buzildi, pulni qaytarishmayapti",
        "magazindan olgan {tovar}im buzildi, pulimni qaytarib berishmadi",
        "{tovar} ishlamay qoldi, pulni qaytaring desam, yo'q deyishdi",
    ]),
    "kafolat_rad": ("RAQOBAT", ["elektronika", "maishiy texnika", "qurilish"], [
        "{tovar} kafolat muddatida buzildi, lekin kafolat ta'mirini rad etishdi",
        "kafolat taloni berilmagan, endi ta'mirlashmayapti",
        "servis markazi kafolat bo'yicha {kun} kundan beri ta'mirlamayapti",
        "kafolat bor, lekin ta'mir uchun pul so'rashyapti",
        "kafolat talonini sotuvchi to'ldirmagan, endi rad etishdi",
    ]),
    "notogri_reklama": ("RAQOBAT", ["onlayn savdo", "elektronika", "xizmatlar", "kiyim"], [
        "reklamada {foiz}% chegirma deyilgan, kassada chegirma yo'q",
        "\"100% kafolat\" deb reklama qilishgan, aslida kafolat yo'q",
        "reklamadagi narx bilan do'kondagi narx boshqa",
        "Instagramdagi reklamada boshqa tovar ko'rsatilgan, boshqasini yuborishdi",
        "aksiya deb chalg'itishdi, aslida narxni oldin oshirib qo'yishgan",
        "bepul yetkazib berish deyilgan, keyin pul so'rashdi",
    ]),
    "narx_farqi": ("RAQOBAT", ["oziq-ovqat", "kiyim", "elektronika", "maishiy texnika"], [
        "peshtaxtadagi narx yorlig'i {summa} so'm, kassada qimmatroq urishdi",
        "narx yorlig'i umuman yo'q, sotuvchi o'zi xohlagan narxni aytdi",
        "javondagi narx bilan chekdagi narx farq qiladi",
        "narxni ko'rsatmay sotishdi, keyin ikki baravar ko'p olishdi",
        "ayni bir tovar har kuni boshqa narxda, yorliq almashtirilmagan",
    ]),
    "yetkazilmadi": ("RAQOBAT", ["onlayn savdo"], [
        "onlayn buyurtma qildim, {kun} kundan beri yetkazilmadi",
        "oldindan to'lov qildim, tovar kelmadi, telefonni ko'tarishmayapti",
        "saytda buyurtma berdim, boshqa tovar yuborishdi",
        "yetkazib berish muddati {kun} kunga kechikdi, pulni ham qaytarishmayapti",
        "buyurtma bekor qilindi, lekin to'lagan pulim qaytmadi",
    ]),
    "tarozi": ("OZSTANDART", ["oziq-ovqat", "bozor"], [
        "{mahsulot}ni tortib berishdi, uyda tortsam {gramm} gramm kam chiqdi",
        "tarozi noto'g'ri ko'rsatyapti, har safar kam tortishadi",
        "tarozi ostiga narsa qo'yib qo'yishgan, og'irlik kam",
        "bir kilo {mahsulot} oldim, aslida {gramm} gramm kam",
        "tarozining tamg'asi (plombasi) yo'q, ko'rsatkichi shubhali",
    ]),
    "sertifikatsiz": ("OZSTANDART", ["elektronika", "maishiy texnika", "qurilish", "kiyim"], [
        "{tovar}da muvofiqlik sertifikati yo'q, qalbaki ekan",
        "sotilayotgan {tovar} sifat sertifikatisiz, xavfli",
        "{tovar} qadog'ida ishlab chiqaruvchi haqida ma'lumot yo'q",
        "qalbaki brend {tovar} asl deb sotildi",
        "elektr {tovar}dan uchqun chiqdi, sertifikat so'rasam ko'rsatishmadi",
    ]),
}

ORGANLAR = {
    "SES": "Sanitariya-epidemiologik osoyishtalik va jamoat salomatligi qo'mitasi",
    "SOLIQ": "Soliq qo'mitasi",
    "RAQOBAT": "Raqobatni rivojlantirish va iste'molchilar huquqlarini himoya qilish qo'mitasi",
    "OZSTANDART": "Texnik jihatdan tartibga solish agentligi (O'zstandart)",
}

# ---------------------------------------------------------------- mantiqiy tekshiruv uchun
# asosli      — iste'molchi huquqi buzilgan, murojaat qilish o'rinli
# arzimas     — jiddiy huquqbuzarlik emas: tushuntirish yoki sotuvchi bilan kelishish yetarli
# tegishli_emas — iste'molchi huquqlari sohasiga kirmaydi
ARZIMAS = [
    "suv shishasida etiketka biroz yirtilgan ekan", "kassir salomlashmadi", "paket pullik ekan, 500 so'm olishdi",
    "do'kon 10 daqiqa kech ochildi", "do'konda musiqa baland qo'yilgan", "sotuvchi telefonda gaplashib turdi, biroz kutdim",
    "non biroz sovuq ekan", "kofe men xohlaganchalik issiq emas edi", "chegirma kartam esimdan chiqib qolgan, chegirma qilishmadi",
    "javonda tovarlar tartibsiz terilgan", "do'konda konditsioner ishlamayapti, biroz issiq", "qaytim mayda tangalar bilan berildi",
    "kassada navbat uzun edi", "sotuvchi rus tilida gapirdi", "suvning etiketkasi qiyshiq yopishtirilgan",
    "mahsulot rasmda kattaroq ko'ringan edi, aslida biroz kichik", "olma biroz mayda ekan", "qadoq rangi boshqacha ekan",
    "do'kon eshigi qattiq yopiladi", "sotuvchi jilmaymadi", "shokolad o'ramida bitta harf xato yozilgan",
    "parkovka joyi yo'q ekan", "do'konda wi-fi yo'q", "sotuvchi qaytim berishda sekin harakat qildi",
]
TEGISHLI_EMAS = [
    "qo'shnim kechasi shovqin qilyapti", "ishxonada maoshimni kechiktirishdi", "do'stim qarzini qaytarmayapti",
    "ko'chada chiroq yonmayapti", "maktabda o'qituvchi baho qo'ymayapti", "uy egasi ijarani oshirdi",
    "yo'lda chuqur bor, mashinam shikastlandi", "qo'shni mashinasini darvozam oldiga qo'yadi", "ish beruvchi ta'tilga chiqarmayapti",
    "avtobus jadval bo'yicha kelmayapti", "suv kechasi o'chib qoldi", "internet tezligi pasaydi, operator javob bermaydi",
    "turmush o'rtog'im bilan mulk taqsimotida kelisha olmayapmiz", "do'stim telefonimni olib qaytarmadi",
]


def asos_rows(base_rows):
    out = [{"matn": r["matn"], "asos": "asosli"} for r in rnd.sample(base_rows, 700)]
    # qisqa va savol shaklidagi asosli murojaatlar (chatda ko'p uchraydi)
    for _ in range(450):
        tur = rnd.choice(list(TURLAR))
        t = fill(rnd.choice(TURLAR[tur][2])).split(",")[0] + rnd.choice(["", ".", ", nima qilay?", ". Nima qilishim kerak?", ", qayerga murojaat qilay?", ". Yordam bering.", "?"])
        out.append({"matn": noise(t.strip()[0].upper() + t.strip()[1:]), "asos": "asosli"})
    for _ in range(420):
        t = rnd.choice(KIRISH) + rnd.choice(ARZIMAS) + "." + rnd.choice(["", "", " Shikoyat qilmoqchiman.", " Chora ko'ring.", " Bu to'g'rimi?", " Juda norozi bo'ldim."])
        out.append({"matn": noise(t.strip()[0].upper() + t.strip()[1:]), "asos": "arzimas"})
    for _ in range(300):
        t = rnd.choice(KIRISH) + rnd.choice(TEGISHLI_EMAS) + "." + rnd.choice(["", " Nima qilay?", " Shikoyat qilmoqchiman.", " Yordam bering."])
        out.append({"matn": noise(t.strip()[0].upper() + t.strip()[1:]), "asos": "tegishli_emas"})
    rnd.shuffle(out)
    return out

MAHSULOT = ["sut", "qatiq", "kolbasa", "pishloq", "non", "go'sht", "tovuq", "sharbat", "yogurt", "konserva", "shokolad",
            "bolalar ovqati", "tvorog", "qaymoq", "pechene", "baliq", "dori", "vitamin", "smetana", "muzqaymoq"]
TOVAR = ["telefon", "televizor", "muzlatgich", "kir yuvish mashinasi", "noutbuk", "quloqchin", "changyutgich", "poyabzal",
         "ko'ylak", "kurtka", "dazmol", "konditsioner", "planshet", "mikroto'lqinli pech", "gaz plita", "smart soat",
         "zaryadlovchi", "elektr choynak", "kafel", "smesitel"]
JOY = ["do'kon", "supermarket", "kafe", "oshxona", "bozor", "restoran", "fastfud", "nonvoyxona"]

KIRISH = ["", "", "", "Magazinda ", "Supermarketda ", "Assalomu alaykum. ", "Salom, ", "Iltimos yordam bering, ", "Hurmatli qo'mita, ", "Shikoyatim bor: ",
          "Bugun ", "Kecha ", "O'tgan hafta "]
QOSHIMCHA = ["", "", "", " Sotuvchi qo'pollik qildi.", " Ma'muriyat javob bermayapti.", " Iltimos, chora ko'ring.",
             " Rasmini ilova qildim.", " Chek ham bor.", " Bu birinchi marta emas.", " Boshqa xaridorlar ham norozi.",
             " Choralar ko'rilishini so'rayman.", " Telefon raqamim ilovada."]
OGIR = {"SES": [" Bolam zaharlanib, shifoxonaga tushdi.", " Oilamiz zaharlandi.", " Bu sog'liq uchun xavfli.",
                " Ko'p odamlar zaharlanishi mumkin.", " Bolalar uchun mahsulot edi, juda xavotirdaman."],
        "OZSTANDART": [" Uchqun chiqib, yong'in chiqishiga oz qoldi.", " Bu hayot uchun xavfli.", " Ko'p xaridor aldanmoqda, bu tizimli holat."],
        "RAQOBAT": [" Summa juda katta, oylik maoshim edi.", " Yuzlab xaridor aldangan.", " Bolam uchun olgan edim, zarar katta."],
        "SOLIQ": [" Bu tizimli holat, har kuni yuzlab xaridorga chek berilmaydi."]}


def fill(s):
    return (s.replace("{mahsulot}", rnd.choice(MAHSULOT)).replace("{tovar}", rnd.choice(TOVAR))
             .replace("{joy}", rnd.choice(JOY)).replace("{kun}", str(rnd.choice([2, 3, 5, 7, 10, 14, 20, 30])))
             .replace("{summa}", f"{rnd.choice([18, 45, 120, 350, 780, 1200, 4500, 9800]) * 1000:,}".replace(",", " "))
             .replace("{foiz}", str(rnd.choice([2, 3, 5, 10, 20, 30, 50])))
             .replace("{gramm}", str(rnd.choice([50, 80, 100, 150, 200, 250])))
             .replace("{sana}", f"{rnd.randint(1, 28):02d}.{rnd.randint(1, 11):02d}.2026"))


def noise(t):
    r = rnd.random()
    if r < 0.15:
        t = t.lower()
    if rnd.random() < 0.12:
        t = t.replace("'", "").replace("’", "")
    if rnd.random() < 0.08:
        t = t.replace("o'", "o").replace("g'", "g")
    if rnd.random() < 0.05 and len(t) > 30:  # kichik imlo xatosi
        i = rnd.randrange(5, len(t) - 5)
        t = t[:i] + t[i + 1:]
    return t


def jiddiylik(tur, ogir):
    if ogir:
        return "yuqori"
    base = {"muddati_otgan": [.35, .45, .2], "sanitariya": [.15, .45, .4], "chek_berilmadi": [.45, .45, .1],
            "karta_qabul_qilinmadi": [.6, .35, .05], "sifatsiz_tovar": [.3, .55, .15], "pul_qaytarilmadi": [.2, .55, .25],
            "kafolat_rad": [.3, .55, .15], "notogri_reklama": [.55, .4, .05], "narx_farqi": [.55, .4, .05],
            "yetkazilmadi": [.25, .55, .2], "tarozi": [.45, .45, .1], "sertifikatsiz": [.2, .45, .35]}[tur]
    return rnd.choices(["past", "o'rta", "yuqori"], base)[0]


def one(tur):
    organ, sohalar, shablon = TURLAR[tur]
    asosiy = fill(rnd.choice(shablon))
    ogir = rnd.random() < (0.22 if organ in ("SES", "OZSTANDART") else 0.08)
    j = jiddiylik(tur, ogir)
    if j == "past" and any(k in asosiy for k in ("zaharlan", "qurt", "kalamush", "uchqun", "mog'or")):
        j = "o'rta"
    matn = rnd.choice(KIRISH) + asosiy + "."
    # ba'zan ikkinchi muammo ham qo'shiladi (asosiy belgi o'zgarmaydi)
    if rnd.random() < 0.18:
        ikkinchi = rnd.choice([k for k in TURLAR if k != tur])
        matn += " Yana " + fill(rnd.choice(TURLAR[ikkinchi][2])) + "."
    if ogir:
        matn += rnd.choice(OGIR[organ])
    elif j == "yuqori" and rnd.random() < .5:
        matn += rnd.choice([" Juda jiddiy holat.", " Zudlik bilan tekshirish kerak.", " Katta zarar ko'rdim."])
    elif j == "past" and rnd.random() < .4:
        matn += rnd.choice([" Unchalik muhim emas, lekin xabar bermoqchiman.", " Kelgusida e'tibor berishsin."])
    matn += rnd.choice(QOSHIMCHA)
    return {"matn": noise(matn.strip()[0].upper() + matn.strip()[1:]), "tur": tur, "organ": organ,
            "soha": rnd.choice(sohalar), "jiddiylik": j}


# ---------------------------------------------------------------- MChJ
TUMANLAR = {
    "Chilonzor": (41.2756, 69.2034), "Yunusobod": (41.3640, 69.2870), "Mirobod": (41.2960, 69.2790),
    "Yakkasaroy": (41.2860, 69.2560), "Shayxontohur": (41.3220, 69.2290), "Olmazor": (41.3480, 69.2130),
    "Mirzo Ulug'bek": (41.3380, 69.3350), "Yashnobod": (41.2900, 69.3400), "Sergeli": (41.2240, 69.2190),
    "Uchtepa": (41.2930, 69.1700), "Bektemir": (41.2090, 69.3340), "Yangihayot": (41.2000, 69.2600),
}
NOM1 = ["Baraka", "Nur", "Oila", "Tez", "Barakali", "Shifo", "Yangi", "Oltin", "Ishonch", "Mehr", "Do'stlik", "Saxovat",
        "Diyor", "Zamin", "Orzu", "Sarbon", "Bunyod", "Ziyo", "Bahor", "Samo"]
NOM2 = {"oziq-ovqat": ["Market", "Savdo", "Oziq-ovqat", "Mini-market", "Supermarket"], "elektronika": ["Texnika", "Elektron", "Digital"],
        "kiyim": ["Moda", "Kiyim", "Style"], "maishiy texnika": ["Maishiy texnika", "Texno"], "kafe": ["Kafe", "Fastfud", "Oshxona"],
        "dorixona": ["Dorixona", "Farm"], "onlayn savdo": ["Online", "Shop", "Express"], "qurilish": ["Qurilish mollari", "Stroy"],
        "bozor": ["Savdo rastasi", "Bozor savdo"], "xizmatlar": ["Servis", "Xizmat"]}


def bizneslar(n=90):
    out, used = [], set()
    sohalar = list(NOM2)
    for i in range(n):
        soha = rnd.choice(sohalar + ["oziq-ovqat"] * 3 + ["elektronika", "kafe"])
        while True:
            nom = f"\"{rnd.choice(NOM1)} {rnd.choice(NOM2[soha])}\" MChJ"
            if nom not in used:
                used.add(nom); break
        tuman = rnd.choice(list(TUMANLAR))
        la, lo = TUMANLAR[tuman]
        out.append({"id": i + 1, "nom": nom, "stir": f"999{rnd.randint(100000, 999999)}", "soha": soha, "tuman": tuman,
                    "lat": round(la + rnd.uniform(-.018, .018), 5), "lng": round(lo + rnd.uniform(-.022, .022), 5),
                    "manzil": f"{tuman} tumani, {rnd.randint(1, 40)}-uy (namuna)", "namuna": True})
    # video va demo uchun aniq nom
    out[0].update({"nom": "\"Baraka Savdo\" MChJ", "soha": "oziq-ovqat", "tuman": "Chilonzor", "lat": 41.2768, "lng": 69.2049})
    return out


def main(n=1800):
    rows = []
    turlar = list(TURLAR)
    for i in range(n):
        rows.append(one(turlar[i % len(turlar)]))
    rnd.shuffle(rows)
    with open(ROOT / "complaints_synth.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["matn", "tur", "organ", "soha", "jiddiylik"])
        w.writeheader(); w.writerows(rows)
    with open(ROOT / "validity_synth.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["matn", "asos"])
        w.writeheader(); w.writerows(asos_rows(rows))
    json.dump(bizneslar(), open(ROOT / "businesses.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump({"organlar": ORGANLAR, "turlar": {k: v[0] for k, v in TURLAR.items()}, "tumanlar": TUMANLAR},
              open(ROOT / "taxonomy.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(rows)} ta murojaat, {len(bizneslar())} ta MChJ yaratildi")


if __name__ == "__main__":
    main()
