import json
import os
import heapq
from collections import deque

class RotaMotoru:

    T3_RING_SIRASI = [
        "Kadıköy",
        "İskele Camii",
        "Çarşı (T3)",
        "Altıyol",
        "Bahariye (T3)",
        "Kilise",
        "Moda İlkokulu",
        "Moda Caddesi",
        "Mühürdar",
        "Damga Sokak",
        "Kadıköy",
    ]

    def __init__(self, json_dosya_adi="istanbul_ulasim.json"):
        bulunulan_klasor = os.path.dirname(os.path.abspath(__file__))
        dosya_yolu = os.path.join(bulunulan_klasor, json_dosya_adi)

        with open(dosya_yolu, "r", encoding="utf-8") as f:
            veri = json.load(f)

        self.duraklar = veri["duraklar"]         # Durak -> [Hatlar]
        self.graf = veri["baglantilar"]          # Adjacency List
        self._tek_yonlu_hat_uygula("T3")

    
        
        # Dinamik kapatma kümeleri (O(1) arama maliyeti)
        self.kapali_duraklar = set()
        self.kapali_hatlar = set()
        self.kapali_kenarlar = set()             # (durak_a, durak_b, hat)

    # ==========================================
    # ARAYÜZ MENÜLERİ İÇİN VERİ SAĞLAYICILAR
    # ==========================================
    def menuler_icin_verileri_getir(self):
        """GUI açılır menülerini (Dropdown/Checklist) doldurmak için listeler döner."""
        tum_duraklar = sorted(list(self.duraklar.keys()))
        
        hat_kumesi = set()
        for hat_listesi in self.duraklar.values():
            hat_kumesi.update(hat_listesi)
        tum_hatlar = sorted(list(hat_kumesi))
        
        return tum_duraklar, tum_hatlar

    def _tek_yonlu_hat_uygula(self, hat_adi="T3"):
            if hat_adi != "T3":
                return

            izinli_ileri_kenarlar = {
                (self.T3_RING_SIRASI[i], self.T3_RING_SIRASI[i + 1])
                for i in range(len(self.T3_RING_SIRASI) - 1)
            }

            temiz_graf = {}
            for kaynak, komsular in self.graf.items():
                yeni_komsular = []
                for komsu in komsular:
                    hedef = komsu["hedef"]
                    hat = komsu["hat"]

                    if hat == "T3" and (kaynak, hedef) not in izinli_ileri_kenarlar:
                        continue

                    yeni_komsular.append(komsu)
                temiz_graf[kaynak] = yeni_komsular

            self.graf = temiz_graf

    # ==========================================
    # DİNAMİK KAPATMA / AÇMA KONTROLLERİ
    # ==========================================
    def hat_kapat(self, hat_adi):
        self.kapali_hatlar.add(hat_adi)
        # Ana M2 kapatılırsa Seyrantepe şubesini de otomatik kapatmak için:
        if hat_adi == "M2":
            self.kapali_hatlar.add("M2 (Seyrantepe Şubesi)")

    def hat_ac(self, hat_adi):
        self.kapali_hatlar.discard(hat_adi)
        if hat_adi == "M2":
            self.kapali_hatlar.discard("M2 (Seyrantepe Şubesi)")

    def durak_kapat(self, durak_adi):
        self.kapali_duraklar.add(durak_adi)

    def durak_ac(self, durak_adi):
        self.kapali_duraklar.discard(durak_adi)

    def segment_kapat(self, durak_1, durak_2, hat_adi):
        """İki komşu durak arasındaki bağlantıyı çift yönlü kapatır."""
        self.kapali_kenarlar.add((durak_1, durak_2, hat_adi))
        self.kapali_kenarlar.add((durak_2, durak_1, hat_adi))

    def tum_engelleri_temizle(self):
        self.kapali_duraklar.clear()
        self.kapali_hatlar.clear()
        self.kapali_kenarlar.clear()

    def _kenar_gecerli_mi(self, mevcut_durak, hedef_durak, hat):
        if hedef_durak in self.kapali_duraklar:
            return False
        if hat in self.kapali_hatlar:
            return False
        if (mevcut_durak, hedef_durak, hat) in self.kapali_kenarlar:
            return False
        return True

    # ==========================================
    # 1. DIJKSTRA (En Kısa Süre)
    # ==========================================
    def en_kisa_sure_dijkstra(
        self,
        baslangic,
        varis,
        aktarma_cezasi_dk=4.0,
        yogunluk_verisi=None,
        gun="Pazartesi",
        saat=8,
        alfa=0.25,
    ):
        if baslangic in self.kapali_duraklar:
            return None, f"Başlangıç durağı ({baslangic}) şu an kapalı."
        if varis in self.kapali_duraklar:
            return None, f"Varış durağı ({varis}) şu an kapalı."

        sayac = 0
        # (toplam_maliyet, gercek_sure, sayac, durak, mevcut_hat, yol)
        pq = [(0.0, 0.0, sayac, baslangic, None, [(baslangic, "Başlangıç", 0.0)])]
        en_iyi_maliyetler = {}

        while pq:
            toplam_maliyet, gercek_sure, _, mevcut_durak, mevcut_hat, yol = heapq.heappop(pq)

            if mevcut_durak == varis:
                return gercek_sure, yol

            durum = (mevcut_durak, mevcut_hat)
            if toplam_maliyet > en_iyi_maliyetler.get(durum, float("inf")):
                continue

            for komsu in self.graf.get(mevcut_durak, []):
                hedef_durak = komsu["hedef"]
                hat = komsu["hat"]
                kenar_suresi = komsu["sure_dk"]

                if not self.gecis_gecerli_mi(mevcut_durak, hedef_durak, hat, mevcut_hat, varis):
                    continue

                aktarma_mi = bool(mevcut_hat and mevcut_hat != hat)
                yeni_gercek_sure = gercek_sure + kenar_suresi + (aktarma_cezasi_dk if aktarma_mi else 0.0)

                if yogunluk_verisi is not None:
                    gecis_maliyeti = yogunluk_verisi.kenar_maliyeti(
                        kaynak_durak=mevcut_durak,
                        hedef_durak=hedef_durak,
                        baz_sure=kenar_suresi,
                        gun=gun,
                        saat=saat,
                        alfa=alfa,
                        aktarma_mi=aktarma_mi,
                        aktarma_cezasi=aktarma_cezasi_dk,
                    )
                else:
                    gecis_maliyeti = kenar_suresi + (aktarma_cezasi_dk if aktarma_mi else 0.0)

                yeni_maliyet = toplam_maliyet + gecis_maliyeti
                yeni_durum = (hedef_durak, hat)

                if yeni_maliyet < en_iyi_maliyetler.get(yeni_durum, float("inf")):
                    en_iyi_maliyetler[yeni_durum] = yeni_maliyet
                    sayac += 1
                    yeni_yol = yol + [(hedef_durak, hat, yeni_gercek_sure)]
                    heapq.heappush(
                        pq,
                        (yeni_maliyet, yeni_gercek_sure, sayac, hedef_durak, hat, yeni_yol),
                    )

        return None, "Seçili kısıtlamalarla uygun rota bulunamadı."

    # ==========================================
    # 2. BFS (En Az Aktarma)
    # ==========================================
    def en_az_aktarma_bfs(self, baslangic, varis):
        if baslangic not in self.duraklar or varis not in self.duraklar:
            return None, "Başlangıç veya varış durağı sistemde bulunamadı."

        if baslangic in self.kapali_duraklar or varis in self.kapali_duraklar:
            return None, "Başlangıç veya varış durağı şu an kapalı."

        # Öncelik kuyruğu (0-1 BFS / Lexicographic Dijkstra):
        # Birincil öncelik: aktarma_sayisi, İkincil öncelik: toplam_sure
        oncelik_kuyrugu = [(0, 0.0, 0, baslangic, None, [(baslangic, "Başlangıç", 0.0)])]
        en_iyi_durum = {}
        adim_sayaci = 0

        while oncelik_kuyrugu:
            aktarma, sure, _, mevcut_durak, mevcut_hat, yol = heapq.heappop(oncelik_kuyrugu)

            if mevcut_durak == varis:
                return aktarma, yol

            durum = (mevcut_durak, mevcut_hat)
            if (aktarma, sure) > en_iyi_durum.get(durum, (float("inf"), float("inf"))):
                continue

            for komsu in self.graf.get(mevcut_durak, []):
                hedef = komsu["hedef"]
                hat = komsu["hat"]
                kenar_suresi = komsu["sure_dk"]

                if not self.gecis_gecerli_mi(mevcut_durak, hedef, hat, mevcut_hat, varis):
                    continue

                if hat == "Yaya Aktarma":
                    degisim = 1 if (mevcut_hat is not None and mevcut_hat != "Yaya Aktarma") else 0
                else:
                    degisim = 1 if (mevcut_hat is not None and mevcut_hat != hat) else 0

                yeni_aktarma = aktarma + degisim
                yeni_sure = sure + kenar_suresi + (4.0 if (degisim and hat != "Yaya Aktarma") else 0.0)
                yeni_durum = (hedef, hat)

                if (yeni_aktarma, yeni_sure) < en_iyi_durum.get(yeni_durum, (float("inf"), float("inf"))):
                    en_iyi_durum[yeni_durum] = (yeni_aktarma, yeni_sure)
                    adim_sayaci += 1
                    yeni_yol = yol + [(hedef, hat, yeni_sure)]
                    heapq.heappush(
                        oncelik_kuyrugu,
                        (yeni_aktarma, yeni_sure, adim_sayaci, hedef, hat, yeni_yol)
                    )

        return None, "Seçili kısıtlamalarla uygun rota bulunamadı."

    def gecis_gecerli_mi(self, kaynak, hedef, hat, mevcut_hat, varis):
        # Hat kapalıysa (ve yaya aktarma değilse) geçiş yok
        if hat != "Yaya Aktarma" and hat in self.kapali_hatlar:
            return False

        # Kapalı durak varış noktası olamaz
        if hedef == varis and hedef in self.kapali_duraklar:
            return False

        # Kapalı duraktan yaya aktarma yapılamaz
        if hat == "Yaya Aktarma" and (kaynak in self.kapali_duraklar or hedef in self.kapali_duraklar):
            return False

        # Mevcut bir hatta ilerlerken farklı bir hatta geçiliyorsa, aktarma noktası (kaynak) kapalı olmamalı
        hat_degisimi = (
            mevcut_hat is not None
            and mevcut_hat != "Yaya Aktarma"
            and hat != "Yaya Aktarma"
            and hat != mevcut_hat
        )
        if hat_degisimi and kaynak in self.kapali_duraklar:
            return False

        # kaynak veya hedef kapalı durak olsa bile aynı hat üzerinde düz geçişe izin verilir
        return True
