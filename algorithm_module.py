import json
import os
import random
import heapq
from PyQt6.QtGui import QBrush, QColor, QPen

# ==========================================
# YARDIMCI: TÜRKÇE ALFABETİK ANAHTAR
# ==========================================
TURKCE_ALFABE = "0123456789abcçdefgğhıijklmnoöprsştuüvyz"
HARF_SIRASI = {harf: indeks for indeks, harf in enumerate(TURKCE_ALFABE)}

def turkce_kucuk_harf(metin):
    """Python'daki 'İ' -> 'i̇' birleşik nokta sorununu önleyerek Türkçe küçültür."""
    return metin.replace("İ", "i").replace("I", "ı").lower()

def turkce_anahtar(metin):
    """Merge Sort ve Binary Search'ün aynı alfabe sırasını kullanmasını sağlar."""
    temiz = turkce_kucuk_harf(metin)
    return [HARF_SIRASI.get(ch, 100 + ord(ch)) for ch in temiz]


# ==========================================
# 1. MERGE SORT (Alfabetik Durak Sıralama)
# ==========================================
def merge_sort_duraklar(durak_listesi, anahtar_fonk=lambda x: turkce_anahtar(x["durak"])):
    """
    Zaman Karmaşıklığı: Her durumda O(N log N)
    Uzay Karmaşıklığı: O(N)
    """
    if len(durak_listesi) <= 1:
        return durak_listesi

    orta = len(durak_listesi) // 2
    sol_yari = merge_sort_duraklar(durak_listesi[:orta], anahtar_fonk)
    sag_yari = merge_sort_duraklar(durak_listesi[orta:], anahtar_fonk)

    return _birlestir(sol_yari, sag_yari, anahtar_fonk)

def _birlestir(sol, sag, anahtar_fonk):
    sonuc = []
    i = j = 0

    while i < len(sol) and j < len(sag):
        if anahtar_fonk(sol[i]) <= anahtar_fonk(sag[j]):
            sonuc.append(sol[i])
            i += 1
        else:
            sonuc.append(sag[j])
            j += 1

    sonuc.extend(sol[i:])
    sonuc.extend(sag[j:])
    return sonuc


