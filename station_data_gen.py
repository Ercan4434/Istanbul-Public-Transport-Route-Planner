import json
import os

hatlar_verisi = {
    # ------------------ METRO HATLARI ------------------
    "M1A": [
        "Atatürk Havalimanı", "DTM-İstanbul Fuar Merkezi", "Yenibosna",
        "Şirinevler", "Bahçelievler", "İncirli", "Zeytinburnu",
        "Merter", "Davutpaşa-YTÜ", "Terazidere", "Otogar", "Kocatepe",
        "Sağmalcılar", "Bayrampaşa-Maltepe", "Topkapı-Ulubatlı", "Emniyet-Fatih",
        "Aksaray", "Yenikapı"
    ],
    "M1B": [
        "Kirazlı", "Bağcılar Meydan", "Üçyüzlü", "Menderes", "Esenler", "Otogar",
        "Kocatepe", "Sağmalcılar", "Bayrampaşa-Maltepe", "Topkapı-Ulubatlı",
        "Emniyet-Fatih", "Aksaray", "Yenikapı"
    ],
    "M2": [
        "Hacıosman", "Darüşşafaka", "Atatürk Oto Sanayi", "İTÜ Ayazağa",
        "Sanayi Mahallesi", "4. Levent", "Levent", "Gayrettepe",
        "Mecidiyeköy", "Osmanbey", "Taksim", "Şişhane",
        "Haliç", "Vezneciler", "Yenikapı"
    ],
    "M2 (Seyrantepe Şubesi)": [
        "Sanayi Mahallesi", "Seyrantepe"
    ],
    "M3": [
        "Bakırköy Sahil", "Özgürlük Meydanı", "İncirli", "Haznedar", "İlkyuva",
        "Yıldıztepe", "Molla Gürani", "Kirazlı", "Yenimahalle (M3)", "Mahmutbey",
        "İSTOÇ", "İkitelli Sanayi", "Turgut Özal", "Siteler", "Başak Konutları",
        "Başakşehir-Metrokent", "Onurkent", "Şehir Hastanesi", "Toplu Konutlar",
        "Kayaşehir Merkez"
    ],
    "M4": [
        "Kadıköy", "Ayrılık Çeşmesi", "Acıbadem", "Ünalan", "Göztepe (M4)",
        "Yenisahra", "Kozyatağı", "Bostancı (M4)", "Küçükyalı (M4)", "Maltepe (M4)",
        "Huzurevi", "Gülsuyu", "Esenkent", "Hastane-Adliye", "Soğanlık", "Kartal (M4)",
        "Yakacık-Adnan Kahveci", "Pendik (M4)", "Tavşantepe", "Fevzi Çakmak-Hastane",
        "Yayalar-Şeyhli", "Kurtköy", "Sabiha Gökçen Havalimanı"
    ],
    "M5": [
        "Üsküdar", "Fıstıkağacı", "Bağlarbaşı", "Altunizade", "Kısıklı",
        "Bulgurlu", "Ümraniye", "Çarşı (M5)", "Yamanevler", "Çakmak", "Ihlamurkuyu",
        "Altınşehir", "İmam Hatip Lisesi", "Dudullu", "Necip Fazıl", "Çekmeköy",
        "Meclis", "Sarıgazi", "Sancaktepe", "Samandıra Merkez"
    ],
    "M6": [
        "Levent", "Nispetiye", "Etiler", "Boğaziçi Üni.-Hisarüstü"
    ],
    "M7": [
        "Yıldız", "Fulya", "Mecidiyeköy", "Çağlayan (M7)", "Kağıthane", "Nurtepe",
        "Alibeyköy", "Çırçır", "Veysel Karani-Akşemsettin", "Yeşilpınar",
        "Kazım Karabekir", "Yenimahalle (M7)", "Karadeniz Mahallesi",
        "Tekstilkent-Giyimkent", "Oruç Reis", "Göztepe Mahallesi", "Mahmutbey"
    ],
    "M8": [
        "Bostancı (Marmaray)", "Emin Ali Paşa", "Ayşekadın", "Kozyatağı",
        "Küçükbakkalköy", "İçerenköy", "Kayışdağı", "Mevlana", "İMES",
        "MODOKO-KEYAP", "Dudullu", "Huzur", "Parseller"
    ],
    "M9": [
        "Ataköy", "Yenibosna", "Çobançeşme", "İhlas Yuva", "Doğu Sanayi",
        "Mimar Sinan", "15 Temmuz", "Halkalı Caddesi", "Atatürk Mahallesi",
        "Bahariye (M9)", "MASKO", "İkitelli Sanayi", "Ziya Gökalp Mahallesi", "Olimpiyat"
    ],
    "M11": [
        "Gayrettepe", "Kağıthane", "Hasdal", "Kemerburgaz", "Göktürk",
        "İhsaniye", "İstanbul Havalimanı", "Kargo Terminali", "Taşoluk",
        "Arnavutköy Hastane", "İbn Haldun Üniversitesi", "Kayaşehir", 
        "Olimpiyatköy", "Halkalı Stadı", "Halkalı"
    ],

    # ------------------ MARMARAY & METROBÜS ------------------
    "Marmaray": [
        "Halkalı", "Mustafa Kemal", "Küçükçekmece (Marmaray)", "Florya (Marmaray)", "Florya Akvaryum",
        "Yeşilköy", "Yeşilyurt", "Ataköy", "Bakırköy", "Yenimahalle (Marmaray)",
        "Zeytinburnu (Marmaray)", "Kazlıçeşme", "Yenikapı", "Sirkeci", "Üsküdar",
        "Ayrılık Çeşmesi", "Söğütlüçeşme", "Feneryolu", "Göztepe (Marmaray)", "Erenköy",
        "Suadiye", "Bostancı (Marmaray)", "Küçükyalı (Marmaray)", "İdealtepe", "Süreyya Plajı",
        "Maltepe (Marmaray)", "Cevizli", "Atalar", "Başak", "Kartal (Marmaray)", "Yunus",
        "Pendik (Marmaray)", "Kaynarca", "Tersane", "Güzelyalı", "Aydıntepe", "İçmeler",
        "Tuzla", "Çayırova", "Fatih", "Osmangazi", "Darıca", "Gebze"
    ],
    "Metrobüs": [
        "Beylikdüzü Sondurak", "Beykent", "Cumhuriyet Mahallesi", "Beylikdüzü Belediye",
        "Beylikdüzü", "Güzelyurt", "Haramidere", "Haramidere Sanayi", "Saadetdere Mahallesi",
        "Mustafa Kemal Paşa", "Cihangir - Üniversite Mahallesi", "Avcılar Merkez - Üniversite Kampüsü",
        "Şükrübey", "İBB Sosyal Tesisler", "Küçükçekmece (Metrobüs)", "Cennet Mahallesi",
        "Florya (Metrobüs)", "Beşyol", "Sefaköy", "Yenibosna", "Şirinevler", "Bahçelievler",
        "İncirli", "Zeytinburnu", "Merter", "Cevizlibağ", "Topkapı",
        "Bayrampaşa - Maltepe", "Edirnekapı", "Ayvansaray",
        "Halıcıoğlu", "Okmeydanı", "Darülaceze-Perpa", "Okmeydanı Hastane", "Çağlayan (Metrobüs)", "Mecidiyeköy",
        "Zincirlikuyu", "15 Temmuz Şehitler Köprüsü", "Burhaniye", "Altunizade",
        "Acıbadem (Metrobüs)", "Uzunçayır", "Fikirtepe", "Söğütlüçeşme"
    ],

    # ------------------ TRAMVAY HATLARI ------------------
    "T1": [
        "Kabataş", "Fındıklı", "Tophane", "Karaköy", "Eminönü", "Sirkeci", "Gülhane",
        "Sultanahmet", "Çemberlitaş", "Beyazıt-Kapalıçarşı", "Laleli-İstanbul Üni.",
        "Aksaray", "Yusufpaşa", "Haseki", "Fındıkzade", "Çapa-Şehremini", "Pazartekke",
        "Topkapı", "Cevizlibağ", "Merkez Efendi", "Akşemsettin", "Mithatpaşa",
        "Seyitnizam-Akşemsettin", "Zeytinburnu", "Mehmet Akif",
        "Merter Tekstil Merkezi", "Güngören", "Akıncılar", "Soğanlı", "Yavuz Selim",
        "Güneştepe", "Bağcılar Meydan"
    ],
    "T2": [
        "Taksim", "Ağa Camii", "Galatasaray", "Odakule", "Şişhane"
    ],
    "T3": [
        "Kadıköy", "İskele Camii", "Çarşı (T3)", "Altıyol", "Bahariye (T3)", "Kilise",
        "Moda İlkokulu", "Moda Caddesi", "Mühürdar", "Damga Sokak", "Kadıköy"
    ],
    "T4": [
        "Topkapı", "Fetihkapı", "Vatan", "Edirnekapı", "Şehitlik", "Demirkapı",
        "Topçular", "Rami", "Uluyol-Bereç", "Sağmalcılar (T4)", "Bosna Çukurçeşme",
        "Ali Fuat Başgil", "Taşköprü", "Karadeniz Mahallesi", "Metris",
        "Cumhuriyet Mahallesi (T4)", "50. Yıl-Baştabya", "Hacı Şükrü",
        "Yenimahalle (T4)", "Sultançiftliği", "Cebeci", "Mescid-i Selam"
    ],
    "T5": [
        "Eminönü", "Küçükpazar", "Cibali", "Fener", "Balat", "Ayvansaray",
        "Feshane", "Eyüpsultan Teleferik", "Eyüpsultan Devlet Hastanesi",
        "Silahtarağa Mahallesi", "Üniversite", "Alibeyköy Merkez", "Alibeyköy",
        "Alibeyköy Cep Otogarı"
    ],
    "T6": [
        "Sirkeci", "Cankurtaran", "Kumkapı", "Yenikapı", "Cerrahpaşa",
        "Kocamustafapaşa", "Yedikule", "Kazlıçeşme"
    ],

    # ------------------ FÜNİKÜLER & TELEFERİK ------------------
    "F1": ["Taksim", "Kabataş"],
    "F2": ["Karaköy", "Beyoğlu"],
    "F3": ["Seyrantepe", "Vadistanbul"],
    "F4": ["Boğaziçi Üni.-Hisarüstü", "Aşiyan"],
    "TF1": ["Maçka", "Taşkışla"],
    "TF2": ["Eyüpsultan Teleferik", "Piyer Loti"]
}

