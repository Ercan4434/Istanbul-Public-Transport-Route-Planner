import json
import os
from datetime import datetime

from route_engine import RotaMotoru


def veri_seti_metriklerini_hesapla(base_dir):
    motor = RotaMotoru("istanbul_ulasim.json")
    yogunluk_yolu = os.path.join(base_dir, "durak_yogunluk_1hafta.json")

    duraklar_set = set(motor.duraklar.keys())
    hatlar_set = set()
    for hat_listesi in motor.duraklar.values():
        hatlar_set.update(hat_listesi)

    yonlu_kenarlar = set()
    yaya_kenar_sayisi = 0
    t3_kenar_sayisi = 0
    cikis_dereceleri = {d: 0 for d in duraklar_set}

    for kaynak, komsular in motor.graf.items():
        duraklar_set.add(kaynak)
        cikis_dereceleri.setdefault(kaynak, 0)

        for komsu in komsular:
            hedef = komsu["hedef"]
            hat = komsu["hat"]
            duraklar_set.add(hedef)
            if hat:
                hatlar_set.add(hat)

            kenar_anahtari = (kaynak, hedef, hat)
            if kenar_anahtari not in yonlu_kenarlar:
                yonlu_kenarlar.add(kenar_anahtari)
                cikis_dereceleri[kaynak] += 1
                if hat == "Yaya Aktarma":
                    yaya_kenar_sayisi += 1
                elif hat == "T3":
                    t3_kenar_sayisi += 1

    v_sayisi = len(duraklar_set)
    e_sayisi = len(yonlu_kenarlar)
    ort_cikis_derecesi = round(sum(cikis_dereceleri.values()) / v_sayisi, 2) if v_sayisi > 0 else 0.0
    max_cikis_derecesi = max(cikis_dereceleri.values()) if cikis_dereceleri else 0
    max_cikis_duragi = max(cikis_dereceleri, key=cikis_dereceleri.get) if cikis_dereceleri else None

    yogunluk_kayit_sayisi = 0
    if os.path.exists(yogunluk_yolu):
        with open(yogunluk_yolu, "r", encoding="utf-8") as f:
            yog_veri = json.load(f)
        if isinstance(yog_veri, dict):
            yogunluk_kayit_sayisi = len(yog_veri)
        elif isinstance(yog_veri, list):
            yogunluk_kayit_sayisi = len(yog_veri)

    return {
        "durak_sayisi_V": v_sayisi,
        "yonlu_kenar_sayisi_E": e_sayisi,
        "hat_sayisi": len(hatlar_set),
        "tek_yonlu_hatlar": ["T3"],
        "t3_ileri_kenar_sayisi": t3_kenar_sayisi,
        "yaya_aktarma_kenar_sayisi": yaya_kenar_sayisi,
        "ortalama_cikis_derecesi": ort_cikis_derecesi,
        "maksimum_cikis_derecesi": max_cikis_derecesi,
        "maksimum_cikis_duragi": max_cikis_duragi,
        "yogunluk_veri_kayit_sayisi": yogunluk_kayit_sayisi,
    }


