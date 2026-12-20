

<img width="960" height="540" alt="ezgif com-optimize" src="https://github.com/user-attachments/assets/4c05561b-4cff-418a-b7d8-101d42dbefc4" />



# İstanbul Kent İçi Toplu Taşıma Rota Planlayıcı

İstanbul'daki raylı sistemler, Metrobüs, Marmaray, tramvay, füniküler, teleferik ve yaya aktarma bağlantılarını modelleyen; **PyQt6** tabanlı etkileşimli harita arayüzüne sahip masaüstü rota planlama ve ağ analiz uygulaması.

## Temel Özellikler

* **Çoklu Rota Optimizasyonu:**
  * **En Kısa Süre (Dijkstra):** Duraklar arası seyahat sürelerini ve aktarma cezalarını hesaba katarak zaman açısından en hızlı güzergahı hesaplar.
  * **En Az Aktarma (0-1 BFS / Lexicographic Dijkstra):** Öncelikli olarak hat değişim sayısını, eşitlik durumunda ise toplam yolculuk süresini minimize eder.
* **Etkileşimli Harita & Koyu / Açık Tema:**
  * Gerçek GPS koordinatları üzerine yerleştirilmiş kavisli ve paralel şeritli hat çizimleri, çakışma önleyici durak etiketleme ve hat vurgulama (legend hover).
  * Tek tıkla geçiş yapılabilen **Koyu Mod** ve kırık beyaz **Açık Mod** temaları (harita karoları, etiketler, özet kartları ve adım listesi dahil).
* **Dinamik Hat ve Durak Kapatma (Arıza / Bakım Simülasyonu):**
  * Seçilen hatları veya durakları dinamik olarak kapatma ve yeniden açma.
  * **Transit Geçiş Kuralı:** Kapalı bir durak varış noktası veya aktarma merkezi olarak kullanılamaz; ancak tren/araç aynı hat üzerinde durmadan transit geçiş yapabilir ve yolculuk planında `KAPALI` etiketiyle işaretlenir.
* **Haftalık & Saatlik Yoğunluk Analizi:**
  * Gün ve saat seçimine göre durak yoğunluk skorlarını harita noktalarında renk kodlarıyla gösterir ve rotanın ortalama yoğunluk yüzdesini hesaplar.
* **Veri Yapıları ve Algoritma Modülleri:**
  * **Trie (Prefix Tree):** Türkçe karakter uyumlu anlık otomatik durak tamamlama.
  * **Undo / Redo Yığınları (Stack):** Öncelikli ve sonraki rota aramaları arasında kısıtlama durumlarıyla birlikte geri/ileri geçiş.
  * **Binary Search, Merge Sort & Quick Sort:** Durak indeksleme, $O(\log N)$ karmaşıklığında durak arama ve alfabetik/yoğunluk bazlı sıralama.

## Kurulum ve Çalıştırma

1. Depoyu klonlayın:
   ```bash
   git clone [https://github.com/Ercan4434/Istanbul-Public-Transport-Route-Planner.git](https://github.com/Ercan4434/Istanbul-Public-Transport-Route-Planner.git)
   cd Istanbul-Public-Transport-Route-Planner
   ```

2. Gerekli kütüphaneyi yükleyin:
   ```bash
   pip install PyQt6
   ```

3. Uygulamayı başlatın (`istanbul_ulasim.json` ve `durak_yogunluk_1hafta.json` dosyaları aynı dizinde bulunmalıdır):
   ```bash
   python GUI.py
   ```

4. *(İsteğe bağlı)* Ağ metriklerini ve zaman/uzay karmaşıklığı analizini `proje_analizi.json` dosyasına yazdırmak için:
   ```bash
   python proje_analizi.py
   ```
