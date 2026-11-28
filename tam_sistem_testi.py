import os
import sys
import json
import math
import traceback
from unittest.mock import patch

from PyQt6.QtWidgets import QApplication

# Proje dizinini import yoluna ekle
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from route_engine import RotaMotoru
from algorithm_module import (
    DurakAnalizYoneticisi,
    AramaGecmisiYoneticisi,
    turkce_kucuk_harf,
)
import GUI as gui_mod
from GUI import (
    ISTASYON_GPS_KOORDINATLARI,
    HAT_RENKLERI,
    DurakTrie,
    IstanbulHaritaView,
    RotaPlanlayiciPenceresi,
)

JSON_YOLU = os.path.join(BASE_DIR, "istanbul_ulasim.json")


class TestRaportoru:
    def __init__(self):
        self.basarili = 0
        self.hatali = 0
        self.uyari = 0
        self.bolum = ""

    def bolum_baslat(self, ad):
        self.bolum = ad
        print(f"\n{'=' * 62}\n{ad}\n{'=' * 62}")

    def ok(self, mesaj):
        self.basarili += 1
        print(f"  [OK]    {mesaj}")

    def hata(self, mesaj, detay=None):
        self.hatali += 1
        print(f"  [HATA]  {mesaj}")
        if detay:
            print(f"          -> {detay}")

    def uyari_ver(self, mesaj, detay=None):
        self.uyari += 1
        print(f"  [UYARI] {mesaj}")
        if detay:
            print(f"          -> {detay}")

    def ozet(self):
        print(f"\n{'=' * 62}")
        print(f"TEST ÖZETİ  |  OK: {self.basarili}  |  HATA: {self.hatali}  |  UYARI: {self.uyari}")
        print(f"{'=' * 62}")
        return self.hatali == 0


def test_veri_ve_graf(rep, motor, raw_json):
    rep.bolum_baslat("1. JSON VERİ ŞEMASI & GRAF BÜTÜNLÜĞÜ")

    if not os.path.exists(JSON_YOLU):
        rep.hata("istanbul_ulasim.json bulunamadı! Önce veri_olustur.py çalıştırın.")
        return

    if "duraklar" not in raw_json or "baglantilar" not in raw_json:
        rep.hata("JSON kök anahtarları ('duraklar', 'baglantilar') eksik.")
        return
    rep.ok(f"JSON yüklendi: {len(motor.duraklar)} durak, {len(motor.graf)} bağlantı listesi.")

    # Boş veya whitespace durak adı
    bos_duraklar = [d for d in motor.duraklar if not d or not d.strip()]
    if bos_duraklar:
        rep.hata("Boş durak adı tespit edildi.", bos_duraklar)
    else:
        rep.ok("Boş durak adı yok.")

    # İzole (hiç bağlantısı olmayan) duraklar
    izole = [d for d in motor.duraklar if not motor.graf.get(d)]
    if izole:
        rep.hata("Bağlantısız (izole) duraklar var.", izole)
    else:
        rep.ok("Tüm durakların en az bir bağlantısı var.")

    # Kırık hedef referansları ve geçersiz süreler
    kirik_hedefler = []
    gecersiz_sureler = []
    hat_seti = set()
    for u, komsular in motor.graf.items():
        if not isinstance(komsular, list):
            rep.hata(f"'{u}' bağlantısı liste değil.")
            continue
        for k in komsular:
            hedef = k.get("hedef")
            hat = k.get("hat")
            sure = k.get("sure_dk")
            if hat:
                hat_seti.add(hat)
            if hedef not in motor.duraklar:
                kirik_hedefler.append((u, hedef, hat))
            if not isinstance(sure, (int, float)) or isinstance(sure, bool) or sure <= 0:
                gecersiz_sureler.append((u, hedef, hat, sure))

    if kirik_hedefler:
        rep.hata("Graf içinde 'duraklar' sözlüğünde olmayan hedef duraklar var.", kirik_hedefler[:10])
    else:
        rep.ok("Tüm kenar hedefleri geçerli duraklara işaret ediyor.")

    if gecersiz_sureler:
        rep.hata("Sıfır, negatif veya sayısal olmayan 'sure_dk' değerleri var.", gecersiz_sureler[:10])
    else:
        rep.ok("Tüm kenar süreleri pozitif sayısal değerde.")

    # Hat rengi eşleşmesi
    renksiz_hatlar = sorted(h for h in hat_seti if h not in HAT_RENKLERI)
    if renksiz_hatlar:
        rep.uyari_ver("HAT_RENKLERI içinde tanımlı olmayan hatlar var (varsayılan renk kullanılır).", renksiz_hatlar)
    else:
        rep.ok(f"Tüm hatların ({len(hat_seti)} adet) HAT_RENKLERI karşılığı mevcut.")

    # Bilinen adas durakların ayrılmış olması
    birlesik_adas = [
        d for d in ["Florya", "Yenimahalle", "Bahariye", "Çarşı", "Göztepe", "Küçükyalı", "Maltepe", "Kartal", "Pendik"]
        if d in motor.duraklar
    ]
    if birlesik_adas:
        rep.uyari_ver("Ayrılması beklenen bazı adaş duraklar tek isimle duruyor.", birlesik_adas)
    else:
        rep.ok("Adaş durak ayrımı tutarlı görünüyor.")