# Fiziksel olarak aynı aktarma merkezinde buluşan istasyon çiftleri
YAYA_AKTARMALARI = [
    ("Ünalan", "Uzunçayır", 3.0),
    ("Bakırköy", "Özgürlük Meydanı", 3.0),
    ("Topkapı", "Topkapı-Ulubatlı", 3.5),
    ("Bayrampaşa - Maltepe", "Bayrampaşa-Maltepe", 3.5),
    ("Vezneciler", "Laleli-İstanbul Üni.", 3.0),
    ("Aksaray", "Yusufpaşa", 3.0),
    ("Şişhane", "Beyoğlu", 2.0),
    ("Kayaşehir Merkez", "Kayaşehir", 2.0),
    ("Olimpiyat", "Olimpiyatköy", 2.0),
    ("Küçükçekmece (Marmaray)", "Küçükçekmece (Metrobüs)", 2.0),
    ("Çağlayan (M7)", "Çağlayan (Metrobüs)", 5.0),
    ("Taksim", "Taşkışla", 16.0),
    ("Osmanbey", "Maçka", 17.0),
]


def get_ortalama_sure(hat_adi):
    if "Marmaray" in hat_adi:
        return 3
    elif "Metrobüs" in hat_adi:
        return 2
    elif hat_adi.startswith("M"):
        return 2.5
    elif hat_adi.startswith("T"):
        return 1.5
    elif hat_adi.startswith("F") or hat_adi.startswith("TF"):
        return 4
    return 2


