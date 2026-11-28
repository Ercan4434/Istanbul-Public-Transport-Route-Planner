import json
import os


KLASOR = os.path.dirname(os.path.abspath(__file__))
VARSAYILAN_GIRDI = os.path.join(KLASOR, "istanbul_ulasim.json")
VARSAYILAN_CIKTI = os.path.join(KLASOR, "durak_yogunluk_1hafta.json")

GUNLER = [
    "Pazartesi",
    "Sali",
    "Carsamba",
    "Persembe",
    "Cuma",
    "Cumartesi",
    "Pazar",
]


def duraklari_yukle(json_yolu=VARSAYILAN_GIRDI):
    if not os.path.isabs(json_yolu):
        json_yolu = os.path.join(KLASOR, json_yolu)

    with open(json_yolu, "r", encoding="utf-8") as f:
        veri = json.load(f)

    durak_listesi = []
    if isinstance(veri, dict):
        if "duraklar" in veri and isinstance(veri["duraklar"], dict):
            for ad, bilgi in veri["duraklar"].items():
                hatlar = bilgi.get("hatlar", []) if isinstance(bilgi, dict) else []
                durak_listesi.append((ad, hatlar))
        elif "hatlar" in veri and isinstance(veri["hatlar"], dict):
            seen = set()
            for hat_adi, duraklar in veri["hatlar"].items():
                if isinstance(duraklar, list):
                    for d in duraklar:
                        d_ad = d["ad"] if isinstance(d, dict) and "ad" in d else str(d)
                        if d_ad not in seen:
                            seen.add(d_ad)
                            durak_listesi.append((d_ad, [hat_adi]))
    return durak_listesi


def sentetik_haftalik_yogunluk(durak_adi, hatlar):
    """
    Hat yogunlugu, gun tipi ve saat dilimine gore 0-100 arasi
    7 gun x 24 saat yogunluk matrisi uretir.
    """
    hat_metni = " ".join(hatlar).lower()
    if any(k in hat_metni for k in ["m2", "m4", "m5", "metrobüs", "metrobus", "marmaray"]):
        hat_carpani = 1.0
    elif any(k in hat_metni for k in ["m1", "m3", "m7", "t1", "t4", "t5"]):
        hat_carpani = 0.88
    else:
        hat_carpani = 0.78

    haftalik = {}
    for gun_idx, gun_adi in enumerate(GUNLER):
        is_hafta_sonu = gun_idx >= 5
        saatlik_liste = []

        for saat in range(24):
            if saat < 5:
                baz = 4
            elif saat == 5:
                baz = 14 if not is_hafta_sonu else 8
            elif saat == 6:
                baz = 38 if not is_hafta_sonu else 15
            elif 7 <= saat <= 9:
                baz = 88 if not is_hafta_sonu else 32
            elif 10 <= saat <= 15:
                baz = 52 if not is_hafta_sonu else 64
            elif 16 <= saat <= 19:
                baz = 92 if not is_hafta_sonu else 68
            elif 20 <= saat <= 22:
                baz = 45 if not is_hafta_sonu else 55
            else:
                baz = 15 if not is_hafta_sonu else 20

            if gun_adi == "Cuma" and 17 <= saat <= 21:
                baz = min(100, int(baz * 1.06))
            elif gun_adi == "Cumartesi" and 12 <= saat <= 19:
                baz = min(100, int(baz * 1.08))

            sapma = ((sum(ord(c) for c in f"{durak_adi}-{gun_adi}-{saat}") % 13) - 6)
            deger = int(max(0, min(100, baz * hat_carpani + sapma)))
            saatlik_liste.append(deger)

        haftalik[gun_adi] = saatlik_liste

    return haftalik


def main(girdi_dosyasi=VARSAYILAN_GIRDI, cikti_dosyasi=VARSAYILAN_CIKTI):
    if not os.path.exists(girdi_dosyasi):
        print(f"Hata: '{girdi_dosyasi}' bulunamadi.", flush=True)
        return

    duraklar = duraklari_yukle(girdi_dosyasi)
    kayit = {
        "meta": {
            "aciklama": "Istanbul duraklari 1 haftalik (Pazartesi-Pazar, 00-23) sentetik yogunluk verisi (0-100)",
            "gunler": GUNLER,
            "saat_sayisi": 24,
        },
        "duraklar": {},
    }

    for durak_adi, hatlar in duraklar:
        kayit["duraklar"][durak_adi] = {
            "kaynak": "sentetik_7x24",
            "hatlar": hatlar,
            "haftalik_yogunluk": sentetik_haftalik_yogunluk(durak_adi, hatlar),
        }

    with open(cikti_dosyasi, "w", encoding="utf-8") as f:
        json.dump(kayit, f, ensure_ascii=False, indent=2)

    print(f"Tamamlandi: {len(duraklar)} durak icin 7x24 veri yazildi.", flush=True)
    print(f"Dosya: {cikti_dosyasi}", flush=True)


if __name__ == "__main__":
    main()