def test_gps_ve_harita_koordinatlari(rep, motor, harita_view):
    rep.bolum_baslat("2. GPS KOORDİNATLARI, SİMETRİ & HARİTA ÇİZİMİ")

    eksik_gps = [d for d in motor.duraklar if d not in harita_view.durak_koordinatlari]
    if eksik_gps:
        rep.hata(f"Haritada koordinatı olmayan {len(eksik_gps)} durak var.", eksik_gps)
    else:
        rep.ok("Tüm durakların sahne koordinatı hesaplanmış durumda.")

    # İstanbul sınırları dışında uçan koordinat kontrolü
    disarida = []
    for ad, (lat, lon) in ISTASYON_GPS_KOORDINATLARI.items():
        if not (40.70 <= lat <= 41.45 and 28.35 <= lon <= 29.60):
            disarida.append((ad, lat, lon))
    if disarida:
        rep.hata("İstanbul coğrafi sınırları dışında koordinat var.", disarida)
    else:
        rep.ok("Tüm GPS koordinatları makul İstanbul sınırları içinde.")

    # Komşu istasyonlar arasında aşırı sıçrama (ör. > 0.15 derece ~ 15-17 km)
    buyuk_sicramalar = []
    for u, komsular in motor.graf.items():
        if u not in ISTASYON_GPS_KOORDINATLARI:
            continue
        lat1, lon1 = ISTASYON_GPS_KOORDINATLARI[u]
        for k in komsular:
            if k.get("hat") == "Yaya Aktarma":
                continue
            v = k.get("hedef")
            if v not in ISTASYON_GPS_KOORDINATLARI:
                continue
            lat2, lon2 = ISTASYON_GPS_KOORDINATLARI[v]
            dist = math.hypot(lat2 - lat1, lon2 - lon1)
            if dist > 0.18:
                buyuk_sicramalar.append((u, v, k.get("hat"), round(dist, 4)))
    if buyuk_sicramalar:
        rep.uyari_ver("Ardışık iki istasyon arasında büyük mesafe sıçraması tespit edildi.", buyuk_sicramalar[:10])
    else:
        rep.ok("Hat düğümleri arasında anormal mesafe sıçraması yok.")

    # Çift yönlü hatlarda gidiş-dönüş simetrisi kontrolü
    asimetrik_kenarlar = []
    for u, komsular in motor.graf.items():
        for k in komsular:
            hat = k.get("hat")
            v = k.get("hedef")
            if hat == "T3":  # T3 ring hattı tek yönlü olabilir
                continue
            ters_var = any(
                rk.get("hedef") == u and rk.get("hat") == hat
                for rk in motor.graf.get(v, [])
            )
            if not ters_var:
                asimetrik_kenarlar.append((u, v, hat))
    if asimetrik_kenarlar:
        rep.uyari_ver("Ters yönü bulunmayan kenarlar var (ring/tek yön dışındakiler).", asimetrik_kenarlar[:10])
    else:
        rep.ok("Çift yönlü hat kenarları simetrik.")