def zaman_uzay_analizi_olustur(metrikler):
    v = metrikler["durak_sayisi_V"]
    e = metrikler["yonlu_kenar_sayisi_E"]

    return [
        {
            "veri_yapisi_veya_algoritma": "Graf (Komşuluk Listesi)",
            "operasyon": "Insert (Durak / Kenar Yükleme)",
            "zaman_karmasikligi": "O(1) ortalama",
            "uzay_karmasikligi": "O(V + E)",
            "proje_olcegi_notu": f"V={v}, E={e} (T3 tek yönlü ring dahil) için komşuluk listesi bellek yükü",
            "modul": "route_engine.py",
        },
        {
            "veri_yapisi_veya_algoritma": "Graf (Komşuluk Listesi)",
            "operasyon": "Search (Komşu / Kenar Sorgu)",
            "zaman_karmasikligi": "O(deg+(v))",
            "uzay_karmasikligi": "O(1) yardımcı",
            "proje_olcegi_notu": f"Maksimum çıkış derecesi: {metrikler['maksimum_cikis_derecesi']} ({metrikler['maksimum_cikis_duragi']})",
            "modul": "route_engine.py",
        },
        {
            "veri_yapisi_veya_algoritma": "Graf (Tek Yönlü Hat & Dinamik Kısıtlama)",
            "operasyon": "Filter / Block & Transit Geçiş Kontrolü",
            "zaman_karmasikligi": "O(E) başlangıç filtreleme / O(1) sorgu kontrolü",
            "uzay_karmasikligi": "O(V + E)",
            "proje_olcegi_notu": "T3 ring sırası ileri kenarlarla sınırlandırılır; kapalı duraklarda yalnızca aynı hatta transit geçiş açık",
            "modul": "route_engine.py",
        },
        {
            "veri_yapisi_veya_algoritma": "Trie (Prefix Tree)",
            "operasyon": "Insert (Durak Ekleme)",
            "zaman_karmasikligi": "O(L)",
            "uzay_karmasikligi": "O(Sigma * toplam L)",
            "proje_olcegi_notu": f"{v} durak için Türkçe karakter normalize edilmiş ön ek ağacı",
            "modul": "GUI.py",
        },
        {
            "veri_yapisi_veya_algoritma": "Trie (Prefix Tree)",
            "operasyon": "Search (Otomatik Tamamlama)",
            "zaman_karmasikligi": "O(L + K)",
            "uzay_karmasikligi": "O(K)",
            "proje_olcegi_notu": "L: aranan ön ek uzunluğu, K: listelenen öneri sayısı",
            "modul": "GUI.py",
        },
        {
            "veri_yapisi_veya_algoritma": "Stack (Undo / Redo Yığınları)",
            "operasyon": "Push / Pop (Arama Geçmişi)",
            "zaman_karmasikligi": "O(1) amortize",
            "uzay_karmasikligi": "O(M)",
            "proje_olcegi_notu": "M: arama kaydı sayısı; rota, algoritma modu ve kapalı hat/durak setleri saklanır",
            "modul": "algorithm_module.py / GUI.py",
        },
        {
            "veri_yapisi_veya_algoritma": "Min-Heap (Öncelik Kuyruğu)",
            "operasyon": "Push / Pop (heappush / heappop)",
            "zaman_karmasikligi": "O(log E)",
            "uzay_karmasikligi": "O(E)",
            "proje_olcegi_notu": "Dijkstra ve 0-1 BFS aday durum kuyruğu işlemleri",
            "modul": "route_engine.py",
        },
        {
            "veri_yapisi_veya_algoritma": "Dijkstra (En Kısa Süre)",
            "operasyon": "Shortest Path",
            "zaman_karmasikligi": "O((V + E) log(V + E))",
            "uzay_karmasikligi": "O(V + E)",
            "proje_olcegi_notu": "(durak, mevcut_hat) durum uzayında süre ve aktarma cezası optimizasyonu",
            "modul": "route_engine.py",
        },
        {
            "veri_yapisi_veya_algoritma": "0-1 BFS / Lexicographic Heap",
            "operasyon": "Min Transfer Path",
            "zaman_karmasikligi": "O((V + E) log(V + E))",
            "uzay_karmasikligi": "O(V + E)",
            "proje_olcegi_notu": "Öncelikli olarak aktarma sayısı, eşitlikte toplam yolculuk süresi minimize edilir",
            "modul": "route_engine.py",
        },
        {
            "veri_yapisi_veya_algoritma": "Binary Search",
            "operasyon": "Search (Tam Durak Arama)",
            "zaman_karmasikligi": "O(log N)",
            "uzay_karmasikligi": "O(1)",
            "proje_olcegi_notu": "Alfabetik sıralı durak listesinde ikili arama",
            "modul": "algorithm_module.py",
        },
        {
            "veri_yapisi_veya_algoritma": "Merge Sort",
            "operasyon": "Sort (Alfabetik Sıralama)",
            "zaman_karmasikligi": "O(N log N)",
            "uzay_karmasikligi": "O(N)",
            "proje_olcegi_notu": "Alfabetik durak listesinin oluşturulması",
            "modul": "algorithm_module.py",
        },
        {
            "veri_yapisi_veya_algoritma": "Quick Sort",
            "operasyon": "Sort (Yoğunluk Sıralama)",
            "zaman_karmasikligi": "O(N log N) ort. / O(N^2) en kötü",
            "uzay_karmasikligi": "O(log N) ort.",
            "proje_olcegi_notu": "Durak yoğunluk değerine göre sıralama",
            "modul": "algorithm_module.py",
        },
    ]


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    metrikler = veri_seti_metriklerini_hesapla(base_dir)
    analiz_tablosu = zaman_uzay_analizi_olustur(metrikler)

    cikti = {
        "proje": "İstanbul Kent İçi Toplu Taşıma Rota Planlayıcı",
        "olusturulma_zamani": datetime.now().isoformat(timespec="seconds"),
        "girdi_cikti_ozeti": {
            "girdi_dosyalari": [
                "istanbul_ulasim.json",
                "durak_yogunluk_1hafta.json",
            ],
            "ek_girdi_zorunlulugu": False,
            "cikti_dosyasi": "proje_analizi.json",
        },
        "hesaplanan_metrikler": metrikler,
        "zaman_uzay_analizi": analiz_tablosu,
    }

    cikti_yolu = os.path.join(base_dir, "proje_analizi.json")
    with open(cikti_yolu, "w", encoding="utf-8") as f:
        json.dump(cikti, f, ensure_ascii=False, indent=2)

    print(f"Analiz güncellendi: {cikti_yolu}")
    print(json.dumps(metrikler, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()