# ==========================================
# SENARYO TESTİ
# ==========================================
if __name__ == "__main__":
    motor = RotaMotoru()

    # 1. Normal durum: Taksim -> Yenikapı (Doğrudan M2 kullanır)
    sure, rota = motor.en_kisa_sure_dijkstra("Mecidiyeköy", "Yenikapı")
    print(f"Normal Durum ({sure} dk):", [f"{d} ({h})" for d, h, _ in rota])

    # 2. Menüden M2 hattı kapatıldığında: Taksim -> F1 -> Kabataş -> T1 -> Sirkeci -> Marmaray -> Yenikapı
    motor.hat_kapat("M2")
    sure_alt, rota_alt = motor.en_kisa_sure_dijkstra("Mecidiyeköy", "Yenikapı")
    print(f"\nM2 Kapalıyken ({sure_alt} dk):", [f"{d} ({h})" for d, h, _ in rota_alt])

    # 3. Menüden Sirkeci durağı da kapatıldığında: Sistem T1 üzerinden Aksaray'a gidip M1'e aktarır
    motor.durak_kapat("Sirkeci")
    sure_alt2, rota_alt2 = motor.en_kisa_sure_dijkstra("Mecidiyeköy", "Yenikapı")
    print(f"\nM2 ve Sirkeci Kapalıyken ({sure_alt2} dk):", [f"{d} ({h})" for d, h, _ in rota_alt2])