def json_olustur():
    duraklar = {}
    baglantilar = {}

    for hat_adi, durak_listesi in hatlar_verisi.items():
        hat_suresi = get_ortalama_sure(hat_adi)

        for i, suanki_durak in enumerate(durak_listesi):
            duraklar.setdefault(suanki_durak, set()).add(hat_adi)
            baglantilar.setdefault(suanki_durak, [])

            if i > 0:
                baglantilar[suanki_durak].append({
                    "hedef": durak_listesi[i - 1],
                    "sure_dk": hat_suresi,
                    "hat": hat_adi
                })

            if i < len(durak_listesi) - 1:
                baglantilar[suanki_durak].append({
                    "hedef": durak_listesi[i + 1],
                    "sure_dk": hat_suresi,
                    "hat": hat_adi
                })

    # Gerçek fiziksel yaya aktarma tünellerini/üstgeçitlerini ekle
    for d1, d2, sure in YAYA_AKTARMALARI:
        if d1 in duraklar and d2 in duraklar:
            duraklar[d1].add("Yaya Aktarma")
            duraklar[d2].add("Yaya Aktarma")
            baglantilar[d1].append({"hedef": d2, "sure_dk": sure, "hat": "Yaya Aktarma"})
            baglantilar[d2].append({"hedef": d1, "sure_dk": sure, "hat": "Yaya Aktarma"})

    for durak in duraklar:
        duraklar[durak] = sorted(list(duraklar[durak]))

    nihai_veri = {
        "duraklar": duraklar,
        "baglantilar": baglantilar
    }

    bulunulan_klasor = os.path.dirname(os.path.abspath(__file__))
    dosya_yolu = os.path.join(bulunulan_klasor, "istanbul_ulasim.json")

    with open(dosya_yolu, "w", encoding="utf-8") as f:
        json.dump(nihai_veri, f, ensure_ascii=False, indent=4)

    print(f"Başarıyla {len(duraklar)} benzersiz durak JSON'a işlendi.")


if __name__ == "__main__":
    json_olustur()