# ==========================================
# 2. QUICK SORT (Yoğunluk / Hat Sayısı Sıralama)
# ==========================================
def quick_sort_duraklar(durak_listesi, alan="yogunluk_puani", azalan=True):
    """
    Zaman Karmaşıklığı: Ortalama O(N log N), En Kötü O(N^2)
    Uzay Karmaşıklığı: O(log N) çağrı yığını
    """
    if len(durak_listesi) <= 1:
        return durak_listesi

    pivot = durak_listesi[len(durak_listesi) // 2][alan]

    if azalan:
        sol = [x for x in durak_listesi if x[alan] > pivot]
        orta = [x for x in durak_listesi if x[alan] == pivot]
        sag = [x for x in durak_listesi if x[alan] < pivot]
    else:
        sol = [x for x in durak_listesi if x[alan] < pivot]
        orta = [x for x in durak_listesi if x[alan] == pivot]
        sag = [x for x in durak_listesi if x[alan] > pivot]

    return (
        quick_sort_duraklar(sol, alan, azalan)
        + orta
        + quick_sort_duraklar(sag, alan, azalan)
    )


# ==========================================
# 3. BINARY SEARCH (Sıralı Listede Durak Arama)
# ==========================================
def binary_search_durak(sirali_duraklar, aranan_durak_adi):
    """
    Merge Sort ile alfabetik sıralanmış listede O(log N) sürede arama yapar.
    """
    sol = 0
    sag = len(sirali_duraklar) - 1
    hedef_anahtar = turkce_anahtar(aranan_durak_adi.strip())

    while sol <= sag:
        orta = (sol + sag) // 2
        mevcut_anahtar = turkce_anahtar(sirali_duraklar[orta]["durak"])

        if mevcut_anahtar == hedef_anahtar:
            return sirali_duraklar[orta]
        elif mevcut_anahtar < hedef_anahtar:
            sol = orta + 1
        else:
            sag = orta - 1

    return None


# ==========================================
# 4. STACK (Undo / Redo Arama Geçmişi Yönetimi)
# ==========================================
class OzelStack:
    """Zaman/Uzay analizi tablosu için açık push/pop/peek arayüzlü yığın."""
    def __init__(self, kapasite=20):
        self._elemanlar = []
        self.kapasite = kapasite

    def push(self, veri):
        if len(self._elemanlar) >= self.kapasite:
            self._elemanlar.pop(0)
        self._elemanlar.append(veri)

    def pop(self):
        if self.is_empty():
            return None
        return self._elemanlar.pop()

    def peek(self):
        if self.is_empty():
            return None
        return self._elemanlar[-1]

    def is_empty(self):
        return len(self._elemanlar) == 0

    def clear(self):
        self._elemanlar.clear()

    def __len__(self):
        return len(self._elemanlar)


class AramaGecmisiYoneticisi:
    def __init__(self):
        self.undo_stack = OzelStack()
        self.redo_stack = OzelStack()

    def yeni_arama_kaydet(self, arama_durumu):
        """
        Yeni bir rota hesaplandığında çağrılır.
        Örnek arama_durumu: {"baslangic": "Taksim", "varis": "Kadıköy", "sure": 34.5, ...}
        """
        self.undo_stack.push(arama_durumu)
        self.redo_stack.clear()

    def geri_al_undo(self):
        """Bir önceki arama durumuna döner."""
        if len(self.undo_stack) <= 1:
            return None
        son_durum = self.undo_stack.pop()
        self.redo_stack.push(son_durum)
        return self.undo_stack.peek()

    def ileri_al_redo(self):
        """Geri alınan arama durumunu yeniden yükler."""
        if self.redo_stack.is_empty():
            return None
        geri_yuklenen = self.redo_stack.pop()
        self.undo_stack.push(geri_yuklenen)
        return geri_yuklenen


# ==========================================
# VERİ YÖNETİMİ VE TEST SENARYOSU
# ==========================================
class DurakAnalizYoneticisi:
    def __init__(self, json_dosya_adi="istanbul_ulasim.json"):
        bulunulan_klasor = os.path.dirname(os.path.abspath(__file__))
        dosya_yolu = os.path.join(bulunulan_klasor, json_dosya_adi)

        with open(dosya_yolu, "r", encoding="utf-8") as f:
            veri = json.load(f)

        # Her durak için yapılandırılmış kayıt listesi oluştur
        # Google Maps verisi bağlanana kadar başlangıç yoğunluk puanları atanır
        random.seed(42)
        self.ham_duraklar = []
        for durak_adi, hatlar in veri["duraklar"].items():
            # Aktarma istasyonlarının yoğunluğu doğal olarak daha yüksek başlar
            taban_yogunluk = min(95, 35 + len(hatlar) * 15 + random.randint(0, 15))
            self.ham_duraklar.append({
                "durak": durak_adi,
                "hatlar": hatlar,
                "hat_sayisi": len(hatlar),
                "yogunluk_puani": taban_yogunluk
            })

        # Merge Sort ile alfabetik indeksi hazırla
        self.alfabetik_duraklar = merge_sort_duraklar(self.ham_duraklar)

    def yogunluga_gore_sirala(self, azalan=True):
        return quick_sort_duraklar(self.ham_duraklar, alan="yogunluk_puani", azalan=azalan)

    def durak_bilgisi_bul(self, durak_adi):
        return binary_search_durak(self.alfabetik_duraklar, durak_adi)


# ==========================================
# YOĞUNLUK VERİSİ YÖNETİMİ
# ==========================================
class YogunlukVerisi:
    def __init__(self, json_yolu):
        self.duraklar = {}
        try:
            with open(json_yolu, "r", encoding="utf-8") as f:
                ham = json.load(f)
            if isinstance(ham, dict):
                self.duraklar = ham.get("duraklar", {})
        except Exception:
            self.duraklar = {}

    def yogunluk_getir(self, durak_adi, gun, saat):
        saat_no = max(0, min(23, int(saat)))
        bilgi = self.duraklar.get(durak_adi)
        if not isinstance(bilgi, dict):
            return 50
        haftalik = bilgi.get("haftalik_yogunluk", {})
        saat_dizisi = haftalik.get(gun)
        if isinstance(saat_dizisi, list) and len(saat_dizisi) == 24:
            return int(max(0, min(100, saat_dizisi[saat_no])))
        return 50

    def agirlik_carpani(self, durak_adi, gun, saat, alfa=0.25):
        skor = self.yogunluk_getir(durak_adi, gun, saat)
        return 1.0 + alfa * (skor / 100.0)

    def yogunluk_renk_ve_seviye(skor):
        """
        0-100 yogunluk skoruna gore (dolgu_hex, kenar_hex, seviye_metni) dondurur.
        """
        skor = max(0, min(100, int(skor)))
        if skor < 35:
            return "#10B981", "#047857", "Düşük"      # Yeşil
        if skor < 65:
            return "#F59E0B", "#B45309", "Orta"       # Kehribar / Turuncu
        if skor < 85:
            return "#F97316", "#C2410C", "Yoğun"      # Koyu Turuncu
        return "#EF4444", "#B91C1C", "Çok Yoğun"    # Kırmızı

    def kenar_maliyeti(
        self,
        kaynak_durak,
        hedef_durak,
        baz_sure,
        gun,
        saat,
        alfa=0.25,
        aktarma_mi=False,
        aktarma_cezasi=4.0,
    ):
        carpan = self.agirlik_carpani(hedef_durak, gun, saat, alfa=alfa)
        maliyet = float(baz_sure) * carpan
        if aktarma_mi:
            # Aktarma noktasindaki yogunluk bekleme suresini de etkiler
            aktarma_carpani = self.agirlik_carpani(kaynak_durak, gun, saat, alfa=alfa * 1.2)
            maliyet += float(aktarma_cezasi) * aktarma_carpani
        return maliyet


def dijkstra_yogunluklu(
    graf,
    baslangic,
    varis,
    yogunluk_verisi,
    gun="Pazartesi",
    saat=8,
    alfa=0.25,
    yogunluk_etkili=True,
    kapali_hatlar=None,
    kapali_duraklar=None,
):
    """
    graf[u] icindeki her komsu kaydi:
      (v, baz_sure, hat_adi, aktarma_mi)
    seklinde beklenir.
    """
    kapali_hatlar = kapali_hatlar or set()
    kapali_duraklar = kapali_duraklar or set()

    if baslangic in kapali_duraklar or varis in kapali_duraklar:
        return None, float("inf"), []

    mesafe = {baslangic: 0.0}
    onceki = {}
    kuyruk = [(0.0, baslangic)]
    ziyaret_edilen = set()

    while kuyruk:
        mevcut_maliyet, u = heapq.heappop(kuyruk)
        if u in ziyaret_edilen:
            continue
        ziyaret_edilen.add(u)

        if u == varis:
            break

        for komsu in graf.get(u, []):
            v, baz_sure, hat_adi, aktarma_mi = komsu
            if v in kapali_duraklar or hat_adi in kapali_hatlar:
                continue

            if yogunluk_etkili and yogunluk_verisi is not None:
                gecis_maliyeti = yogunluk_verisi.kenar_maliyeti(
                    kaynak_durak=u,
                    hedef_durak=v,
                    baz_sure=baz_sure,
                    gun=gun,
                    saat=saat,
                    alfa=alfa,
                    aktarma_mi=aktarma_mi,
                )
            else:
                gecis_maliyeti = float(baz_sure) + (4.0 if aktarma_mi else 0.0)

            yeni_maliyet = mevcut_maliyet + gecis_maliyeti
            if yeni_maliyet < mesafe.get(v, float("inf")):
                mesafe[v] = yeni_maliyet
                onceki[v] = (u, hat_adi, gecis_maliyeti)
                heapq.heappush(kuyruk, (yeni_maliyet, v))

    if varis not in onceki and baslangic != varis:
        return None, float("inf"), []

    # Yolu ve adim detaylarini geri kur
    yol = []
    adimlar = []
    su_anki = varis
    while su_anki in onceki:
        u_onceki, hat_adi, adim_maliyeti = onceki[su_anki]
        yol.append(su_anki)
        skor = yogunluk_verisi.yogunluk_getir(su_anki, gun, saat) if yogunluk_verisi else 0
        adimlar.append({
            "from": u_onceki,
            "to": su_anki,
            "hat": hat_adi,
            "maliyet": round(adim_maliyeti, 2),
            "yogunluk": skor,
        })
        su_anki = u_onceki

    yol.append(baslangic)
    yol.reverse()
    adimlar.reverse()
    return yol, round(mesafe.get(varis, 0.0), 2), adimlar


if __name__ == "__main__":
    analiz = DurakAnalizYoneticisi()

    print("--- 1. MERGE SORT (İlk 5 Alfabetik Durak) ---")
    for d in analiz.alfabetik_duraklar[:5]:
        print(f"  {d['durak']} -> Hatlar: {d['hatlar']}")

    print("\n--- 2. QUICK SORT (En Yoğun İlk 5 İstasyon) ---")
    yogun_liste = analiz.yogunluga_gore_sirala(azalan=True)
    for d in yogun_liste[:5]:
        print(f"  {d['durak']} | Yoğunluk: %{d['yogunluk_puani']} | Hat Sayısı: {d['hat_sayisi']}")

    print("\n--- 3. BINARY SEARCH (O(log N) Sorgu) ---")
    bulunan = analiz.durak_bilgisi_bul("İncirli")
    print(f"  Aranan 'İncirli': {bulunan}")

    print("\n--- 4. STACK (Undo / Redo Testi) ---")
    gecmis = AramaGecmisiYoneticisi()
    gecmis.yeni_arama_kaydet({"baslangic": "Taksim", "varis": "Kadıköy", "sure": 32.0})
    gecmis.yeni_arama_kaydet({"baslangic": "Halkalı", "varis": "Gebze", "sure": 126.0})
    gecmis.yeni_arama_kaydet({"baslangic": "Kabataş", "varis": "Bağcılar Meydan", "sure": 46.5})

    onceki = gecmis.geri_al_undo()
    print(f"  Undo 1 -> Aktif Arama: {onceki}")
    sonraki = gecmis.ileri_al_redo()
    print(f"  Redo 1 -> Aktif Arama: {sonraki}")