def test_rota_algoritmalari_ve_senaryolar(rep, motor):
    rep.bolum_baslat("3. ROTA MOTORU (DIJKSTRA, BFS, AKTARMA, RING, ENGEL)")

    duraklar = list(motor.duraklar.keys())
    if len(duraklar) < 2:
        rep.hata("Rota testi için yeterli durak yok.")
        return

    # Tüm ağda erişilebilirlik matrisi (ref düğümden tüm düğümlere)
    ref = "Yenikapı" if "Yenikapı" in motor.duraklar else duraklar[0]
    ulasilamayan = []
    for hedef in duraklar:
        if hedef == ref:
            continue
        sure, yol = motor.en_kisa_sure_dijkstra(ref, hedef)
        if sure is None or not yol:
            ulasilamayan.append(hedef)
    if ulasilamayan:
        rep.hata(f"'{ref}' noktasından ulaşılamayan {len(ulasilamayan)} durak var.", ulasilamayan[:15])
    else:
        rep.ok(f"'{ref}' merkezinden diğer {len(duraklar) - 1} durağın tamamına Dijkstra rotası bulunuyor.")

    # Özel senaryo 1: Beykent -> Uzunçayır tek hat (0 aktarma)
    if "Beykent" in motor.duraklar and "Uzunçayır" in motor.duraklar:
        if hasattr(motor, "en_az_aktarma_bfs"):
            akt, yol = motor.en_az_aktarma_bfs("Beykent", "Uzunçayır")
            if akt == 0:
                rep.ok("Beykent -> Uzunçayır (BFS) 0 aktarma ile bulundu.")
            else:
                rep.hata(f"Beykent -> Uzunçayır (BFS) beklenen 0 aktarma yerine {akt} aktarma döndürdü.", yol)
        else:
            rep.uyari_ver("RotaMotoru içinde 'en_az_aktarma_bfs' tanımlı değil; GUI yedeği kullanılıyor.")

    # Özel senaryo 2: T3 Ring kapanışı (Damga Sokak -> Kadıköy)
    if "Damga Sokak" in motor.duraklar and "Kadıköy" in motor.duraklar:
        sure_t3, yol_t3 = motor.en_kisa_sure_dijkstra("Damga Sokak", "Kadıköy")
        if sure_t3 is not None and abs(sure_t3 - 1.5) < 1e-6:
            rep.ok(f"T3 Ring kapanışı (Damga Sokak -> Kadıköy) doğru: {sure_t3} dk.")
        else:
            rep.hata(f"T3 Ring kapanışı hatalı: sure={sure_t3}", yol_t3)

    # Özel senaryo 3: Çağlayan (M7) <-> Çağlayan (Metrobüs) 5 dk yaya aktarması
    if "Çağlayan (M7)" in motor.duraklar and "Çağlayan (Metrobüs)" in motor.duraklar:
        sure_cag, _ = motor.en_kisa_sure_dijkstra("Çağlayan (M7)", "Çağlayan (Metrobüs)")
        if sure_cag is not None and abs(sure_cag - 5.0) < 1e-6:
            rep.ok(f"Çağlayan yaya aktarması tam 5.0 dk.")
        else:
            rep.hata(f"Çağlayan yaya aktarması beklenen 5.0 dk yerine {sure_cag} dk geldi.")

    # Özel senaryo 4: Hat kapatma / durak kapatma / temizleme
    motor.tum_engelleri_temizle()
    if "Marmaray" in motor.duraklar.get("Halkalı", []) and "Marmaray" in motor.duraklar.get("Gebze", []):
        motor.hat_kapat("Marmaray")
        s_kapali, _ = motor.en_kisa_sure_dijkstra("Halkalı", "Gebze")
        motor.tum_engelleri_temizle()
        s_acik, _ = motor.en_kisa_sure_dijkstra("Halkalı", "Gebze")
        if s_kapali is None and s_acik is not None:
            rep.ok(f"Hat kapatma/açma çalışıyor (Kapalı={s_kapali}, Açık={s_acik:.1f} dk).")
        else:
            rep.hata(f"Hat kapatma/açma beklendiği gibi çalışmadı (Kapalı={s_kapali}, Açık={s_acik}).")

    test_durak = "Taksim" if "Taksim" in motor.duraklar else duraklar[0]
    motor.durak_kapat(test_durak)
    s_d_kapali, _ = motor.en_kisa_sure_dijkstra(test_durak, ref if ref != test_durak else duraklar[-1])
    motor.tum_engelleri_temizle()
    if s_d_kapali is None:
        rep.ok(f"Kapalı başlangıç durağı ('{test_durak}') rotayı doğru engelliyor.")
    else:
        rep.hata(f"Kapalı durak '{test_durak}' için rota dönmemeliydi (süre={s_d_kapali}).")

    # Geçersiz / aynı durak kontrolleri
    s_ayni, _ = motor.en_kisa_sure_dijkstra(test_durak, test_durak)
    if s_ayni == 0.0:
        rep.ok("Aynı başlangıç/varış için süre 0.0 dk.")
    else:
        rep.uyari_ver(f"Aynı durak sorgusu beklenmedik süre döndürdü: {s_ayni}")


