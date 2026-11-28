import os
import json
import shutil

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_YOLU = os.path.join(BASE_DIR, "istanbul_ulasim.json")
YEDEK_YOLU = os.path.join(BASE_DIR, "istanbul_ulasim_yedek.json")

# Fiziksel aktarması OLMAYAN adaş duraklar
AYRILACAK_DURAKLAR = {
    "Florya",
    "Yenimahalle",
    "Bahariye",
    "Çarşı",
    "Göztepe",
    "Zeytinburnu",
    "Bostancı",
    "Küçükyalı",
    "Maltepe",
    "Kartal",
    "Pendik",
}

# İstisna: Zeytinburnu'nda M1A, T1 ve Metrobüs aynı aktarma merkezindedir
ORTAK_MERKEZLER = {
    ("Zeytinburnu", "M1A"): "Zeytinburnu",
    ("Zeytinburnu", "T1"): "Zeytinburnu",
    ("Zeytinburnu", "Metrobüs"): "Zeytinburnu",
}

TUM_HATLAR = {
    "Marmaray", "Metrobüs", "M1A", "M1B", "M2", "M2 (Seyrantepe Şubesi)",
    "M3", "M4", "M5", "M6", "M7", "M8", "M9", "M11",
    "T1", "T2", "T3", "T4", "T5", "T6", "F1", "F2", "F3", "F4", "TF1", "TF2"
}


def durak_adi_duzelt(durak_adi, hat_adi):
    if not isinstance(durak_adi, str) or not hat_adi:
        return durak_adi
    saf_ad = durak_adi.strip()
    if (saf_ad, hat_adi) in ORTAK_MERKEZLER:
        return ORTAK_MERKEZLER[(saf_ad, hat_adi)]
    if saf_ad in AYRILACAK_DURAKLAR:
        return f"{saf_ad} ({hat_adi})"
    return durak_adi


def yapiyi_tara_ve_duzelt(veri, aktif_hat=""):
    if isinstance(veri, dict):
        nesne_hatti = veri.get("hat") or veri.get("hat_adi") or veri.get("line") or aktif_hat
        if isinstance(nesne_hatti, dict):
            nesne_hatti = aktif_hat

        for k, v in list(veri.items()):
            sonraki_hat = k if k in TUM_HATLAR else nesne_hatti
            if isinstance(v, str) and sonraki_hat and sonraki_hat != "Aktarma":
                if v.strip() in AYRILACAK_DURAKLAR:
                    veri[k] = durak_adi_duzelt(v, sonraki_hat)
            else:
                yapiyi_tara_ve_duzelt(v, sonraki_hat)

    elif isinstance(veri, list):
        for idx, eleman in enumerate(veri):
            if isinstance(eleman, str) and aktif_hat and aktif_hat != "Aktarma":
                if eleman.strip() in AYRILACAK_DURAKLAR:
                    veri[idx] = durak_adi_duzelt(eleman, aktif_hat)
            else:
                yapiyi_tara_ve_duzelt(eleman, aktif_hat)


def sahte_aktarmalari_temizle(veri):
    """Ayrılan duraklara ait yaya aktarma kayıtlarını kaldırır."""
    if isinstance(veri, dict):
        for k, v in list(veri.items()):
            if k in AYRILACAK_DURAKLAR:
                del veri[k]
                continue
            if isinstance(v, list):
                yeni_liste = []
                for x in v:
                    if isinstance(x, str) and x.strip() in AYRILACAK_DURAKLAR:
                        continue
                    if isinstance(x, dict) and any(
                        x.get(alan) in AYRILACAK_DURAKLAR
                        for alan in ("durak", "ad", "baslangic", "varis", "kaynak", "hedef")
                    ):
                        continue
                    sahte_aktarmalari_temizle(x)
                    yeni_liste.append(x)
                veri[k] = yeni_liste
            else:
                sahte_aktarmalari_temizle(v)
    elif isinstance(veri, list):
        for eleman in veri:
            sahte_aktarmalari_temizle(eleman)


if not os.path.exists(JSON_YOLU):
    raise FileNotFoundError(f"'{JSON_YOLU}' bulunamadı.")

if not os.path.exists(YEDEK_YOLU):
    shutil.copy(JSON_YOLU, YEDEK_YOLU)
else:
    shutil.copy(YEDEK_YOLU, JSON_YOLU)

with open(JSON_YOLU, "r", encoding="utf-8") as f:
    veri = json.load(f)

yapiyi_tara_ve_duzelt(veri)
sahte_aktarmalari_temizle(veri)

with open(JSON_YOLU, "w", encoding="utf-8") as f:
    json.dump(veri, f, ensure_ascii=False, indent=2)

with open(JSON_YOLU, "r", encoding="utf-8") as f:
    metin = f.read()

for d in ("Florya", "Yenimahalle", "Bahariye", "Çarşı"):
    print(f'Kalan çıplak "{d}" sayısı:', metin.count(f'"{d}"'))