def test_analiz_ve_veri_yapilari(rep, motor, analiz):
    rep.bolum_baslat("4. ARAMA, SIRALAMA (MERGE/QUICK), TRIE & UNDO/REDO")

    # Binary Search tüm duraklar için
    eksik_bs = [d for d in motor.duraklar if analiz.durak_bilgisi_bul(d) is None]
    if eksik_bs:
        rep.hata(f"Binary Search ile bulunamayan {len(eksik_bs)} durak var.", eksik_bs[:10])
    else:
        rep.ok(f"Binary Search tüm {len(motor.duraklar)} durağı eksiksiz buldu.")

    # Merge Sort (alfabetik) ve Quick Sort (yoğunluk)
    alf = [x["durak"] for x in analiz.alfabetik_duraklar]
    if len(alf) == len(motor.duraklar):
        rep.ok("Alfabetik (Merge) liste uzunluğu durak sayısıyla eşleşiyor.")
    else:
        rep.hata(f"Alfabetik liste uzunluğu uyuşmuyor ({len(alf)} vs {len(motor.duraklar)}).")

    yogun_azalan = analiz.yogunluga_gore_sirala(True)
    yogun_artan = analiz.yogunluga_gore_sirala(False)
    azalan_ok = all(
        yogun_azalan[i]["yogunluk_puani"] >= yogun_azalan[i + 1]["yogunluk_puani"]
        for i in range(len(yogun_azalan) - 1)
    )
    artan_ok = all(
        yogun_artan[i]["yogunluk_puani"] <= yogun_artan[i + 1]["yogunluk_puani"]
        for i in range(len(yogun_artan) - 1)
    )
    if azalan_ok and artan_ok:
        rep.ok("Yoğunluk sıralaması (azalan ve artan) doğru.")
    else:
        rep.hata("Yoğunluk sıralamasında sıra bozukluğu var.")

    # Trie testi
    trie = DurakTrie()
    for d, h in motor.duraklar.items():
        trie.insert(d, h)
    oneriler = trie.get_autocomplete_suggestions("yen")
    if oneriler:
        rep.ok(f"DurakTrie ('yen') {len(oneriler)} öneri döndürdü.")
    else:
        rep.hata("DurakTrie ('yen') öneri döndürmedi.")

    # Undo / Redo Stack testi
    gecmis = AramaGecmisiYoneticisi()
    if gecmis.geri_al_undo() is not None or gecmis.ileri_al_redo() is not None:
        rep.hata("Boş Undo/Redo stack None döndürmedi.")
    else:
        gecmis.yeni_arama_kaydet({"s": 1})
        gecmis.yeni_arama_kaydet({"s": 2})
        u1 = gecmis.geri_al_undo()
        r1 = gecmis.ileri_al_redo()
        if u1 == {"s": 1} and r1 == {"s": 2}:
            rep.ok("Undo/Redo stack geçişleri doğru.")
        else:
            rep.hata("Undo/Redo stack geçişleri hatalı.", (u1, r1))


def test_gui_bilesenleri(rep, pencere):
    rep.bolum_baslat("5. PYQT6 ARAYÜZ, KAPALI DURAK ÇİZİMİ & MALİYET HESAPLAMA")

    hv = pencere.harita_view
    try:
        hv.haritayi_ciz(aktif_adimlar=None)
        rep.ok("Harita temel çizimi hatasız tamamlandı.")
    except Exception:
        rep.hata("Harita temel çiziminde hata oluştu.", traceback.format_exc())

    # Kapalı durak grubu çizimi (tek hatlı ve çok hatlı aktarma durağı)
    try:
        ornek_duraklar = list(pencere.motor.duraklar.keys())
        cok_hatli = next(
            (d for d, h in pencere.motor.duraklar.items() if len([x for x in h if x != "Yaya Aktarma"]) >= 2 and d in hv.durak_koordinatlari),
            ornek_duraklar[0] if ornek_duraklar else None,
        )
        if cok_hatli:
            pencere.motor.durak_kapat(cok_hatli)
            hv.haritayi_ciz(aktif_adimlar=None)
            pencere.motor.tum_engelleri_temizle()
            hv.haritayi_ciz(aktif_adimlar=None)
            rep.ok(f"Kapalı durak çizimi ('{cok_hatli}') ve geri açma hatasız çalıştı.")
    except Exception:
        rep.hata("Kapalı durak çiziminde exception oluştu!", traceback.format_exc())

    # Rota hesaplama + maliyet + adım listesi testi
    if "Yenikapı" in pencere.motor.duraklar and "Taksim" in pencere.motor.duraklar:
        try:
            pencere.baslangic_input.durak_ayarla("Yenikapı")
            pencere.varis_input.durak_ayarla("Taksim")
            pencere.rb_dijkstra.setChecked(True)
            pencere._rota_hesapla(gecmise_kaydet=True)
            adim_sayisi = pencere.rota_listesi.count()
            maliyet = pencere._maliyet_hesapla([("Yenikapı", "Başlangıç", 0.0), ("Taksim", "M2", 10.0)])
            if adim_sayisi >= 2 and maliyet > 0:
                rep.ok(f"Rota UI akışı tamamlandı ({adim_sayisi} adım, örnek maliyet={maliyet:.2f} ₺).")
            else:
                rep.hata("Rota UI akışı beklenen çıktıyı üretmedi.", (adim_sayisi, maliyet))
        except Exception:
            rep.hata("Rota UI akışında hata oluştu.", traceback.format_exc())


def main():
    rep = TestRaportoru()
    app = QApplication.instance() or QApplication(sys.argv)
    app.setStyle("Fusion")

    raw_json = {}
    if os.path.exists(JSON_YOLU):
        with open(JSON_YOLU, "r", encoding="utf-8") as f:
            raw_json = json.load(f)

    motor = RotaMotoru(JSON_YOLU)
    analiz = DurakAnalizYoneticisi(JSON_YOLU)

    test_veri_ve_graf(rep, motor, raw_json)

    # Ağ isteklerini engelleyerek pencere ve harita bileşenlerini test et
    with patch("urllib.request.urlopen", side_effect=OSError("Offline test mode")):
        pencere = RotaPlanlayiciPenceresi()
        test_gps_ve_harita_koordinatlari(rep, motor, pencere.harita_view)
        test_rota_algoritmalari_ve_senaryolar(rep, motor)
        test_analiz_ve_veri_yapilari(rep, motor, analiz)
        test_gui_bilesenleri(rep, pencere)
        pencere.close()

    basarili_mi = rep.ozet()
    sys.exit(0 if basarili_mi else 1)


if __name__ == "__main__":
    main()