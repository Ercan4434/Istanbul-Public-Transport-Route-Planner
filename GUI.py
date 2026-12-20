from operator import mod
import os
import sys
import math
import urllib.request
import traceback
from collections import deque
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QComboBox, QListWidget, QListWidgetItem,
    QTableWidget, QTableWidgetItem, QTabWidget, QGroupBox, QMessageBox,
    QHeaderView, QSplitter, QRadioButton, QButtonGroup, QGraphicsView,
    QGraphicsScene, QGraphicsItem, QGraphicsPixmapItem, QGraphicsEllipseItem,
    QGraphicsItemGroup, QFrame, QStyledItemDelegate, QCheckBox, QScrollArea
)
from PyQt6.QtCore import (
    Qt, QPoint, QPointF, QRectF, QSize, QObject, pyqtSignal, QRunnable, QThreadPool, QTimer
)
from PyQt6.QtGui import (
    QFont, QFontMetrics, QFontMetricsF, QColor, QPen, QBrush,
    QPainter, QPainterPath, QPolygonF, QLinearGradient, QPixmap
)

from route_engine import RotaMotoru
from algorithm_module import (
    DurakAnalizYoneticisi,
    AramaGecmisiYoneticisi,
    YogunlukVerisi,
    turkce_kucuk_harf
)


def yogunluk_renk_ve_seviye(skor):
    """
    0-100 yoğunluk skoruna göre (dolgu_hex, kenar_hex, seviye_metni) döndürür.
    """
    skor = max(0, min(100, int(skor)))
    if skor < 35:
        return "#10B981", "#047857", "Düşük"
    if skor < 65:
        return "#F59E0B", "#B45309", "Orta"
    if skor < 85:
        return "#F97316", "#C2410C", "Yoğun"
    return "#EF4444", "#B91C1C", "Çok Yoğun"


# ==========================================
# TEMA PALETLERİ (KOYU & AÇIK MOD)
# ==========================================
TEMA_PALETLERI = {
    "koyu": {
        "name": "koyu",
        "window_bg": "#0D1117",
        "panel_bg": "#141A23",
        "card_bg": "#18202C",
        "input_bg": "#0B0F15",
        "hover_bg": "#232D3F",
        "pressed_bg": "#121720",
        "tab_bg": "#131922",
        "tab_selected_bg": "#1E293B",
        "tab_selected_text": "#F8FAFC",
        "text_primary": "#F1F5F9",
        "text_secondary": "#94A3B8",
        "text_muted": "#64748B",
        "accent": "#3B82F6",
        "accent_hover": "#2563EB",
        "accent_soft": "#93C5FD",
        "border": "#242E3E",
        "border_strong": "#334155",
        "danger_bg": "#7F1D1D",
        "danger_border": "#991B1B",
        "danger_text": "#FEE2E2",
        "danger_hover": "#991B1B",
        "map_bg": "#080C14",
        "land_fill": "#111827",
        "coast_pen": "#1E293B",
        "bridge_pen": "#334155",
        "station_normal_fill": "#CBD5E1",
        "station_hub_fill": "#F8FAFC",
        "station_stroke": "#080C14",
        "halo_color": QColor(9, 13, 21, 245),
        "label_normal": "#E2E8F0",
        "label_start": "#34D399",
        "label_end": "#FB7185",
        "label_transfer": "#FBBF24",
        "overlay_bg": "rgba(15, 20, 30, 238)",
        "tile_service": "Canvas/World_Dark_Gray_Base",
        "tile_cache_dir": "harita_onbellek_esri_dark",
    },
    "acik": {
        "name": "acik",
        "window_bg": "#ECEBE6",
        "panel_bg": "#F7F6F2",
        "card_bg": "#F2F0EA",
        "input_bg": "#FAF9F6",
        "hover_bg": "#E2E0D8",
        "pressed_bg": "#D5D2C8",
        "tab_bg": "#E4E2DA",
        "tab_selected_bg": "#F7F6F2",
        "tab_selected_text": "#18181B",
        "text_primary": "#18181B",
        "text_secondary": "#52525B",
        "text_muted": "#71717A",
        "accent": "#2563EB",
        "accent_hover": "#1D4ED8",
        "accent_soft": "#1D4ED8",
        "border": "#D6D3C9",
        "border_strong": "#A8A29E",
        "danger_bg": "#FEE2E2",
        "danger_border": "#F87171",
        "danger_text": "#991B1B",
        "danger_hover": "#FECACA",
        "map_bg": "#E5E3DC",
        "land_fill": "#F5F3EE",
        "coast_pen": "#A8A29E",
        "bridge_pen": "#78716C",
        "station_normal_fill": "#57534E",
        "station_hub_fill": "#1C1917",
        "station_stroke": "#F7F6F2",
        "halo_color": QColor(247, 246, 242, 245),
        "label_normal": "#18181B",
        "label_start": "#047857",
        "label_end": "#BE123C",
        "label_transfer": "#B45309",
        "overlay_bg": "rgba(247, 246, 242, 244)",
        "tile_service": "Canvas/World_Light_Gray_Base",
        "tile_cache_dir": "harita_onbellek_esri_light",
    },
}


def tema_qss_olustur(palet):
    return f"""
QMainWindow, QWidget {{
    background-color: {palet['window_bg']};
    color: {palet['text_primary']};
    font-family: 'Segoe UI', sans-serif;
    font-size: 13px;
}}
QTabWidget::pane {{
    border: 1px solid {palet['border']};
    background-color: {palet['panel_bg']};
    border-radius: 8px;
}}
QTabBar::tab {{
    background-color: {palet['tab_bg']};
    color: {palet['text_secondary']};
    padding: 9px 14px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    margin-right: 3px;
    font-weight: 600;
}}
QTabBar::tab:selected {{
    background-color: {palet['tab_selected_bg']};
    color: {palet['tab_selected_text']};
    border-bottom: 2px solid {palet['accent']};
}}
QTabBar::tab:hover:!selected {{
    background-color: {palet['hover_bg']};
    color: {palet['text_primary']};
}}
QGroupBox {{
    border: 1px solid {palet['border']};
    border-radius: 8px;
    margin-top: 12px;
    padding-top: 12px;
    background-color: {palet['card_bg']};
    font-weight: 600;
    color: {palet['text_primary']};
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
    color: {palet['accent_soft']};
}}
QLineEdit, QComboBox {{
    background-color: {palet['input_bg']};
    border: 1px solid {palet['border']};
    border-radius: 6px;
    padding: 6px 10px;
    color: {palet['text_primary']};
    selection-background-color: {palet['accent']};
    selection-color: #FFFFFF;
}}
QLineEdit:focus, QComboBox:focus {{
    border: 1px solid {palet['accent']};
}}
QComboBox::drop-down {{
    border: none;
    width: 24px;
}}
QComboBox QAbstractItemView {{
    background-color: {palet['panel_bg']};
    color: {palet['text_primary']};
    border: 1px solid {palet['border_strong']};
    selection-background-color: {palet['accent']};
    selection-color: #FFFFFF;
}}
QPushButton {{
    background-color: {palet['card_bg']};
    border: 1px solid {palet['border_strong']};
    border-radius: 6px;
    padding: 7px 12px;
    color: {palet['text_primary']};
    font-weight: 600;
}}
QPushButton:hover {{
    background-color: {palet['hover_bg']};
    border-color: {palet['accent']};
}}
QPushButton:pressed {{
    background-color: {palet['pressed_bg']};
}}
QPushButton:disabled {{
    background-color: {palet['panel_bg']};
    color: {palet['text_muted']};
    border-color: {palet['border']};
}}
QPushButton#PrimaryBtn {{
    background-color: {palet['accent']};
    border: 1px solid {palet['accent']};
    color: #FFFFFF;
}}
QPushButton#PrimaryBtn:hover {{
    background-color: {palet['accent_hover']};
}}
QPushButton#DangerBtn {{
    background-color: {palet['danger_bg']};
    border: 1px solid {palet['danger_border']};
    color: {palet['danger_text']};
}}
QPushButton#DangerBtn:hover {{
    background-color: {palet['danger_hover']};
}}
QListWidget, QTableWidget {{
    background-color: {palet['input_bg']};
    border: 1px solid {palet['border']};
    border-radius: 6px;
    color: {palet['text_primary']};
    gridline-color: {palet['border']};
}}
QListWidget::item {{
    border-bottom: 1px solid {palet['border']};
}}
QListWidget::item:selected {{
    background-color: {palet['hover_bg']};
    color: {palet['text_primary']};
}}
QHeaderView::section {{
    background-color: {palet['tab_bg']};
    color: {palet['text_secondary']};
    padding: 6px;
    border: none;
    border-bottom: 1px solid {palet['border']};
    font-weight: 600;
}}
QRadioButton, QCheckBox {{
    spacing: 6px;
    color: {palet['text_primary']};
}}
QSplitter::handle {{
    background-color: {palet['border']};
    width: 4px;
}}

QToolTip {{
    background-color: {palet['panel_bg']};
    color: {palet['text_primary']};
    border: 1px solid {palet['border_strong']};
    border-radius: 6px;
    padding: 6px 8px;
    font-size: 12px;
}}
"""


# ==========================================
# RENK PALETİ & HAT RENKLERİ
# ==========================================
HAT_RENKLERI = {
    "M1A": "#E53935",
    "M1B": "#FF7043",
    "M2": "#2E9E5B",
    "M2 (Seyrantepe Şubesi)": "#4ADE80",
    "M3": "#38BDF8",
    "M4": "#EC4899",
    "M5": "#8B5CF6",
    "M6": "#C08457",
    "M7": "#F472B6",
    "M8": "#3B82F6",
    "M9": "#EAB308",
    "M11": "#A855F7",
    "Marmaray": "#2563EB",
    "Metrobüs": "#F59E0B",
    "T1": "#1D4ED8",
    "T2": "#DC2626",
    "T3": "#9333EA",
    "T4": "#EA580C",
    "T5": "#14B8A6",
    "T6": "#06B6D4",
    "F1": "#94A3B8",
    "F2": "#A8A29E",
    "F3": "#94A3B8",
    "F4": "#94A3B8",
    "TF1": "#84CC16",
    "TF2": "#22C55E",
    "Yaya Aktarma": "#747679",
}

GUNLER = [
    "Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"
]

# ==========================================
# GERÇEK İSTANBUL İSTASYON GPS KOORDİNATLARI (Enlem, Boylam)
# ==========================================
ISTASYON_GPS_KOORDINATLARI = {
    "Gayrettepe": (41.0662, 29.0072),
    "Kağıthane": (41.0798, 28.9725),
    "Hasdal": (41.1045, 28.9510),
    "Kemerburgaz": (41.1555, 28.9165),
    "Göktürk": (41.1820, 28.8885),
    "İhsaniye": (41.2245, 28.8285),
    "İstanbul Havalimanı": (41.2585, 28.7455),
    "Kargo Terminali": (41.2465, 28.7235),
    "Taşoluk": (41.2045, 28.7310),
    "Arnavutköy Hastane": (41.1865, 28.7385),
    "Fenertepe": (41.1435, 28.7585),
    "İbn Haldun Üniversitesi": (41.1245, 28.7865),
    "Kayaşehir": (41.1165, 28.7685),
    "Olimpiyatköy": (41.0788, 28.7618),
    "Halkalı Stadı": (41.0448, 28.7798),
    "Halkalı": (41.0072, 28.7686),

    "Beylikdüzü Sondurak": (41.0022, 28.6410),
    "Beykent": (41.0042, 28.6530),
    "Cumhuriyet Mahallesi": (41.0062, 28.6645),
    "Beylikdüzü Belediye": (41.0072, 28.6755),
    "Beylikdüzü": (41.0055, 28.6865),
    "Güzelyurt": (41.0028, 28.6960),
    "Haramidere": (40.9995, 28.7035),
    "Haramidere Sanayi": (40.9962, 28.7100),
    "Saadetdere Mahallesi": (40.9928, 28.7148),
    "Mustafa Kemal Paşa": (40.9892, 28.7182),
    "Cihangir - Üniversite Mahallesi": (40.9862, 28.7205),
    "Avcılar Merkez - Üniversite Kampüsü": (40.9835, 28.7235),
    "Şükrübey": (40.9845, 28.7385),
    "İBB Sosyal Tesisler": (40.9862, 28.7555),
    "Küçükçekmece (Metrobüs)": (40.9885, 28.7725),
    "Cennet Mahallesi": (40.9912, 28.7865),
    "Florya (Metrobüs)": (40.9905, 28.7975),
    "Beşyol": (40.9915, 28.8085),
    "Sefaköy": (40.9952, 28.8195),
    "Yenibosna": (40.9968, 28.8365),
    "Şirinevler": (40.9928, 28.8485),
    "Bahçelievler": (40.9958, 28.8635),
    "İncirli": (40.9975, 28.8745),
    "Zeytinburnu": (40.9945, 28.8915),
    "Merter": (40.9985, 28.8965),
    "Cevizlibağ": (41.0155, 28.9155),
    "Topkapı": (41.0195, 28.9215),
    "Bayrampaşa - Maltepe": (41.0265, 28.9295),
    "Edirnekapı": (41.0315, 28.9385),
    "Ayvansaray": (41.0405, 28.9445),
    "Halıcıoğlu": (41.0465, 28.9515),
    "Okmeydanı": (41.0545, 28.9615),
    "Darülaceze-Perpa": (41.0605, 28.9725),
    "Okmeydanı Hastane": (41.0635, 28.9815),
    "Çağlayan (Metrobüs)": (41.0648, 28.9875),
    "Mecidiyeköy": (41.0665, 28.9945),
    "Zincirlikuyu": (41.0675, 29.0135),
    "15 Temmuz Şehitler Köprüsü": (41.0452, 29.0355),
    "Burhaniye": (41.0335, 29.0435),
    "Altunizade": (41.0215, 29.0445),
    "Acıbadem (Metrobüs)": (41.0115, 29.0495),
    "Uzunçayır": (41.0015, 29.0545),
    "Fikirtepe": (40.9962, 29.0465),
    "Söğütlüçeşme": (40.9912, 29.0376),

    "Mustafa Kemal": (40.9961, 28.7712),
    "Küçükçekmece (Marmaray)": (40.9881, 28.7728),
    "Florya (Marmaray)": (40.9735, 28.7885),
    "Florya Akvaryum": (40.9675, 28.7995),
    "Yeşilköy": (40.9632, 28.8239),
    "Yeşilyurt": (40.9665, 28.8385),
    "Ataköy": (40.9798, 28.8562),
    "Bakırköy": (40.9803, 28.8726),
    "Yenimahalle (Marmaray)": (40.9818, 28.8845),
    "Zeytinburnu (Marmaray)": (40.9859, 28.9056),
    "Kazlıçeşme": (40.9922, 28.9167),
    "Yenikapı": (41.0053, 28.9518),
    "Sirkeci": (41.0145, 28.9765),
    "Üsküdar": (41.0256, 29.0146),
    "Ayrılık Çeşmesi": (41.0003, 29.0303),
    "Feneryolu": (40.9792, 29.0485),
    "Göztepe (Marmaray)": (40.9752, 29.0625),
    "Erenköy": (40.9685, 29.0762),
    "Suadiye": (40.9615, 29.0865),
    "Bostancı (Marmaray)": (40.9535, 29.0955),
    "Küçükyalı (Marmaray)": (40.9422, 29.1125),
    "İdealtepe": (40.9338, 29.1245),
    "Süreyya Plajı": (40.9258, 29.1338),
    "Maltepe (Marmaray)": (40.9195, 29.1415),
    "Cevizli": (40.9078, 29.1565),
    "Atalar": (40.8992, 29.1685),
    "Başak": (40.8935, 29.1782),
    "Kartal (Marmaray)": (40.8895, 29.1885),
    "Yunus": (40.8835, 29.2055),
    "Pendik (Marmaray)": (40.8785, 29.2345),
    "Kaynarca": (40.8715, 29.2565),
    "Tersane": (40.8635, 29.2725),
    "Güzelyalı": (40.8545, 29.2845),
    "Aydıntepe": (40.8465, 29.2935),
    "İçmeler": (40.8415, 29.3005),
    "Tuzla": (40.8365, 29.3075),
    "Çayırova": (40.8165, 29.3545),
    "Fatih": (40.8105, 29.3725),
    "Osmangazi": (40.8045, 29.3925),
    "Darıca": (40.8005, 29.4085),
    "Gebze": (40.7985, 29.4235),

    "Aksaray": (41.0115, 28.9485),
    "Emniyet-Fatih": (41.0175, 28.9395),
    "Topkapı-Ulubatlı": (41.0225, 28.9265),
    "Bayrampaşa-Maltepe": (41.0295, 28.9215),
    "Sağmalcılar": (41.0345, 28.9125),
    "Kocatepe": (41.0415, 28.9025),
    "Otogar": (41.0395, 28.8945),
    "Terazidere": (41.0315, 28.8905),
    "Davutpaşa-YTÜ": (41.0225, 28.8885),
    "DTM-İstanbul Fuar Merkezi": (40.9875, 28.8265),
    "Atatürk Havalimanı": (40.9825, 28.8215),
    "Esenler": (41.0435, 28.8785),
    "Menderes": (41.0415, 28.8685),
    "Üçyüzlü": (41.0385, 28.8615),
    "Bağcılar Meydan": (41.0345, 28.8565),
    "Kirazlı": (41.0325, 28.8435),

    "Vezneciler": (41.0135, 28.9595),
    "Haliç": (41.0225, 28.9665),
    "Şişhane": (41.0285, 28.9725),
    "Taksim": (41.0370, 28.9850),
    "Osmanbey": (41.0535, 28.9875),
    "Levent": (41.0785, 29.0135),
    "4. Levent": (41.0865, 29.0115),
    "Sanayi Mahallesi": (41.0935, 29.0065),
    "Seyrantepe": (41.1025, 28.9915),
    "İTÜ Ayazağa": (41.1075, 29.0215),
    "Atatürk Oto Sanayi": (41.1165, 29.0265),
    "Darüşşafaka": (41.1275, 29.0335),
    "Hacıosman": (41.1405, 29.0425),

    "Bakırköy Sahil": (40.9735, 28.8730),
    "Özgürlük Meydanı": (40.9803, 28.8726),
    "Haznedar": (41.0055, 28.8685),
    "İlkyuva": (41.0125, 28.8645),
    "Yıldıztepe": (41.0195, 28.8585),
    "Molla Gürani": (41.0265, 28.8515),
    "Yenimahalle (M3)": (41.0435, 28.8385),
    "Mahmutbey": (41.0545, 28.8325),
    "İSTOÇ": (41.0635, 28.8185),
    "İkitelli Sanayi": (41.0725, 28.8045),
    "Turgut Özal": (41.0805, 28.7955),
    "Siteler": (41.0885, 28.7885),
    "Başak Konutları": (41.0965, 28.7825),
    "Başakşehir-Metrokent": (41.1035, 28.7775),
    "Onurkent": (41.1085, 28.7745),
    "Şehir Hastanesi": (41.1135, 28.7718),
    "Toplu Konutlar": (41.1180, 28.7698),
    "Kayaşehir Merkez": (41.1225, 28.7680),

    "Çobançeşme": (41.0025, 28.8335),
    "İhlas Yuva": (41.0095, 28.8295),
    "Doğu Sanayi": (41.0165, 28.8255),
    "Mimar Sinan": (41.0245, 28.8215),
    "15 Temmuz": (41.0325, 28.8180),
    "Halkalı Caddesi": (41.0405, 28.8150),
    "Atatürk Mahallesi": (41.0485, 28.8120),
    "Bahariye (M9)": (41.0565, 28.8095),
    "MASKO": (41.0645, 28.8070),
    "Ziya Gökalp Mahallesi": (41.0755, 28.7865),
    "Olimpiyat": (41.0796, 28.7675),

    "Kadıköy": (40.9905, 29.0225),
    "Acıbadem": (41.0025, 29.0455),
    "Ünalan": (40.9985, 29.0595),
    "Göztepe (M4)": (40.9935, 29.0715),
    "Yenisahra": (40.9845, 29.0855),
    "Kozyatağı": (40.9755, 29.0985),
    "Bostancı (M4)": (40.9645, 29.1055),
    "Küçükyalı (M4)": (40.9485, 29.1215),
    "Maltepe (M4)": (40.9355, 29.1385),
    "Huzurevi": (40.9265, 29.1495),
    "Gülsuyu": (40.9195, 29.1585),
    "Esenkent": (40.9135, 29.1685),
    "Hastane-Adliye": (40.9095, 29.1785),
    "Soğanlık": (40.9075, 29.1845),
    "Kartal (M4)": (40.9055, 29.1885),
    "Yakacık-Adnan Kahveci": (40.8965, 29.2115),
    "Pendik (M4)": (40.8885, 29.2365),
    "Tavşantepe": (40.8825, 29.2515),
    "Fevzi Çakmak-Hastane": (40.8885, 29.2685),
    "Yayalar-Şeyhli": (40.8955, 29.2865),
    "Kurtköy": (40.9015, 29.3015),
    "Sabiha Gökçen Havalimanı": (40.9055, 29.3115),

    "Fıstıkağacı": (41.0285, 29.0275),
    "Bağlarbaşı": (41.0255, 29.0365),
    "Kısıklı": (41.0225, 29.0595),
    "Bulgurlu": (41.0165, 29.0755),
    "Ümraniye": (41.0255, 29.0965),
    "Çarşı (M5)": (41.0258, 29.1085),
    "Yamanevler": (41.0235, 29.1215),
    "Çakmak": (41.0215, 29.1325),
    "Ihlamurkuyu": (41.0195, 29.1425),
    "Altınşehir": (41.0175, 29.1515),
    "İmam Hatip Lisesi": (41.0165, 29.1575),
    "Dudullu": (41.0155, 29.1635),
    "Necip Fazıl": (41.0165, 29.1885),
    "Çekmeköy": (41.0185, 29.2185),
    "Meclis": (41.0085, 29.2285),
    "Sarıgazi": (41.0015, 29.2355),
    "Sancaktepe": (40.9955, 29.2405),
    "Samandıra Merkez": (40.9895, 29.2455),

    "Nispetiye": (41.0795, 29.0245),
    "Etiler": (41.0815, 29.0355),
    "Boğaziçi Üni.-Hisarüstü": (41.0845, 29.0515),
    "Aşiyan": (41.0815, 29.0565),
    "Kabataş": (41.0342, 28.9925),
    "Karaköy": (41.0225, 28.9755),
    "Beyoğlu": (41.0285, 28.9740),
    "Vadistanbul": (41.1065, 28.9865),
    "Taşkışla": (41.0425, 28.9895),
    "Maçka": (41.0455, 28.9945),
    "Eyüpsultan Teleferik": (41.0485, 28.9365),
    "Piyer Loti": (41.0535, 28.9335),

    "Yıldız": (41.0505, 29.0085),
    "Fulya": (41.0585, 29.0015),
    "Mecidiyeköy (M7)": (41.0668, 28.9942),
    "Çağlayan (M7)": (41.0725, 28.9875),
    "Kağıthane (M7)": (41.0785, 28.9805),
    "Nurtepe": (41.0785, 28.9605),
    "Alibeyköy": (41.0765, 28.9475),
    "Çırçır": (41.0775, 28.9345),
    "Veysel Karani-Akşemsettin": (41.0785, 28.9215),
    "Yeşilpınar": (41.0785, 28.9095),
    "Kazım Karabekir": (41.0785, 28.8985),
    "Yenimahalle (M7)": (41.0785, 28.8935),
    "Karadeniz Mahallesi": (41.0785, 28.8885),
    "Tekstilkent-Giyimkent": (41.0685, 28.8715),
    "Oruç Reis": (41.0635, 28.8585),
    "Göztepe Mahallesi": (41.0595, 28.8455),
    "Mahmutbey": (41.0555, 28.8325),

    "Emin Ali Paşa": (40.9615, 29.0985),
    "Ayşekadın": (40.9685, 29.0975),
    "Küçükbakkalköy": (40.9825, 29.1085),
    "İçerenköy": (40.9895, 29.1185),
    "Kayışdağı": (40.9965, 29.1315),
    "Mevlana": (41.0035, 29.1455),
    "İMES": (41.0095, 29.1555),
    "MODOKO-KEYAP": (41.0125, 29.1595),
    "Huzur": (41.0235, 29.1640),
    "Parseller": (41.0315, 29.1645),

    "Fındıklı": (41.0305, 28.9885),
    "Tophane": (41.0265, 28.9815),
    "Eminönü": (41.0175, 28.9715),
    "Gülhane": (41.0125, 28.9785),
    "Sultanahmet": (41.0085, 28.9765),
    "Çemberlitaş": (41.0085, 28.9715),
    "Beyazıt-Kapalıçarşı": (41.0105, 28.9655),
    "Laleli-İstanbul Üni.": (41.0105, 28.9585),
    "Yusufpaşa": (41.0115, 28.9435),
    "Haseki": (41.0115, 28.9365),
    "Fındıkzade": (41.0125, 28.9315),
    "Çapa-Şehremini": (41.0145, 28.9265),
    "Pazartekke": (41.0175, 28.9235),
    "Merkez Efendi": (41.0115, 28.9115),
    "Akşemsettin": (41.0075, 28.9065),
    "Mithatpaşa": (41.0035, 28.9015),
    "Seyitnizam-Akşemsettin": (40.9990, 28.8965),
    "Mehmet Akif": (41.0025, 28.8855),
    "Merter Tekstil Merkezi": (41.0085, 28.8815),
    "Güngören": (41.0145, 28.8765),
    "Akıncılar": (41.0195, 28.8715),
    "Soğanlı": (41.0245, 28.8665),
    "Yavuz Selim": (41.0285, 28.8625),
    "Güneştepe": (41.0315, 28.8595),
    "Ağa Camii": (41.0348, 28.9815),
    "Galatasaray": (41.0325, 28.9775),
    "Odakule": (41.0305, 28.9750),
    "İskele Camii": (40.9922, 29.0245),
    "Çarşı (T3)": (40.9905, 29.0275),
    "Altıyol": (40.9885, 29.0298),
    "Bahariye (T3)": (40.9862, 29.0298),
    "Kilise": (40.9838, 29.0290),
    "Moda İlkokulu": (40.9818, 29.0272),
    "Moda Caddesi": (40.9815, 29.0248),
    "Mühürdar": (40.9842, 29.0228),
    "Damga Sokak": (40.9875, 29.0222),
    "Fetihkapı": (41.0210, 28.9275),
    "Vatan": (41.0225, 28.9335),
    "Şehitlik": (41.0325, 28.9365),
    "Demirkapı": (41.0385, 28.9285),
    "Topçular": (41.0445, 28.9215),
    "Rami": (41.0505, 28.9145),
    "Uluyol-Bereç": (41.0565, 28.9085),
    "Sağmalcılar (T4)": (41.0625, 28.9025),
    "Bosna Çukurçeşme": (41.0685, 28.8965),
    "Ali Fuat Başgil": (41.0735, 28.8915),
    "Taşköprü": (41.0765, 28.8895),
    "Metris": (41.0825, 28.8855),
    "Cumhuriyet Mahallesi (T4)": (41.0865, 28.8835),
    "50. Yıl-Baştabya": (41.0935, 28.8805),
    "Hacı Şükrü": (41.1005, 28.8785),
    "Yenimahalle (T4)": (41.1065, 28.8765),
    "Sultançiftliği": (41.1115, 28.8755),
    "Cebeci": (41.1145, 28.8750),
    "Mescid-i Selam": (41.1165, 28.8745),
    "Küçükpazar": (41.0205, 28.9655),
    "Cibali": (41.0255, 28.9585),
    "Fener": (41.0305, 28.9515),
    "Balat": (41.0345, 28.9475),
    "Feshane": (41.0445, 28.9395),
    "Eyüpsultan Devlet Hastanesi": (41.0525, 28.9385),
    "Silahtarağa Mahallesi": (41.0615, 28.9415),
    "Üniversite": (41.0695, 28.9445),
    "Alibeyköy Merkez": (41.0735, 28.9465),
    "Alibeyköy Cep Otogarı": (41.0885, 28.9435),
    "Cankurtaran": (41.0055, 28.9805),
    "Kumkapı": (41.0035, 28.9665),
    "Cerrahpaşa": (41.0030, 28.9405),
    "Kocamustafapaşa": (41.0005, 28.9315),
    "Yedikule": (40.9955, 28.9235),
}

AVRUPA_KARA_GPS = [
    (41.36, 28.45), (41.32, 28.68), (41.27, 28.86), (41.25, 29.04),
    (41.23, 29.11), (41.18, 29.07), (41.12, 29.06), (41.08, 29.05),
    (41.05, 29.03), (41.04, 29.00), (41.025, 28.975), (41.042, 28.950),
    (41.058, 28.942), (41.038, 28.948), (41.018, 28.975), (41.002, 28.983),
    (41.001, 28.952), (40.985, 28.905), (40.972, 28.872), (40.962, 28.825),
    (40.975, 28.775), (40.978, 28.715), (40.962, 28.645), (41.010, 28.550),
    (41.050, 28.450),
]

ANADOLU_KARA_GPS = [
    (41.22, 29.13), (41.20, 29.35), (41.18, 29.55), (40.75, 29.55),
    (40.76, 29.42), (40.815, 29.305), (40.872, 29.235), (40.888, 29.185),
    (40.925, 29.135), (40.952, 29.095), (40.965, 29.065), (40.980, 29.025),
    (40.992, 29.023), (41.002, 29.018), (41.026, 29.015), (41.050, 29.050),
    (41.090, 29.070), (41.140, 29.090),
]

ADALAR_GPS = [
    [(40.914, 29.045), (40.914, 29.056), (40.905, 29.056), (40.905, 29.045)],
    [(40.885, 29.058), (40.885, 29.072), (40.874, 29.072), (40.874, 29.058)],
    [(40.882, 29.086), (40.882, 29.104), (40.868, 29.104), (40.868, 29.086)],
    [(40.869, 29.110), (40.869, 29.132), (40.846, 29.132), (40.846, 29.110)],
]

BOGAZ_KOPRULERI_GPS = [
    ((41.0452, 29.0355), (41.0435, 29.0425)),
    ((41.0915, 29.0555), (41.0908, 29.0665)),
    ((41.2028, 29.1065), (41.2015, 29.1215)),
]


# ==========================================
# 1. TRIE VERİ YAPISI (Otomatik Tamamlama)
# ==========================================
class TrieNode:
    def __init__(self):
        self.children = {}
        self.is_end_of_word = False
        self.orijinal_ad = ""
        self.hatlar = []


class DurakTrie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, durak_adi, hatlar):
        temiz_ad = turkce_kucuk_harf(durak_adi)
        node = self.root
        for char in temiz_ad:
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]
        node.is_end_of_word = True
        node.orijinal_ad = durak_adi
        node.hatlar = hatlar

    def get_autocomplete_suggestions(self, prefix, limit=12):
        temiz_prefix = turkce_kucuk_harf(prefix.strip())
        if not temiz_prefix:
            return []

        node = self.root
        for char in temiz_prefix:
            if char not in node.children:
                return []
            node = node.children[char]

        sonuclar = []
        self._dfs(node, sonuclar, limit)
        return sonuclar

    def _dfs(self, node, sonuclar, limit):
        if len(sonuclar) >= limit:
            return
        if node.is_end_of_word:
            sonuclar.append((node.orijinal_ad, node.hatlar))
        for char in sorted(node.children.keys()):
            self._dfs(node.children[char], sonuclar, limit)


# ==========================================
# 2. ÖZEL TRIE ARAMA KUTUSU BİLEŞENİ
# ==========================================
class TrieAramaKutusu(QLineEdit):
    onay_istendi = pyqtSignal()

    def __init__(self, trie, placeholder="", parent=None):
        super().__init__(parent)
        self.trie = trie
        self.secili_durak = None
        self._programatik_degisim = False
        self._palet = TEMA_PALETLERI["koyu"]

        self.setPlaceholderText(placeholder)
        self.setMinimumHeight(34)
        self.setClearButtonEnabled(True)

        self.popup = QListWidget()
        self.popup.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.popup.setMaximumHeight(190)
        self.tema_uygula(self._palet)
        self.popup.hide()

        self.textChanged.connect(self._metin_degisti)
        self.popup.itemClicked.connect(self._oneri_secildi)

    def tema_uygula(self, palet):
        self._palet = palet
        self.popup.setStyleSheet(f"""
            QListWidget {{
                background-color: {palet['panel_bg']};
                border: 1px solid {palet['accent']};
                border-radius: 6px;
                color: {palet['text_primary']};
            }}
            QListWidget::item {{
                padding: 6px 8px;
                border-bottom: 1px solid {palet['border']};
            }}
            QListWidget::item:hover, QListWidget::item:selected {{
                background-color: {palet['accent']};
                color: #FFFFFF;
            }}
        """)

    def keyPressEvent(self, event):
        if self.popup.isVisible() and event.key() in (Qt.Key.Key_Down, Qt.Key.Key_Up):
            sayfa_sayisi = self.popup.count()
            if sayfa_sayisi > 0:
                mevcut = self.popup.currentRow()
                if event.key() == Qt.Key.Key_Down:
                    yeni = (mevcut + 1) % sayfa_sayisi
                else:
                    yeni = (mevcut - 1) % sayfa_sayisi
                self.popup.setCurrentRow(yeni)
                return

        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            if self.popup.isVisible() and self.popup.currentItem() is not None:
                self._oneri_secildi(self.popup.currentItem())
                return
            self.popup.hide()
            self.onay_istendi.emit()
            return

        if event.key() == Qt.Key.Key_Escape and self.popup.isVisible():
            self.popup.hide()
            return

        super().keyPressEvent(event)

    def _popup_hazirla(self):
        if self.popup.parent() is None and self.window() is not None:
            self.popup.setParent(self.window())

    def _metin_degisti(self, metin):
        if self._programatik_degisim:
            return

        self.secili_durak = metin.strip() if metin.strip() else None

        oneriler = self.trie.get_autocomplete_suggestions(metin)
        if not oneriler:
            self.popup.hide()
            return

        self._popup_hazirla()
        self.popup.clear()
        for durak_adi, hatlar in oneriler:
            gorunen_hatlar = [h for h in hatlar if h != "Yaya Aktarma"]
            hat_metni = ", ".join(gorunen_hatlar) if gorunen_hatlar else ", ".join(hatlar)
            gorunen_metin = f"{durak_adi}  [{hat_metni}]"
            item = QListWidgetItem(gorunen_metin)
            item.setData(Qt.ItemDataRole.UserRole, durak_adi)
            self.popup.addItem(item)

        if self.popup.count() > 0:
            self.popup.setCurrentRow(0)

        if self.window() is not None:
            konum = self.mapTo(self.window(), QPoint(0, self.height() + 2))
            genislik = self.width()
            if konum.x() + genislik > self.window().width() - 8:
                konum.setX(self.window().width() - genislik - 8)
            yukseklik = min(195, len(oneriler) * 30 + 8)
            self.popup.setGeometry(konum.x(), konum.y(), genislik, yukseklik)
            self.popup.raise_()
            self.popup.show()

    def _oneri_secildi(self, item):
        durak_adi = item.data(Qt.ItemDataRole.UserRole)
        self.durak_ayarla(durak_adi, item.text())
        self.popup.hide()

    def durak_ayarla(self, saf_durak_adi, gorunen_metin=None):
        self._programatik_degisim = True
        self.secili_durak = saf_durak_adi
        self.setText(gorunen_metin if gorunen_metin else (saf_durak_adi or ""))
        self._programatik_degisim = False

    def focusOutEvent(self, event):
        QTimer.singleShot(120, self.popup.hide)
        super().focusOutEvent(event)


# ==========================================
# 3. HARİTA ÜZERİ ÖZET OVERLAY KARTI
# ==========================================
class HaritaOzetOverlay(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._palet = TEMA_PALETLERI["koyu"]

        ana = QVBoxLayout(self)
        ana.setContentsMargins(14, 10, 14, 10)
        ana.setSpacing(6)

        self.baslik = QLabel("ROTA ÖZETİ")
        ana.addWidget(self.baslik)

        metrik_satiri = QHBoxLayout()
        metrik_satiri.setSpacing(14)

        self.lbl_sure, self._sure_ust = self._metrik_kutusu_ekle(metrik_satiri, "TOPLAM SÜRE", "-")
        self.lbl_aktarma, self._aktarma_ust = self._metrik_kutusu_ekle(metrik_satiri, "AKTARMA", "-")
        self.lbl_maliyet, self._maliyet_ust = self._metrik_kutusu_ekle(metrik_satiri, "TOPLAM MALİYET", "-")
        self.lbl_yogunluk, self._yogunluk_ust = self._metrik_kutusu_ekle(metrik_satiri, "ORT. YOĞUNLUK", "-")

        ana.addLayout(metrik_satiri)
        self.tema_uygula(self._palet)
        self.hide()

    def tema_uygula(self, palet):
        self._palet = palet
        self.setStyleSheet(f"""
            HaritaOzetOverlay {{
                background-color: {palet['overlay_bg']};
                border: 1px solid {palet['border_strong']};
                border-radius: 10px;
            }}
            QLabel {{
                background-color: transparent;
                border: none;
            }}
        """)
        self.baslik.setStyleSheet(
            f"color: {palet['accent_soft']}; font-size: 11px; font-weight: 700; letter-spacing: 0.8px;"
        )
        for ust_lbl in (self._sure_ust, self._aktarma_ust, self._maliyet_ust, self._yogunluk_ust):
            ust_lbl.setStyleSheet(f"color: {palet['text_secondary']}; font-size: 10px; font-weight: 600;")
        for alt_lbl in (self.lbl_sure, self.lbl_aktarma, self.lbl_maliyet):
            alt_lbl.setStyleSheet(f"color: {palet['text_primary']}; font-size: 15px; font-weight: 700;")

    def _metrik_kutusu_ekle(self, parent_layout, etiket, baslangic_deger):
        kutu = QVBoxLayout()
        kutu.setSpacing(1)
        lbl_ust = QLabel(etiket)
        lbl_alt = QLabel(baslangic_deger)
        kutu.addWidget(lbl_ust)
        kutu.addWidget(lbl_alt)
        parent_layout.addLayout(kutu)
        return lbl_alt, lbl_ust

    def yogunluk_degeri_guncelle(self, ort_yogunluk):
        if ort_yogunluk is not None:
            dolgu_hex, _, seviye = yogunluk_renk_ve_seviye(ort_yogunluk)
            self.lbl_yogunluk.setText(f"%{ort_yogunluk} ({seviye})")
            self.lbl_yogunluk.setStyleSheet(f"color: {dolgu_hex}; font-size: 14px; font-weight: 700;")
        else:
            self.lbl_yogunluk.setText("-")
            self.lbl_yogunluk.setStyleSheet(
                f"color: {self._palet['text_primary']}; font-size: 15px; font-weight: 700;"
            )

    def guncelle(self, baslangic, varis, sure_metni, aktarma_sayisi, maliyet_tl, ort_yogunluk=None):
        self.baslik.setText(f"{baslangic.upper()}  →  {varis.upper()}")
        self.lbl_sure.setText(sure_metni)
        self.lbl_aktarma.setText(f"{aktarma_sayisi} Aktarma" if aktarma_sayisi > 0 else "Aktarmasız")
        self.lbl_maliyet.setText(f"{maliyet_tl:.2f} ₺")
        self.yogunluk_degeri_guncelle(ort_yogunluk)
        self.adjustSize()
        self.show()
        self.raise_()


# ==========================================
# 4. ASENKRON HARİTA KARO (TILE) İNDİRİCİ (API Anahtarsız)
# ==========================================
class TileSinyal(QObject):
    indirildi = pyqtSignal(str, int, int, int)


class TileIndirmeGorevi(QRunnable):
    def __init__(self, servis_yolu, z, x, y, dosya_yolu, sinyal):
        super().__init__()
        self.servis_yolu = servis_yolu
        self.z = z
        self.x = x
        self.y = y
        self.dosya_yolu = dosya_yolu
        self.sinyal = sinyal

    def run(self):
        try:
            url = (
                f"https://server.arcgisonline.com/ArcGIS/rest/services/"
                f"{self.servis_yolu}/MapServer/tile/{self.z}/{self.y}/{self.x}"
            )
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "Mozilla/5.0 (IstanbulRotaPlanlayici/1.0)"}
            )
            with urllib.request.urlopen(req, timeout=6) as resp:
                veri = resp.read()
            if veri:
                os.makedirs(os.path.dirname(self.dosya_yolu), exist_ok=True)
                gecici = self.dosya_yolu + ".tmp"
                with open(gecici, "wb") as f:
                    f.write(veri)
                os.replace(gecici, self.dosya_yolu)
                self.sinyal.indirildi.emit(self.servis_yolu, self.z, self.x, self.y)
        except Exception:
            pass


# ==========================================
# 5. KUTUSUZ, SOLA YATIK DURAK ETİKET BİLEŞENİ
# ==========================================
class DurakMetinItem(QGraphicsItem):
    _HALO_OFSETLER = ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (-1, 1), (1, -1))

    def __init__(self, metin, font, renk, hiza="sol", aci=0.0, halo_renk=None):
        super().__init__()
        self.metin = metin
        self.font = font
        self.renk = QColor(renk)
        self.hiza = hiza
        self.aci = aci
        self._halo_renk = halo_renk if halo_renk is not None else QColor(10, 14, 22, 242)

        fm = QFontMetricsF(self.font)
        self.genislik = fm.horizontalAdvance(self.metin) + 4.0
        self.yukseklik = fm.height() + 2.0

        if self.hiza == "sol":
            self._text_rect = QRectF(-self.genislik, -self.yukseklik / 2.0, self.genislik, self.yukseklik)
            self._align = Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        else:
            self._text_rect = QRectF(0.0, -self.yukseklik / 2.0, self.genislik, self.yukseklik)
            self._align = Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter

        self._bound_rect = self._text_rect.adjusted(-2.0, -2.0, 2.0, 2.0)

        if aci != 0.0:
            self.setRotation(aci)

    def sahne_poligonu(self, lx, ly):
        rad = math.radians(self.aci)
        cos_a = math.cos(rad)
        sin_a = math.sin(rad)
        r = self._text_rect.adjusted(-1.5, -1.0, 1.5, 1.0)
        koseler = (
            (r.left(), r.top()),
            (r.right(), r.top()),
            (r.right(), r.bottom()),
            (r.left(), r.bottom()),
        )
        return QPolygonF([
            QPointF(lx + rx * cos_a - ry * sin_a, ly + rx * sin_a + ry * cos_a)
            for rx, ry in koseler
        ])

    def boundingRect(self):
        return self._bound_rect

    def paint(self, painter, option, widget=None):
        painter.setFont(self.font)
        painter.setPen(self._halo_renk)
        for dx, dy in self._HALO_OFSETLER:
            painter.drawText(self._text_rect.translated(dx, dy), self._align, self.metin)

        painter.setPen(self.renk)
        painter.drawText(self._text_rect, self._align, self.metin)


# ==========================================
# 6. Legend
# ==========================================
class HaritaLegendOverlay(QFrame):
    hat_vurgulandi = pyqtSignal(object)

    HAT_ACIKLAMALARI = {
        "M1A": "M1A Yenikapı – Atatürk Havalimanı",
        "M1B": "M1B Yenikapı – Kirazlı",
        "M2": "M2 Yenikapı – Hacıosman",
        "M2 (Seyrantepe Şubesi)": "M2 Seyrantepe Şubesi",
        "M3": "M3 Bakırköy Sahil – Kayaşehir Merkez",
        "M4": "M4 Kadıköy – Sabiha Gökçen",
        "M5": "M5 Üsküdar – Samandıra Merkez",
        "M6": "M6 Levent – Boğaziçi Üni./Hisarüstü",
        "M7": "M7 Yıldız – Mahmutbey",
        "M8": "M8 Bostancı – Parseller",
        "M9": "M9 Ataköy – Olimpiyat",
        "M11": "M11 Gayrettepe – İST – Halkalı",
        "Marmaray": "Marmaray Halkalı – Gebze",
        "Metrobüs": "Metrobüs Beylikdüzü – Söğütlüçeşme",
        "T1": "T1 Kabataş – Bağcılar",
        "T2": "T2 Taksim – Galatasaray",
        "T3": "T3 Kadıköy – Moda (Ring)",
        "T4": "T4 Topkapı – Mescid-i Selam",
        "T5": "T5 Eminönü – Alibeyköy Cep Otogarı",
        "T6": "T6 Kazlıçeşme – Sirkeci",
        "F1": "F1 Taksim – Kabataş Füniküler",
        "F2": "F2 Karaköy – Beyoğlu (Tünel)",
        "F3": "F3 Seyrantepe – Vadistanbul",
        "F4": "F4 Boğaziçi Üni./Hisarüstü – Aşiyan",
        "TF1": "TF1 Maçka – Taşkışla Teleferik",
        "TF2": "TF2 Eyüpsultan – Piyer Loti Teleferik",
        "Yaya Aktarma": "Yaya Aktarma / Yürüme",
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self._acik = True
        self._kapali_hatlar = set()
        self._hat_satirlari = {}
        self._simge_etiketleri = []
        self._palet = TEMA_PALETLERI["koyu"]

        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setMouseTracking(True)
        self._bekleyen_hat = None
        self._aktif_vurgulu_hat = None
        self._hover_timer = QTimer(self)
        self._hover_timer.setSingleShot(True)
        self._hover_timer.setInterval(50)
        self._hover_timer.timeout.connect(self._vurgulama_uygula)

        ana = QVBoxLayout(self)
        ana.setContentsMargins(10, 8, 10, 8)
        ana.setSpacing(6)

        ust = QHBoxLayout()
        ust.setSpacing(8)

        self.lbl_baslik = QLabel("HATLAR & SİMGELER")
        ust.addWidget(self.lbl_baslik)
        ust.addStretch()

        self.btn_ac_kapa = QPushButton("▾ Gizle")
        self.btn_ac_kapa.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_ac_kapa.clicked.connect(self._durum_degistir)
        ust.addWidget(self.btn_ac_kapa)
        ana.addLayout(ust)

        self.govde = QWidget()
        self.govde.setStyleSheet("background-color: transparent; border: none;")
        govde_duzen = QVBoxLayout(self.govde)
        govde_duzen.setContentsMargins(0, 0, 0, 0)
        govde_duzen.setSpacing(6)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll.setMaximumHeight(205)
        self.scroll.setMinimumWidth(245)

        liste_widget = QWidget()
        liste_widget.setStyleSheet("background-color: transparent;")
        liste_duzen = QVBoxLayout(liste_widget)
        liste_duzen.setContentsMargins(6, 5, 6, 5)
        liste_duzen.setSpacing(2)

        for hat_kod, hex_renk in HAT_RENKLERI.items():
            satir = self._hat_satiri_olustur(hat_kod, hex_renk)
            liste_duzen.addWidget(satir)

        liste_duzen.addStretch()
        self.scroll.setWidget(liste_widget)
        govde_duzen.addWidget(self.scroll)

        self.ayirac = QFrame()
        self.ayirac.setFixedHeight(1)
        govde_duzen.addWidget(self.ayirac)

        self.lbl_simge_baslik = QLabel("DURAK & ÇİZGİ ANLAMLARI")
        govde_duzen.addWidget(self.lbl_simge_baslik)

        simge_duzen = QVBoxLayout()
        simge_duzen.setSpacing(3)
        simge_duzen.addWidget(self._simge_aciklama_satiri("normal", "Normal durak noktası"))
        simge_duzen.addWidget(self._simge_aciklama_satiri("aktarma", "Aktarma / kesişim durağı"))
        simge_duzen.addWidget(self._simge_aciklama_satiri("kapali_durak", "Kapalı durak (hat yaylı + kesikli halka)"))
        simge_duzen.addWidget(self._simge_aciklama_satiri("kapali_hat", "Kapalı hat (kesikli çizgi + mat renk)"))
        simge_duzen.addWidget(self._simge_aciklama_satiri("yaya", "Yaya aktarma bağlantısı (noktalı)"))
        govde_duzen.addLayout(simge_duzen)

        ana.addWidget(self.govde)
        self.tema_uygula(self._palet)
        self.kapali_hatlari_guncelle(set())

    def tema_uygula(self, palet):
        self._palet = palet
        self.setStyleSheet(f"""
            HaritaLegendOverlay {{
                background-color: {palet['overlay_bg']};
                border: 1px solid {palet['border_strong']};
                border-radius: 10px;
            }}
            QLabel {{
                background-color: transparent;
                border: none;
            }}
        """)
        self.lbl_baslik.setStyleSheet(
            f"color: {palet['accent_soft']}; font-size: 11px; font-weight: 700; letter-spacing: 0.7px;"
        )
        self.btn_ac_kapa.setStyleSheet(f"""
            QPushButton {{
                background-color: {palet['card_bg']};
                border: 1px solid {palet['border_strong']};
                border-radius: 5px;
                color: {palet['text_primary']};
                font-size: 10px;
                font-weight: 700;
                padding: 2px 7px;
            }}
            QPushButton:hover {{
                background-color: {palet['hover_bg']};
            }}
        """)
        self.scroll.setStyleSheet(f"""
            QScrollArea {{
                background-color: {palet['input_bg']};
                border: 1px solid {palet['border']};
                border-radius: 6px;
            }}
            QScrollBar:vertical {{
                background: {palet['input_bg']};
                width: 6px;
                margin: 2px;
                border-radius: 3px;
            }}
            QScrollBar::handle:vertical {{
                background: {palet['border_strong']};
                border-radius: 3px;
                min-height: 20px;
            }}
        """)
        self.ayirac.setStyleSheet(f"background-color: {palet['border']}; border: none;")
        self.lbl_simge_baslik.setStyleSheet(
            f"color: {palet['text_secondary']}; font-size: 10px; font-weight: 700; letter-spacing: 0.6px;"
        )
        for lbl in self._simge_etiketleri:
            lbl.setStyleSheet(f"color: {palet['text_primary']}; font-size: 10px;")
        self.kapali_hatlari_guncelle(self._kapali_hatlar)

    def _hat_satiri_olustur(self, hat_kod, hex_renk):
        satir = QFrame()
        satir.setCursor(Qt.CursorShape.PointingHandCursor)
        satir.setMouseTracking(True)
        h = QHBoxLayout(satir)
        h.setContentsMargins(5, 3, 5, 3)
        h.setSpacing(7)

        renk_kutu = QLabel()
        renk_kutu.setFixedSize(16, 6)
        h.addWidget(renk_kutu)

        ad_metni = self.HAT_ACIKLAMALARI.get(hat_kod, hat_kod)
        lbl_ad = QLabel(ad_metni)
        lbl_ad.setStyleSheet("font-size: 11px; font-weight: 600;")
        h.addWidget(lbl_ad, 1)

        lbl_durum = QLabel("")
        lbl_durum.setStyleSheet("font-size: 9px; font-weight: 700;")
        h.addWidget(lbl_durum)

        self._hat_satirlari[hat_kod] = {
            "widget": satir,
            "kutu": renk_kutu,
            "ad": lbl_ad,
            "durum": lbl_durum,
            "hex": hex_renk,
        }

        satir.enterEvent = lambda e, hk=hat_kod: self._satir_hover_gir(hk)
        satir.leaveEvent = lambda e, hk=hat_kod: self._satir_hover_cik(hk)
        return satir

    def _simge_aciklama_satiri(self, tur, aciklama):
        w = QWidget()
        w.setStyleSheet("background-color: transparent;")
        h = QHBoxLayout(w)
        h.setContentsMargins(2, 0, 2, 0)
        h.setSpacing(7)

        ikon = QLabel()
        ikon.setFixedSize(18, 14)
        pm = QPixmap(18, 14)
        pm.fill(Qt.GlobalColor.transparent)
        p = QPainter(pm)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        if tur == "normal":
            p.setPen(QPen(QColor("#090D16"), 1.1))
            p.setBrush(QBrush(QColor("#CBD5E1")))
            p.drawEllipse(QRectF(5, 3, 8, 8))
        elif tur == "aktarma":
            p.setPen(QPen(QColor("#F59E0B"), 1.8))
            p.setBrush(QBrush(QColor("#FFFFFF")))
            p.drawEllipse(QRectF(4, 2, 10, 10))
        elif tur == "kapali_durak":
            p.setPen(QPen(QColor("#FB7185"), 1.2, Qt.PenStyle.DashLine))
            p.setBrush(QBrush(Qt.BrushStyle.NoBrush))
            p.drawEllipse(QRectF(2.5, 0.5, 13, 13))
            p.setPen(QPen(QColor("#090D16"), 1.0))
            p.setBrush(QBrush(QColor("#64748B")))
            p.drawEllipse(QRectF(5, 3, 8, 8))
        elif tur == "kapali_hat":
            p.setPen(QPen(QColor(148, 163, 184, 150), 2.2, Qt.PenStyle.DashLine))
            p.drawLine(QPointF(1, 7), QPointF(17, 7))
        elif tur == "yaya":
            p.setPen(QPen(QColor("#CBD5E1"), 2.2, Qt.PenStyle.DotLine))
            p.drawLine(QPointF(1, 7), QPointF(17, 7))

        p.end()
        ikon.setPixmap(pm)
        h.addWidget(ikon)

        lbl = QLabel(aciklama)
        lbl.setStyleSheet(f"color: {self._palet['text_primary']}; font-size: 10px;")
        self._simge_etiketleri.append(lbl)
        h.addWidget(lbl, 1)
        return w

    def _satir_hover_gir(self, hat_kod):
        self._bekleyen_hat = hat_kod
        self._hover_timer.start()

    def _satir_hover_cik(self, hat_kod):
        if self._bekleyen_hat == hat_kod:
            self._bekleyen_hat = None
            self._hover_timer.start()

    def leaveEvent(self, event):
        self._bekleyen_hat = None
        self._hover_timer.start()
        super().leaveEvent(event)

    def _vurgulama_uygula(self):
        if self._bekleyen_hat != self._aktif_vurgulu_hat:
            self._aktif_vurgulu_hat = self._bekleyen_hat
            self.hat_vurgulandi.emit(self._aktif_vurgulu_hat)

    def kapali_hatlari_guncelle(self, kapali_hatlar):
        self._kapali_hatlar = set(kapali_hatlar or set())
        for hat_kod, bilesen in self._hat_satirlari.items():
            kapali = hat_kod in self._kapali_hatlar
            renk = QColor(bilesen["hex"])
            if kapali:
                gri = QColor("#94A3B8")
                r = int(renk.red() * 0.42 + gri.red() * 0.58)
                g = int(renk.green() * 0.42 + gri.green() * 0.58)
                b = int(renk.blue() * 0.42 + gri.blue() * 0.58)
                efektif_hex = f"#{r:02X}{g:02X}{b:02X}"
                bilesen["kutu"].setStyleSheet(
                    f"background-color: {efektif_hex}; border: 1px dashed #64748B; border-radius: 2px;"
                )
                bilesen["ad"].setStyleSheet(
                    f"color: {self._palet['text_muted']}; font-size: 11px; font-weight: 500;"
                )
                bilesen["durum"].setText("KAPALI")
                bilesen["durum"].setStyleSheet("color: #E11D48; font-size: 9px; font-weight: 700;")
            else:
                bilesen["kutu"].setStyleSheet(
                    f"background-color: {bilesen['hex']}; border-radius: 2px;"
                )
                bilesen["ad"].setStyleSheet(
                    f"color: {self._palet['text_primary']}; font-size: 11px; font-weight: 600;"
                )
                bilesen["durum"].setText("")
                bilesen["durum"].setStyleSheet("")

    def _durum_degistir(self):
        self._acik = not self._acik
        self.govde.setVisible(self._acik)
        self.btn_ac_kapa.setText("▾ Gizle" if self._acik else "▸ Göster")
        self.adjustSize()
        if isinstance(self.parent(), IstanbulHaritaView):
            self.parent()._overlay_konumlarini_guncelle()


# ==========================================
# 7. KAVİSLİ & PARALEL ŞERİTLİ İSTANBUL HARİTASI
# ==========================================
class IstanbulHaritaView(QGraphicsView):
    BASE_Z = 11
    TILE_SCENE_SIZE = 512.0
    X0 = 1185
    X1 = 1193
    Y0 = 764
    Y1 = 771
    SERIT_ARALIGI = 4.6

    def __init__(self, motor, parent=None):
        super().__init__(parent)
        self.motor = motor
        self._palet = TEMA_PALETLERI["koyu"]

        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)

        self.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        self.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self._zoom_anim_timer = QTimer(self)
        self._zoom_anim_timer.setInterval(16)
        self._zoom_anim_timer.timeout.connect(self._zoom_anim_adim)
        self._zoom_anim_adim_sayisi = 0
        self._zoom_anim_toplam_adim = 22
        self._zoom_baslangic_scale = 1.0
        self._zoom_hedef_scale = 1.0
        self._zoom_baslangic_merkez = QPointF()
        self._zoom_hedef_merkez = QPointF()

        self._buton_zoom_carpani = 1.25
        self._tekerlek_zoom_carpani = 1.20
        self._min_zoom_scale = 0.22
        self._max_zoom_scale = 8.0
        self._rota_kenar_payi = 180.0
        self._rota_max_scale = 2.0

        self.scene_w = (self.X1 - self.X0) * self.TILE_SCENE_SIZE
        self.scene_h = (self.Y1 - self.Y0) * self.TILE_SCENE_SIZE
        self.scene.setSceneRect(0, 0, self.scene_w, self.scene_h)

        self._kullanici_zoom_yapti = False
        self._sokak_haritasi_aktif = True
        self._aktif_adimlar = None
        self._tum_durak_isimleri_goster = True

        self._secili_gun = "Pazartesi"
        self._secili_saat = 8
        self._yogunluk_verisi = None
        self._yogunluk_renk_aktif = True

        self._hat_cizim_kayitlari = []
        self._durak_cizim_kayitlari = []

        self.base_dizini = os.path.dirname(os.path.abspath(__file__))
        self.tile_havuzu = QThreadPool.globalInstance()
        self.tile_sinyal = TileSinyal()
        self.tile_sinyal.indirildi.connect(self._tile_hazir)
        self._istenen_tilelar = set()
        self._tile_itemlari = {}

        self.hat_zincirleri = self._hat_zincirlerini_cikar()
        self.durak_koordinatlari = self._koordinatlari_hesapla()
        self.kenar_serit_haritasi = self._kenar_seritlerini_hesapla()

        self.overlay = HaritaOzetOverlay(self)
        self._zoom_kontrolleri_olustur()
        self._vurgulanan_hat = None
        self.legend = HaritaLegendOverlay(self)
        self.legend.hat_vurgulandi.connect(self._hat_vurgula)

        self.tema_uygula(self._palet)
        self.haritayi_ciz(aktif_adimlar=None)
        self._temel_tilelari_yukle()

    def _onbellek_dizini(self):
        return os.path.join(self.base_dizini, self._palet["tile_cache_dir"])

    def tema_uygula(self, palet):
        self._palet = palet
        self.setStyleSheet(
            f"border: 1px solid {palet['border']}; border-radius: 8px; background-color: {palet['map_bg']};"
        )
        self.zoom_bar.setStyleSheet(f"""
            QFrame {{
                background-color: {palet['overlay_bg']};
                border: 1px solid {palet['border_strong']};
                border-radius: 6px;
            }}
            QPushButton {{
                background-color: transparent;
                border: none;
                color: {palet['text_primary']};
                font-size: 13px;
                font-weight: bold;
                padding: 5px 9px;
            }}
            QPushButton:hover {{
                background-color: {palet['hover_bg']};
            }}
        """)
        self.btn_katman.setStyleSheet(
            f"font-size: 11px; color: {palet['accent_soft']}; padding: 5px 8px;"
        )
        self.btn_sifirla.setStyleSheet("font-size: 11px; padding: 5px 8px;")
        self.overlay.tema_uygula(palet)
        self.legend.tema_uygula(palet)

        for (servis, _, _, _), item in self._tile_itemlari.items():
            item.setVisible(self._sokak_haritasi_aktif and servis == palet["tile_service"])

        if self._sokak_haritasi_aktif:
            self._temel_tilelari_yukle()
            self._gorunur_detay_tilelari_yukle()

        if hasattr(self, "haritayi_ciz"):
            self.haritayi_ciz(self._aktif_adimlar)
        self._overlay_konumlarini_guncelle()

    @classmethod
    def gps_to_scene(cls, lat, lon):
        n = 2 ** cls.BASE_Z
        x_tile = (lon + 180.0) / 360.0 * n
        lat_rad = math.radians(lat)
        y_tile = (1.0 - math.asinh(math.tan(lat_rad)) / math.pi) / 2.0 * n
        sx = (x_tile - cls.X0) * cls.TILE_SCENE_SIZE
        sy = (y_tile - cls.Y0) * cls.TILE_SCENE_SIZE
        return sx, sy

    def _tile_scene_rect(self, z, tx, ty):
        olcek = 2 ** (self.BASE_Z - z)
        bx0 = tx * olcek
        by0 = ty * olcek
        sx = (bx0 - self.X0) * self.TILE_SCENE_SIZE
        sy = (by0 - self.Y0) * self.TILE_SCENE_SIZE
        boyut = olcek * self.TILE_SCENE_SIZE
        return QRectF(sx, sy, boyut, boyut)

    def _temel_tilelari_yukle(self):
        if not self._sokak_haritasi_aktif:
            return
        for tx in range(self.X0, self.X1):
            for ty in range(self.Y0, self.Y1):
                self._tile_talep_et(self.BASE_Z, tx, ty)

    def _gorunur_detay_tilelari_yukle(self):
        if not self._sokak_haritasi_aktif:
            return
        scale = self.transform().m11()
        if scale < 0.55:
            return

        hedef_z = 13 if scale >= 1.15 else 12
        gorunen = self.mapToScene(self.viewport().rect()).boundingRect()
        olcek = 2 ** (self.BASE_Z - hedef_z)

        bx_min = self.X0 + gorunen.left() / self.TILE_SCENE_SIZE
        bx_max = self.X0 + gorunen.right() / self.TILE_SCENE_SIZE
        by_min = self.Y0 + gorunen.top() / self.TILE_SCENE_SIZE
        by_max = self.Y0 + gorunen.bottom() / self.TILE_SCENE_SIZE

        tx0 = max(0, int(math.floor(bx_min / olcek)))
        tx1 = int(math.floor(bx_max / olcek))
        ty0 = max(0, int(math.floor(by_min / olcek)))
        ty1 = int(math.floor(by_max / olcek))

        if (tx1 - tx0 + 1) * (ty1 - ty0 + 1) > 24:
            return

        for tx in range(tx0, tx1 + 1):
            for ty in range(ty0, ty1 + 1):
                self._tile_talep_et(hedef_z, tx, ty)

    def _tile_talep_et(self, z, tx, ty):
        servis = self._palet["tile_service"]
        anahtar = (servis, z, tx, ty)
        dosya = os.path.join(self._onbellek_dizini(), str(z), str(tx), f"{ty}.png")

        if os.path.exists(dosya):
            if anahtar not in self._tile_itemlari:
                self._tile_sahneye_ekle(servis, z, tx, ty, dosya)
            else:
                self._tile_itemlari[anahtar].setVisible(self._sokak_haritasi_aktif)
            return

        if anahtar in self._istenen_tilelar:
            return
        self._istenen_tilelar.add(anahtar)
        gorev = TileIndirmeGorevi(servis, z, tx, ty, dosya, self.tile_sinyal)
        self.tile_havuzu.start(gorev)

    def _tile_hazir(self, servis, z, tx, ty):
        dizin = os.path.join(
            self.base_dizini,
            TEMA_PALETLERI["koyu"]["tile_cache_dir"]
            if servis == TEMA_PALETLERI["koyu"]["tile_service"]
            else TEMA_PALETLERI["acik"]["tile_cache_dir"],
            str(z), str(tx), f"{ty}.png"
        )
        if os.path.exists(dizin):
            self._tile_sahneye_ekle(servis, z, tx, ty, dizin)

    def _tile_sahneye_ekle(self, servis, z, tx, ty, dosya):
        anahtar = (servis, z, tx, ty)
        if anahtar in self._tile_itemlari:
            return
        pix = QPixmap(dosya)
        if pix.isNull():
            return

        rect = self._tile_scene_rect(z, tx, ty)
        item = QGraphicsPixmapItem(pix)
        item.setTransformationMode(Qt.TransformationMode.SmoothTransformation)
        item.setPos(rect.topLeft())
        item.setScale(rect.width() / pix.width())
        item.setZValue(-5 if z == self.BASE_Z else -4)
        item.setVisible(self._sokak_haritasi_aktif and servis == self._palet["tile_service"])
        self.scene.addItem(item)
        self._tile_itemlari[anahtar] = item

    def _zoom_kontrolleri_olustur(self):
        self.zoom_bar = QFrame(self)
        h = QHBoxLayout(self.zoom_bar)
        h.setContentsMargins(4, 2, 4, 2)
        h.setSpacing(2)

        self.btn_katman = QPushButton("Harita: Sokak")
        self.btn_katman.clicked.connect(self._harita_katmani_degistir)

        btn_arti = QPushButton("+")
        btn_eksi = QPushButton("−")
        self.btn_sifirla = QPushButton("Sığdır")

        btn_arti.clicked.connect(lambda: self._zoom_yap(self._buton_zoom_carpani))
        btn_eksi.clicked.connect(lambda: self._zoom_yap(1.0 / self._buton_zoom_carpani))
        self.btn_sifirla.clicked.connect(self.gorunumu_sifirla)

        h.addWidget(self.btn_katman)
        h.addWidget(btn_arti)
        h.addWidget(btn_eksi)
        h.addWidget(self.btn_sifirla)
        self.zoom_bar.adjustSize()

    def _guvenli_olcekle(self, faktor):
        mevcut_scale = self.transform().m11()
        hedef_scale = mevcut_scale * faktor

        hedef_scale = max(self._min_zoom_scale, min(self._max_zoom_scale, hedef_scale))
        if abs(hedef_scale - mevcut_scale) < 1e-6:
            return

        efektif_faktor = hedef_scale / mevcut_scale
        self._kullanici_zoom_yapti = True
        self.scale(efektif_faktor, efektif_faktor)
        self._gorunur_detay_tilelari_yukle()

    def _harita_katmani_degistir(self):
        self._sokak_haritasi_aktif = not self._sokak_haritasi_aktif
        self.btn_katman.setText("Harita: Sokak" if self._sokak_haritasi_aktif else "Harita: Vektör")
        self.zoom_bar.adjustSize()
        self.zoom_bar.move(max(16, self.width() - self.zoom_bar.width() - 16), 16)
        for (servis, _, _, _), item in self._tile_itemlari.items():
            item.setVisible(self._sokak_haritasi_aktif and servis == self._palet["tile_service"])
        if self._sokak_haritasi_aktif:
            self._temel_tilelari_yukle()
            self._gorunur_detay_tilelari_yukle()

    def _zoom_yap(self, faktor):
        onceki_anchor = self.transformationAnchor()
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        try:
            self._guvenli_olcekle(faktor)
        finally:
            self.setTransformationAnchor(onceki_anchor)

    def _hedef_rota_transformu_hesapla(self, aktif_adimlar, kenar_payi=None, max_scale=None):
        kenar_payi = self._rota_kenar_payi if kenar_payi is None else kenar_payi
        max_scale = self._rota_max_scale if max_scale is None else max_scale
        noktalar = [
            self.durak_koordinatlari[adim[0]]
            for adim in aktif_adimlar
            if adim[0] in self.durak_koordinatlari
        ]
        if not noktalar:
            return None, None

        xs = [p[0] for p in noktalar]
        ys = [p[1] for p in noktalar]

        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)

        if max_x - min_x < 40.0:
            merkez_x = (min_x + max_x) * 0.5
            min_x, max_x = merkez_x - 20.0, merkez_x + 20.0
        if max_y - min_y < 40.0:
            merkez_y = (min_y + max_y) * 0.5
            min_y, max_y = merkez_y - 20.0, merkez_y + 20.0

        hedef_rect = QRectF(
            min_x - kenar_payi,
            min_y - kenar_payi,
            (max_x - min_x) + 2.0 * kenar_payi,
            (max_y - min_y) + 2.0 * kenar_payi,
        )

        vp_rect = self.viewport().rect()
        if vp_rect.width() <= 0 or vp_rect.height() <= 0 or hedef_rect.width() <= 0 or hedef_rect.height() <= 0:
            return None, None

        sx = vp_rect.width() / hedef_rect.width()
        sy = vp_rect.height() / hedef_rect.height()
        ham_scale = min(sx, sy)

        ust_sinir = min(self._max_zoom_scale, max_scale)
        hedef_scale = max(self._min_zoom_scale, min(ust_sinir, ham_scale))
        hedef_merkez = hedef_rect.center()
        return hedef_scale, hedef_merkez

    def rotaya_odaklan(self, aktif_adimlar, kenar_payi=None, max_scale=None, animasyonlu=True):
        kenar_payi = self._rota_kenar_payi if kenar_payi is None else kenar_payi
        max_scale = self._rota_max_scale if max_scale is None else max_scale
        if not aktif_adimlar:
            return

        hedef_scale, hedef_merkez = self._hedef_rota_transformu_hesapla(
            aktif_adimlar, kenar_payi=kenar_payi, max_scale=max_scale
        )
        if hedef_scale is None or hedef_merkez is None:
            return

        self._kullanici_zoom_yapti = True
        mevcut_scale = self.transform().m11()
        mevcut_merkez = self.mapToScene(self.viewport().rect().center())

        if not animasyonlu:
            self._zoom_anim_timer.stop()
            self.resetTransform()
            self.scale(hedef_scale, hedef_scale)
            self.centerOn(hedef_merkez)
            self._gorunur_detay_tilelari_yukle()
            return

        self._zoom_anim_timer.stop()
        self._zoom_baslangic_scale = mevcut_scale
        self._zoom_hedef_scale = hedef_scale
        self._zoom_baslangic_merkez = mevcut_merkez
        self._zoom_hedef_merkez = hedef_merkez
        self._zoom_anim_adim_sayisi = 0
        self._zoom_anim_toplam_adim = 22
        self._zoom_anim_timer.start()

    def mousePressEvent(self, event):
        if self._zoom_anim_timer.isActive():
            self._zoom_anim_timer.stop()
        super().mousePressEvent(event)

    def _zoom_anim_adim(self):
        self._zoom_anim_adim_sayisi += 1
        t = min(1.0, self._zoom_anim_adim_sayisi / max(1, self._zoom_anim_toplam_adim))

        ease = 1.0 - ((1.0 - t) ** 3)

        ara_scale = self._zoom_baslangic_scale + (self._zoom_hedef_scale - self._zoom_baslangic_scale) * ease
        ara_x = self._zoom_baslangic_merkez.x() + (self._zoom_hedef_merkez.x() - self._zoom_baslangic_merkez.x()) * ease
        ara_y = self._zoom_baslangic_merkez.y() + (self._zoom_hedef_merkez.y() - self._zoom_baslangic_merkez.y()) * ease

        self.resetTransform()
        self.scale(ara_scale, ara_scale)
        self.centerOn(QPointF(ara_x, ara_y))

        if t >= 1.0:
            self._zoom_anim_timer.stop()
            self._gorunur_detay_tilelari_yukle()

    def _sehir_merkezine_sigdir(self):
        sol_ust = QPointF(*self.gps_to_scene(41.28, 28.61))
        sag_alt = QPointF(*self.gps_to_scene(40.78, 29.45))
        self.fitInView(QRectF(sol_ust, sag_alt), Qt.AspectRatioMode.KeepAspectRatio)

        mevcut_scale = self.transform().m11()
        if mevcut_scale < self._min_zoom_scale:
            self.scale(self._min_zoom_scale / mevcut_scale, self._min_zoom_scale / mevcut_scale)

    def wheelEvent(self, event):
        if self._zoom_anim_timer.isActive():
            self._zoom_anim_timer.stop()
        delta_y = event.angleDelta().y()
        if delta_y == 0:
            return
        faktor = self._tekerlek_zoom_carpani if delta_y > 0 else 1.0 / self._tekerlek_zoom_carpani
        self._guvenli_olcekle(faktor)

    def gorunumu_sifirla(self):
        self._kullanici_zoom_yapti = False
        self._sehir_merkezine_sigdir()

    def mouseReleaseEvent(self, event):
        super().mouseReleaseEvent(event)
        self._gorunur_detay_tilelari_yukle()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._overlay_konumlarini_guncelle()
        if not self._kullanici_zoom_yapti:
            self._sehir_merkezine_sigdir()

    def showEvent(self, event):
        super().showEvent(event)
        if not self._kullanici_zoom_yapti:
            self._sehir_merkezine_sigdir()

    def _hat_vurgula(self, hat_kod):
        if self._vurgulanan_hat == hat_kod:
            return
        self._vurgulanan_hat = hat_kod
        self._vurgulama_stillerini_uygula()

    def _overlay_konumlarini_guncelle(self):
        self.overlay.move(16, 16)
        self.zoom_bar.adjustSize()
        self.zoom_bar.move(max(16, self.width() - self.zoom_bar.width() - 16), 16)
        self.legend.adjustSize()
        lx = max(16, self.width() - self.legend.width() - 16)
        ly = max(16, self.height() - self.legend.height() - 16)
        self.legend.move(lx, ly)

    def _hat_zincirlerini_cikar(self):
        hat_komsulari = {}
        for durak, komsular in self.motor.graf.items():
            for k in komsular:
                hat = k["hat"]
                hat_komsulari.setdefault(hat, {}).setdefault(durak, set()).add(k["hedef"])
                hat_komsulari.setdefault(hat, {}).setdefault(k["hedef"], set()).add(durak)

        hat_zincirleri = {}
        for hat, komsu_map in hat_komsulari.items():
            ziyaret_kenarlar = set()
            zincirler = []

            baslangic_adaylari = [d for d, kom in komsu_map.items() if len(kom) != 2]
            if not baslangic_adaylari and komsu_map:
                baslangic_adaylari = [next(iter(komsu_map))]

            for bas in baslangic_adaylari:
                for komsu in sorted(komsu_map[bas]):
                    kenar = tuple(sorted([bas, komsu]))
                    if kenar in ziyaret_kenarlar:
                        continue
                    zincir = [bas]
                    onceki = bas
                    mevcut = komsu
                    ziyaret_kenarlar.add(kenar)
                    zincir.append(mevcut)

                    while len(komsu_map[mevcut]) == 2:
                        sonraki_adaylar = [n for n in komsu_map[mevcut] if n != onceki]
                        if not sonraki_adaylar:
                            break
                        sonraki = sonraki_adaylar[0]
                        sonraki_kenar = tuple(sorted([mevcut, sonraki]))
                        if sonraki_kenar in ziyaret_kenarlar:
                            break
                        ziyaret_kenarlar.add(sonraki_kenar)
                        zincir.append(sonraki)
                        onceki, mevcut = mevcut, sonraki

                    zincirler.append(zincir)

            for u, komsular in komsu_map.items():
                for v in komsular:
                    kenar = tuple(sorted([u, v]))
                    if kenar not in ziyaret_kenarlar:
                        ziyaret_kenarlar.add(kenar)
                        zincirler.append([u, v])

            hat_zincirleri[hat] = zincirler
        return hat_zincirleri

    def _koordinatlari_hesapla(self):
        gps_norm = {
            turkce_kucuk_harf(ad): self.gps_to_scene(lat, lon)
            for ad, (lat, lon) in ISTASYON_GPS_KOORDINATLARI.items()
        }

        koordinatlar = {}
        for durak in self.motor.duraklar:
            if durak in ISTASYON_GPS_KOORDINATLARI:
                lat, lon = ISTASYON_GPS_KOORDINATLARI[durak]
                koordinatlar[durak] = self.gps_to_scene(lat, lon)
            else:
                norm = turkce_kucuk_harf(durak)
                if norm in gps_norm:
                    koordinatlar[durak] = gps_norm[norm]

        for _ in range(3):
            for _, zincirler in self.hat_zincirleri.items():
                for duraklar in zincirler:
                    bilinen = [i for i, d in enumerate(duraklar) if d in koordinatlar]
                    if len(bilinen) < 2:
                        continue
                    for k in range(len(bilinen) - 1):
                        i1, i2 = bilinen[k], bilinen[k + 1]
                        if i2 - i1 <= 1:
                            continue
                        x1, y1 = koordinatlar[duraklar[i1]]
                        x2, y2 = koordinatlar[duraklar[i2]]
                        adim = i2 - i1
                        for idx in range(i1 + 1, i2):
                            if duraklar[idx] not in koordinatlar:
                                t = (idx - i1) / adim
                                koordinatlar[duraklar[idx]] = (
                                    x1 + (x2 - x1) * t,
                                    y1 + (y2 - y1) * t
                                )

        return koordinatlar

    def _kenar_seritlerini_hesapla(self):
        kenar_hatlari = {}
        for d1, komsular in self.motor.graf.items():
            for k in komsular:
                cift = tuple(sorted([d1, k["hedef"]]))
                kenar_hatlari.setdefault(cift, set()).add(k["hat"])

        serit_haritasi = {}
        for cift, hat_kumesi in kenar_hatlari.items():
            sirali = sorted(hat_kumesi)
            toplam = len(sirali)
            for idx, hat in enumerate(sirali):
                serit_haritasi[(cift, hat)] = idx - (toplam - 1) / 2.0
        return serit_haritasi

    def _kanonik_kenar_ofseti(self, d1, d2, hat):
        cift = tuple(sorted([d1, d2]))
        serit_indeks = self.kenar_serit_haritasi.get((cift, hat), 0.0)
        if abs(serit_indeks) < 1e-6:
            return 0.0, 0.0

        u, v = cift
        x1, y1 = self.durak_koordinatlari[u]
        x2, y2 = self.durak_koordinatlari[v]
        dx, dy = x2 - x1, y2 - y1
        uzunluk = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / uzunluk, dx / uzunluk
        kayma = serit_indeks * self.SERIT_ARALIGI
        return nx * kayma, ny * kayma

    def _zincir_kaydirilmis_noktalari(self, durak_listesi, hat):
        gecerli = [d for d in durak_listesi if d in self.durak_koordinatlari]
        if len(gecerli) < 2:
            return []

        noktalar = []
        n = len(gecerli)
        for i, d in enumerate(gecerli):
            bx, by = self.durak_koordinatlari[d]
            ox_toplam, oy_toplam, sayac = 0.0, 0.0, 0

            if i > 0:
                ox, oy = self._kanonik_kenar_ofseti(gecerli[i - 1], d, hat)
                ox_toplam += ox
                oy_toplam += oy
                sayac += 1
            if i < n - 1:
                ox, oy = self._kanonik_kenar_ofseti(d, gecerli[i + 1], hat)
                ox_toplam += ox
                oy_toplam += oy
                sayac += 1

            if sayac > 0:
                bx += ox_toplam / sayac
                by += oy_toplam / sayac
            noktalar.append((bx, by))
        return noktalar

    @staticmethod
    def _kavisli_yol_olustur(noktalar, gerilim=0.38):
        yol = QPainterPath()
        if not noktalar:
            return yol
        yol.moveTo(QPointF(*noktalar[0]))
        n = len(noktalar)
        if n == 2:
            yol.lineTo(QPointF(*noktalar[1]))
            return yol

        for i in range(n - 1):
            p0 = noktalar[i - 1] if i > 0 else noktalar[i]
            p1 = noktalar[i]
            p2 = noktalar[i + 1]
            p3 = noktalar[i + 2] if i + 2 < n else noktalar[i + 1]

            seg_len = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
            if seg_len < 1e-3:
                continue

            d1x = (p2[0] - p0[0]) * (gerilim / 2.0)
            d1y = (p2[1] - p0[1]) * (gerilim / 2.0)
            d2x = (p3[0] - p1[0]) * (gerilim / 2.0)
            d2y = (p3[1] - p1[1]) * (gerilim / 2.0)

            max_kol = seg_len * 0.36
            len1 = math.hypot(d1x, d1y)
            if len1 > max_kol:
                d1x *= max_kol / len1
                d1y *= max_kol / len1
            len2 = math.hypot(d2x, d2y)
            if len2 > max_kol:
                d2x *= max_kol / len2
                d2y *= max_kol / len2

            c1 = QPointF(p1[0] + d1x, p1[1] + d1y)
            c2 = QPointF(p2[0] - d2x, p2[1] - d2y)
            yol.cubicTo(c1, c2, QPointF(*p2))

        return yol

    def _arka_plan_cografyasi_ciz(self):
        kara_fircasi = QBrush(QColor(self._palet["land_fill"]))
        kiyi_kalemi = QPen(QColor(self._palet["coast_pen"]), 2.0)

        for gps_listesi in (AVRUPA_KARA_GPS, ANADOLU_KARA_GPS):
            poly = QPolygonF([QPointF(*self.gps_to_scene(lat, lon)) for lat, lon in gps_listesi])
            item = self.scene.addPolygon(poly, kiyi_kalemi, kara_fircasi)
            item.setZValue(-8)

        for ada_gps in ADALAR_GPS:
            poly = QPolygonF([QPointF(*self.gps_to_scene(lat, lon)) for lat, lon in ada_gps])
            item = self.scene.addPolygon(poly, kiyi_kalemi, kara_fircasi)
            item.setZValue(-8)

        kopru_kalem = QPen(QColor(self._palet["bridge_pen"]), 2.0, Qt.PenStyle.DotLine)
        for (lat1, lon1), (lat2, lon2) in BOGAZ_KOPRULERI_GPS:
            x1, y1 = self.gps_to_scene(lat1, lon1)
            x2, y2 = self.gps_to_scene(lat2, lon2)
            line = self.scene.addLine(x1, y1, x2, y2, kopru_kalem)
            line.setZValue(-3)

    def _aday_konumlari_uret(self, indeks, rota_noktalari, ozel_durak):
        x, y = rota_noktalari[indeks]
        n = len(rota_noktalari)

        onceki = rota_noktalari[indeks - 1] if indeks > 0 else rota_noktalari[indeks]
        sonraki = rota_noktalari[indeks + 1] if indeks < n - 1 else rota_noktalari[indeks]

        dx = sonraki[0] - onceki[0]
        dy = sonraki[1] - onceki[1]
        uzunluk = math.hypot(dx, dy) or 1.0
        uy = abs(dy / uzunluk)

        if uy >= 0.58:
            temel = [
                (-12, 0, "sol", 0.0),
                (12, 0, "sag", 0.0),
                (-10, 10, "sol", -35.0),
                (10, -10, "sag", -35.0),
                (-10, -10, "sol", 35.0),
                (10, 10, "sag", 35.0),
            ]
        else:
            temel = [
                (-8, 9, "sol", -35.0),
                (8, -9, "sag", -35.0),
                (-12, 0, "sol", 0.0),
                (12, 0, "sag", 0.0),
                (-8, -11, "sol", 35.0),
                (8, 11, "sag", 35.0),
            ]

        adaylar = []
        for carpan in (1.0, 1.55, 2.15, 2.75):
            for ox, oy, hiza, aci in temel:
                adaylar.append((x + ox * carpan, y + oy * carpan, hiza, aci))

        return adaylar

    def _kapali_durak_grubu_olustur(self, x, y, yaricap, hat_listesi, kapali_hatlar, rota_var=False):
        grup = QGraphicsItemGroup()
        r = max(yaricap + 1.2, 4.8)
        alpha_carpan = 0.42 if rota_var else 1.0
        merkez_renk = QColor(self._palet["map_bg"])

        dis_r = r + 3.4
        dis_rect = QRectF(x - dis_r, y - dis_r, 2 * dis_r, 2 * dis_r)
        uyari_renk = QColor(225, 29, 72, int(190 * alpha_carpan))
        uyari_kalem = QPen(uyari_renk, 1.8, Qt.PenStyle.DashLine)
        uyari_kalem.setDashPattern([3.0, 2.5])
        uyari_kalem.setCapStyle(Qt.PenCapStyle.RoundCap)

        dis_halka = QGraphicsEllipseItem(dis_rect)
        dis_halka.setPen(uyari_kalem)
        dis_halka.setBrush(QBrush(Qt.BrushStyle.NoBrush))
        grup.addToGroup(dis_halka)

        if hat_listesi:
            yay_r = r + 1.3
            yay_rect = QRectF(x - yay_r, y - yay_r, 2 * yay_r, 2 * yay_r)
            adet = len(hat_listesi)
            bosluk_aci = 18 * 16 if adet > 1 else 0
            toplam_aci = 360 * 16 - bosluk_aci * adet
            yay_span = max(24 * 16, toplam_aci // adet)

            for idx, hat in enumerate(hat_listesi):
                h_renk = QColor(HAT_RENKLERI.get(hat, "#94A3B8"))
                h_renk.setAlpha(int((95 if hat in kapali_hatlar else 220) * alpha_carpan))

                baslangic = 90 * 16 - idx * (yay_span + bosluk_aci)
                yay = QGraphicsEllipseItem(yay_rect)
                yay.setStartAngle(baslangic)
                yay.setSpanAngle(-yay_span)
                yay.setPen(QPen(h_renk, 2.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
                yay.setBrush(QBrush(Qt.BrushStyle.NoBrush))
                grup.addToGroup(yay)

        ana_hat = hat_listesi[0] if hat_listesi else None
        govde_renk = QColor(HAT_RENKLERI.get(ana_hat, "#64748B")) if ana_hat else QColor("#64748B")
        govde_renk = govde_renk.darker(145)
        govde_renk.setAlpha(int(195 * alpha_carpan))

        ic_rect = QRectF(x - r, y - r, 2 * r, 2 * r)
        govde = QGraphicsEllipseItem(ic_rect)
        merkez_stroke = QColor(merkez_renk)
        merkez_stroke.setAlpha(int(235 * alpha_carpan))
        govde.setPen(QPen(merkez_stroke, 1.2))
        govde.setBrush(QBrush(govde_renk))
        grup.addToGroup(govde)

        merkez_r = max(1.6, r * 0.36)
        merkez_rect = QRectF(x - merkez_r, y - merkez_r, 2 * merkez_r, 2 * merkez_r)
        merkez_nokta = QGraphicsEllipseItem(merkez_rect)
        merkez_nokta.setPen(QPen(Qt.PenStyle.NoPen))
        merkez_fill = QColor(merkez_renk)
        merkez_fill.setAlpha(int(245 * alpha_carpan))
        merkez_nokta.setBrush(QBrush(merkez_fill))
        grup.addToGroup(merkez_nokta)

        return grup

    def _vurgulama_stillerini_uygula(self):
        vurgulu_hat = self._vurgulanan_hat
        rota_var = bool(self._aktif_adimlar and len(self._aktif_adimlar) > 1)
        kapali_hatlar = getattr(self.motor, "kapali_hatlar", set())
        normal_fill = QColor(self._palet["station_normal_fill"])
        hub_fill = QColor(self._palet["station_hub_fill"])
        station_stroke = QColor(self._palet["station_stroke"])

        for yol_item, hat, yaya_mi, hat_kapali in self._hat_cizim_kayitlari:
            renk = QColor(HAT_RENKLERI.get(hat, "#64748B"))
            if hat_kapali:
                gri = QColor("#94A3B8")
                renk = QColor(
                    int(renk.red() * 0.45 + gri.red() * 0.55),
                    int(renk.green() * 0.45 + gri.green() * 0.55),
                    int(renk.blue() * 0.45 + gri.blue() * 0.55),
                )

            if vurgulu_hat is not None:
                if hat == vurgulu_hat:
                    renk.setAlpha(185 if hat_kapali else 255)
                    stil = Qt.PenStyle.DashLine if hat_kapali else (Qt.PenStyle.DotLine if yaya_mi else Qt.PenStyle.SolidLine)
                    kalem = QPen(renk, 4.8 if hat_kapali else 6.0, stil, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
                    z_val = 6
                else:
                    renk.setAlpha(55 if yaya_mi else (65 if hat_kapali else 88))
                    stil = Qt.PenStyle.DotLine if (yaya_mi or hat_kapali) else Qt.PenStyle.SolidLine
                    kalem = QPen(renk, 2.0 if yaya_mi else 2.6, stil, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
                    z_val = 0 if yaya_mi else 1
            elif rota_var:
                renk.setAlpha(50 if yaya_mi else (58 if hat_kapali else 72))
                stil = Qt.PenStyle.DotLine if (yaya_mi or hat_kapali) else Qt.PenStyle.SolidLine
                kalem = QPen(renk, 2.2 if yaya_mi else 3.0, stil, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
                z_val = 0 if yaya_mi else 1
            else:
                renk.setAlpha(165 if yaya_mi else (130 if hat_kapali else 235))
                stil = Qt.PenStyle.DotLine if (yaya_mi or hat_kapali) else Qt.PenStyle.SolidLine
                kalem = QPen(renk, 2.4 if yaya_mi else 3.8, stil, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
                z_val = 0 if yaya_mi else 1

            yol_item.setPen(kalem)
            yol_item.setZValue(z_val)

        for nokta, (x, y), tum_hatlar, yaricap, aktarma_merkezi in self._durak_cizim_kayitlari:
            hatta_dahil_mi = (vurgulu_hat is not None) and (vurgulu_hat in tum_hatlar)
            if vurgulu_hat is not None:
                if hatta_dahil_mi:
                    v_renk = QColor(HAT_RENKLERI.get(vurgulu_hat, "#F8FAFC"))
                    r_v = max(yaricap + 1.6, 4.8)
                    nokta.setRect(x - r_v, y - r_v, r_v * 2, r_v * 2)
                    nokta.setBrush(QBrush(hub_fill))
                    nokta.setPen(QPen(v_renk, 2.4))
                    nokta.setZValue(7)
                else:
                    nokta.setRect(x - yaricap, y - yaricap, yaricap * 2, yaricap * 2)
                    nokta.setBrush(QBrush(QColor(100, 116, 139, 95)))
                    nokta.setPen(QPen(Qt.PenStyle.NoPen))
                    nokta.setZValue(2)
            elif rota_var:
                nokta.setRect(x - yaricap, y - yaricap, yaricap * 2, yaricap * 2)
                nokta.setBrush(QBrush(QColor(100, 116, 139, 80)))
                nokta.setPen(QPen(Qt.PenStyle.NoPen))
                nokta.setZValue(2)
            else:
                nokta.setRect(x - yaricap, y - yaricap, yaricap * 2, yaricap * 2)
                nokta.setBrush(QBrush(hub_fill if aktarma_merkezi else normal_fill))
                nokta.setPen(QPen(station_stroke, 1.2))
                nokta.setZValue(2)

    def haritayi_ciz(self, aktif_adimlar=None):
        self._aktif_adimlar = aktif_adimlar
        for item in list(self.scene.items()):
            if not isinstance(item, QGraphicsPixmapItem):
                self.scene.removeItem(item)

        self._arka_plan_cografyasi_ciz()

        rota_var = bool(aktif_adimlar and len(aktif_adimlar) > 1)
        aktif_duraklar = []
        aktarma_duraklari = set()

        self._hat_cizim_kayitlari.clear()
        self._durak_cizim_kayitlari.clear()

        if rota_var:
            aktif_duraklar = [adim[0] for adim in aktif_adimlar]
            for i in range(1, len(aktif_adimlar) - 1):
                if aktif_adimlar[i][1] != aktif_adimlar[i + 1][1]:
                    aktarma_duraklari.add(aktif_adimlar[i][0])

        kapali_hatlar = getattr(self.motor, "kapali_hatlar", set())
        if hasattr(self, "legend"):
            self.legend.kapali_hatlari_guncelle(kapali_hatlar)

        vurgulu_hat = self._vurgulanan_hat
        normal_fill = QColor(self._palet["station_normal_fill"])
        hub_fill = QColor(self._palet["station_hub_fill"])
        station_stroke = QColor(self._palet["station_stroke"])
        halo_renk = self._palet["halo_color"]

        for hat, zincirler in self.hat_zincirleri.items():
            renk = QColor(HAT_RENKLERI.get(hat, "#64748B"))
            hat_kapali = hat in kapali_hatlar
            yaya_mi = (hat == "Yaya Aktarma")

            if hat_kapali:
                gri = QColor("#94A3B8")
                renk = QColor(
                    int(renk.red() * 0.45 + gri.red() * 0.55),
                    int(renk.green() * 0.45 + gri.green() * 0.55),
                    int(renk.blue() * 0.45 + gri.blue() * 0.55),
                )

            if vurgulu_hat is not None:
                secili_hat_mi = (hat == vurgulu_hat)
                if secili_hat_mi:
                    renk.setAlpha(185 if hat_kapali else 255)
                    stil = Qt.PenStyle.DashLine if hat_kapali else (Qt.PenStyle.DotLine if yaya_mi else Qt.PenStyle.SolidLine)
                    kalem = QPen(renk, 4.8 if hat_kapali else 6.0, stil, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
                else:
                    renk.setAlpha(55 if yaya_mi else (65 if hat_kapali else 88))
                    stil = Qt.PenStyle.DotLine if (yaya_mi or hat_kapali) else Qt.PenStyle.SolidLine
                    kalem = QPen(renk, 2.0 if yaya_mi else 2.6, stil, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
            elif rota_var:
                renk.setAlpha(50 if yaya_mi else (58 if hat_kapali else 72))
                stil = Qt.PenStyle.DotLine if (yaya_mi or hat_kapali) else Qt.PenStyle.SolidLine
                kalem = QPen(renk, 2.2 if yaya_mi else 3.0, stil, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
            else:
                renk.setAlpha(165 if yaya_mi else (130 if hat_kapali else 235))
                stil = Qt.PenStyle.DotLine if (yaya_mi or hat_kapali) else Qt.PenStyle.SolidLine
                kalem = QPen(renk, 2.4 if yaya_mi else 3.8, stil, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)

            for zincir in zincirler:
                noktalar = self._zincir_kaydirilmis_noktalari(zincir, hat)
                if len(noktalar) < 2:
                    continue
                kavisli_yol = self._kavisli_yol_olustur(noktalar)
                yol_item = self.scene.addPath(kavisli_yol, kalem)
                z_degeri = 6 if (vurgulu_hat == hat) else (0 if yaya_mi else 1)
                yol_item.setZValue(z_degeri)
                self._hat_cizim_kayitlari.append((yol_item, hat, yaya_mi, hat_kapali))

        kapali_duraklar = getattr(self.motor, "kapali_duraklar", set())

        for durak, (x, y) in self.durak_koordinatlari.items():
            if durak not in self.motor.duraklar:
                continue
            tum_hatlar_durak = self.motor.duraklar[durak]
            hatlar = [h for h in tum_hatlar_durak if h != "Yaya Aktarma"]
            aktarma_merkezi = len(hatlar) > 1 or ("Yaya Aktarma" in tum_hatlar_durak)
            yaricap = 4.2 if aktarma_merkezi else 2.7
            hatta_dahil_mi = (vurgulu_hat is not None) and (vurgulu_hat in tum_hatlar_durak)

            if durak in kapali_duraklar:
                kapali_item = self._kapali_durak_grubu_olustur(
                    x, y, yaricap, hatlar or tum_hatlar_durak, kapali_hatlar, rota_var=rota_var
                )
                kapali_item.setToolTip(f"{durak} [KAPALI] ({', '.join(hatlar)})")
                kapali_item.setZValue(7 if hatta_dahil_mi else 4)
                self.scene.addItem(kapali_item)
                continue

            if vurgulu_hat is not None:
                if hatta_dahil_mi:
                    v_renk = QColor(HAT_RENKLERI.get(vurgulu_hat, "#F8FAFC"))
                    r_v = max(yaricap + 1.6, 4.8)
                    firca = QBrush(hub_fill)
                    kalem = QPen(v_renk, 2.4)
                    z_katman = 7
                else:
                    r_v = yaricap
                    firca = QBrush(QColor(100, 116, 139, 95))
                    kalem = QPen(Qt.PenStyle.NoPen)
                    z_katman = 2
                nokta = self.scene.addEllipse(x - r_v, y - r_v, r_v * 2, r_v * 2, kalem, firca)
            elif rota_var:
                firca = QBrush(QColor(100, 116, 139, 80))
                kalem = QPen(Qt.PenStyle.NoPen)
                z_katman = 2
                nokta = self.scene.addEllipse(x - yaricap, y - yaricap, yaricap * 2, yaricap * 2, kalem, firca)
            else:
                firca = QBrush(hub_fill if aktarma_merkezi else normal_fill)
                kalem = QPen(station_stroke, 1.2)
                z_katman = 2
                nokta = self.scene.addEllipse(x - yaricap, y - yaricap, yaricap * 2, yaricap * 2, kalem, firca)

            nokta.setToolTip(f"{durak} ({', '.join(hatlar)})")
            nokta.setZValue(z_katman)
            self._durak_cizim_kayitlari.append((nokta, (x, y), tum_hatlar_durak, yaricap, aktarma_merkezi))

        if rota_var:
            rota_bacaklari = []
            mevcut_hat = aktif_adimlar[1][1]
            mevcut_duraklar = [aktif_adimlar[0][0], aktif_adimlar[1][0]]

            for i in range(2, len(aktif_adimlar)):
                durak, hat = aktif_adimlar[i][0], aktif_adimlar[i][1]
                if hat == mevcut_hat:
                    mevcut_duraklar.append(durak)
                else:
                    rota_bacaklari.append((mevcut_hat, mevcut_duraklar))
                    mevcut_hat = hat
                    mevcut_duraklar = [aktif_adimlar[i - 1][0], durak]
            rota_bacaklari.append((mevcut_hat, mevcut_duraklar))

            for hat, bacak_duraklari in rota_bacaklari:
                noktalar = self._zincir_kaydirilmis_noktalari(bacak_duraklari, hat)
                if len(noktalar) < 2:
                    continue
                kavisli_yol = self._kavisli_yol_olustur(noktalar)

                renk = QColor(HAT_RENKLERI.get(hat, "#38BDF8"))
                hale_renk = QColor(renk)
                hale_renk.setAlpha(95)
                stil = Qt.PenStyle.DotLine if hat == "Yaya Aktarma" else Qt.PenStyle.SolidLine

                hale = self.scene.addPath(
                    kavisli_yol,
                    QPen(hale_renk, 14.0, stil, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
                )
                hale.setZValue(7)

                ana_cizgi = self.scene.addPath(
                    kavisli_yol,
                    QPen(renk, 6.8, stil, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
                )
                ana_cizgi.setZValue(8)

            gecerli_rota_duraklari = [d for d in aktif_duraklar if d in self.durak_koordinatlari]
            if gecerli_rota_duraklari:
                rota_noktalari = [self.durak_koordinatlari[d] for d in gecerli_rota_duraklari]
                baslangic_duragi = gecerli_rota_duraklari[0]
                varis_duragi = gecerli_rota_duraklari[-1]

                secili_gun = getattr(self, "_secili_gun", "Pazartesi")
                secili_saat = getattr(self, "_secili_saat", 8)
                yogunluk_verisi = getattr(self, "_yogunluk_verisi", None)
                yogunluk_renk_aktif = getattr(self, "_yogunluk_renk_aktif", True)

                nokta_poligonlari = []
                for idx, durak in enumerate(gecerli_rota_duraklari):
                    x, y = rota_noktalari[idx]
                    skor = yogunluk_verisi.yogunluk_getir(durak, secili_gun, secili_saat) if yogunluk_verisi else 50
                    dolgu_hex, kenar_hex, seviye = yogunluk_renk_ve_seviye(skor)

                    ipucu_metni = (
                        f"{durak}\n"
                        f"Gün / Saat: {secili_gun} — {secili_saat:02d}:00\n"
                        f"Yoğunluk: %{skor} ({seviye})"
                    )

                    if durak == baslangic_duragi:
                        r = 7.0
                        firca = QBrush(QColor("#10B981"))
                        kalem = QPen(QColor(kenar_hex) if yogunluk_renk_aktif else hub_fill, 2.4)
                    elif durak == varis_duragi:
                        r = 7.0
                        firca = QBrush(QColor("#F43F5E"))
                        kalem = QPen(QColor(kenar_hex) if yogunluk_renk_aktif else hub_fill, 2.4)
                    elif durak in aktarma_duraklari:
                        r = 6.5
                        firca = QBrush(QColor(dolgu_hex) if yogunluk_renk_aktif else hub_fill)
                        kalem = QPen(QColor(kenar_hex) if yogunluk_renk_aktif else QColor("#F59E0B"), 2.8)
                    else:
                        r = 4.4
                        if yogunluk_renk_aktif:
                            firca = QBrush(QColor(dolgu_hex))
                            kalem = QPen(QColor(kenar_hex), 1.6)
                        else:
                            firca = QBrush(hub_fill)
                            kalem = QPen(station_stroke, 1.0)

                    nokta = self.scene.addEllipse(x - r, y - r, r * 2, r * 2, kalem, firca)
                    nokta.setToolTip(ipucu_metni)
                    nokta.setZValue(10)
                    nokta_poligonlari.append(
                        (idx, QPolygonF(QRectF(x - r - 2, y - r - 2, (r + 2) * 2, (r + 2) * 2)))
                    )

                oncelikli_indeksler = [
                    i for i, d in enumerate(gecerli_rota_duraklari)
                    if d in (baslangic_duragi, varis_duragi) or d in aktarma_duraklari
                ]
                ara_indeksler = [
                    i for i in range(len(gecerli_rota_duraklari))
                    if i not in oncelikli_indeksler
                ]

                yerlesen_etiket_poligonlari = []
                islenen_duraklar = set()
                tum_isimler_acik = getattr(self, "_tum_durak_isimleri_goster", True)

                for idx in oncelikli_indeksler + ara_indeksler:
                    durak = gecerli_rota_duraklari[idx]
                    if durak in islenen_duraklar:
                        continue

                    ozel_durak = durak in (baslangic_duragi, varis_duragi) or durak in aktarma_duraklari
                    if not ozel_durak and not tum_isimler_acik:
                        continue

                    islenen_duraklar.add(durak)

                    if durak == baslangic_duragi:
                        metin_renk = self._palet["label_start"]
                        font = QFont("Segoe UI", 11, QFont.Weight.Bold)
                    elif durak == varis_duragi:
                        metin_renk = self._palet["label_end"]
                        font = QFont("Segoe UI", 11, QFont.Weight.Bold)
                    elif durak in aktarma_duraklari:
                        metin_renk = self._palet["label_transfer"]
                        font = QFont("Segoe UI", 10, QFont.Weight.Bold)
                    else:
                        metin_renk = self._palet["label_normal"]
                        font = QFont("Segoe UI", 8, QFont.Weight.Normal)

                    gorunen_etiket = durak.split(" (")[0]
                    aday_konumlar = self._aday_konumlari_uret(idx, rota_noktalari, ozel_durak)

                    secilen_etiket = None
                    secilen_konum = None
                    secilen_poligon = None

                    en_iyi_aday = None
                    en_dusuk_ceza = float("inf")

                    for lx, ly, hiza, aci in aday_konumlar:
                        deneme = DurakMetinItem(
                            gorunen_etiket, font, metin_renk, hiza=hiza, aci=aci, halo_renk=halo_renk
                        )
                        poly = deneme.sahne_poligonu(lx, ly)

                        nokta_cakisma_sayisi = sum(
                            1 for n_idx, n_poly in nokta_poligonlari
                            if n_idx != idx and poly.intersects(n_poly)
                        )
                        etiket_cakisma_sayisi = sum(
                            1 for m_poly in yerlesen_etiket_poligonlari
                            if poly.intersects(m_poly)
                        )

                        if nokta_cakisma_sayisi == 0 and etiket_cakisma_sayisi == 0:
                            secilen_etiket = deneme
                            secilen_konum = (lx, ly)
                            secilen_poligon = poly
                            break

                        ceza = etiket_cakisma_sayisi * 10 + nokta_cakisma_sayisi * 5
                        if ceza < en_dusuk_ceza:
                            en_dusuk_ceza = ceza
                            en_iyi_aday = (deneme, (lx, ly), poly)

                    if secilen_etiket is None and en_iyi_aday is not None:
                        secilen_etiket, secilen_konum, secilen_poligon = en_iyi_aday

                    if secilen_etiket is not None:
                        yerlesen_etiket_poligonlari.append(secilen_poligon)
                        secilen_etiket.setPos(*secilen_konum)
                        secilen_etiket.setZValue(12 if ozel_durak else 11)
                        self.scene.addItem(secilen_etiket)

    def yogunluk_gorunumunu_guncelle(self, gun, saat, yogunluk_verisi=None, renk_aktif=True):
        self._secili_gun = gun
        self._secili_saat = int(saat)
        if yogunluk_verisi is not None:
            self._yogunluk_verisi = yogunluk_verisi
        self._yogunluk_renk_aktif = renk_aktif

        if hasattr(self, "haritayi_ciz"):
            self.haritayi_ciz(getattr(self, "_aktif_adimlar", None))


# ==========================================
# 8. HAFİF ROTA ADIM ÇİZİCİ (ÇİFT RENK AKTARMA ROZETLİ)
# ==========================================
class RotaAdimDelegate(QStyledItemDelegate):
    def __init__(self, parent=None, palet=None):
        super().__init__(parent)
        self._palet = palet or TEMA_PALETLERI["koyu"]

    def tema_uygula(self, palet):
        self._palet = palet

    def sizeHint(self, option, index):
        return QSize(0, 52)

    def paint(self, painter, option, index):
        veri = index.data(Qt.ItemDataRole.UserRole)
        if not veri:
            return

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        rect = option.rect
        tip = veri["tip"]
        palet = self._palet

        if tip == "aktarma":
            painter.fillRect(rect, QColor(245, 158, 11, 24))

        daire_rect = QRectF(rect.left() + 10, rect.top() + 14, 24, 24)
        if tip == "baslangic":
            bg_renk, fg_renk = QColor("#10B981"), QColor("#052E16")
        elif tip == "varis":
            bg_renk, fg_renk = QColor("#F43F5E"), QColor("#FFFFFF")
        elif tip == "aktarma":
            bg_renk, fg_renk = QColor("#F59E0B"), QColor("#1C1917")
        else:
            bg_renk = QColor(palet["hover_bg"])
            fg_renk = QColor(palet["text_secondary"])

        kapali_mi = bool(veri.get("kapali", False))

        if kapali_mi:
            painter.fillRect(rect, QColor(225, 29, 72, 22))
        elif tip == "aktarma":
            painter.fillRect(rect, QColor(245, 158, 11, 24))

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(bg_renk)
        painter.drawEllipse(daire_rect)

        font_no = QFont("Segoe UI", 9, QFont.Weight.Bold)
        painter.setFont(font_no)
        painter.setPen(fg_renk)
        painter.drawText(daire_rect, Qt.AlignmentFlag.AlignCenter, str(veri["adim_no"]))

        sure_metni = veri["sure_metni"]
        font_sure = QFont("Segoe UI", 9, QFont.Weight.DemiBold)
        painter.setFont(font_sure)
        painter.setPen(QColor(palet["text_secondary"]))
        sure_genislik = QFontMetrics(font_sure).horizontalAdvance(sure_metni) + 8
        sure_rect = QRectF(rect.right() - sure_genislik - 8, rect.top() + 8, sure_genislik, 20)
        painter.drawText(sure_rect, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, sure_metni)

        sol_x = rect.left() + 44
        max_orta_genislik = max(80, rect.width() - 56 - sure_genislik)

        hat = veri["hat"]
        sonraki_hat = veri.get("sonraki_hat")
        aktarma_mi = (tip == "aktarma" and bool(sonraki_hat))
        hat_goster = bool(hat and hat != "Başlangıç")
        hat_etiket = f"{hat} → {sonraki_hat}" if aktarma_mi else hat

        font_hat = QFont("Segoe UI", 8, QFont.Weight.Bold)
        fm_hat = QFontMetrics(font_hat)
        hat_w = (fm_hat.horizontalAdvance(hat_etiket) + 14) if hat_goster else 0

        kapali_etiket = "KAPALI"
        font_kapali = QFont("Segoe UI", 8, QFont.Weight.Bold)
        fm_kapali = QFontMetrics(font_kapali)
        kapali_w = (fm_kapali.horizontalAdvance(kapali_etiket) + 12) if kapali_mi else 0

        ayrilan_rozet_w = hat_w + (10 if hat_goster else 0) + kapali_w + (8 if kapali_mi else 0)
        max_durak_w = max(60, int(max_orta_genislik - ayrilan_rozet_w))
        font_durak = QFont("Segoe UI", 10, QFont.Weight.Bold)
        fm_durak = QFontMetrics(font_durak)
        durak_adi = fm_durak.elidedText(veri["durak"], Qt.TextElideMode.ElideRight, max_durak_w)
        durak_w = fm_durak.horizontalAdvance(durak_adi)

        painter.setFont(font_durak)
        painter.setPen(QColor("#BE123C" if (kapali_mi and palet["name"] == "acik") else ("#FB7185" if kapali_mi else palet["text_primary"])))
        painter.drawText(
            QRectF(sol_x, rect.top() + 7, durak_w + 4, 20),
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            durak_adi
        )

        mevcut_x = sol_x + durak_w + 8

        if kapali_mi and mevcut_x + kapali_w <= sure_rect.left() - 4:
            k_rect = QRectF(mevcut_x, rect.top() + 9, kapali_w, 16)
            painter.setPen(QPen(QColor("#E11D48"), 1.0))
            painter.setBrush(QColor("#E11D48"))
            painter.drawRoundedRect(k_rect, 4, 4)
            painter.setFont(font_kapali)
            painter.setPen(QColor("#FFFFFF"))
            painter.drawText(k_rect, Qt.AlignmentFlag.AlignCenter, kapali_etiket)
            mevcut_x += kapali_w + 6

        if hat_goster:
            pill_x = mevcut_x
            if pill_x + hat_w <= sure_rect.left() - 4:
                pill_rect = QRectF(pill_x, rect.top() + 9, hat_w, 16)
                painter.setPen(Qt.PenStyle.NoPen)

                if aktarma_mi:
                    renk1 = QColor(HAT_RENKLERI.get(hat, "#475569"))
                    renk2 = QColor(HAT_RENKLERI.get(sonraki_hat, "#475569"))
                    grad = QLinearGradient(pill_rect.left(), pill_rect.top(), pill_rect.right(), pill_rect.top())
                    grad.setColorAt(0.0, renk1)
                    grad.setColorAt(0.46, renk1)
                    grad.setColorAt(0.54, renk2)
                    grad.setColorAt(1.0, renk2)
                    painter.setBrush(grad)
                else:
                    painter.setBrush(QColor(HAT_RENKLERI.get(hat, "#475569")))

                painter.drawRoundedRect(pill_rect, 4, 4)

                painter.setFont(font_hat)
                painter.setPen(QColor("#FFFFFF"))
                painter.drawText(pill_rect, Qt.AlignmentFlag.AlignCenter, hat_etiket)

        font_durum = QFont("Segoe UI", 8, QFont.Weight.DemiBold if (tip == "aktarma" or kapali_mi) else QFont.Weight.Normal)
        painter.setFont(font_durum)
        if kapali_mi:
            painter.setPen(QColor("#BE123C" if palet["name"] == "acik" else "#FB7185"))
        elif tip == "aktarma":
            painter.setPen(QColor("#D97706" if palet["name"] == "acik" else "#FBBF24"))
        elif tip == "baslangic":
            painter.setPen(QColor("#047857" if palet["name"] == "acik" else "#34D399"))
        elif tip == "varis":
            painter.setPen(QColor("#BE123C" if palet["name"] == "acik" else "#FB7185"))
        else:
            painter.setPen(QColor(palet["text_muted"]))

        durum_metni = QFontMetrics(font_durum).elidedText(
            veri["durum_metni"], Qt.TextElideMode.ElideRight, int(max_orta_genislik)
        )
        painter.drawText(
            QRectF(sol_x, rect.top() + 27, max_orta_genislik, 18),
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            durum_metni
        )

        painter.restore()


# ==========================================
# 9. ANA PENCERE (PYQT6)
# ==========================================
class RotaPlanlayiciPenceresi(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("İstanbul Kent İçi Rota ve Hat Planlayıcı")
        self.resize(1360, 810)

        self._aktif_tema = "koyu"
        self._palet = TEMA_PALETLERI[self._aktif_tema]

        self.motor = RotaMotoru("istanbul_ulasim.json")
        self.analiz = DurakAnalizYoneticisi("istanbul_ulasim.json")
        self.gecmis = AramaGecmisiYoneticisi()

        yogunluk_dosyasi = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "durak_yogunluk_1hafta.json"
        )
        self.yogunluk_verisi = YogunlukVerisi(yogunluk_dosyasi)

        self.trie = DurakTrie()
        for durak_adi, hatlar in self.motor.duraklar.items():
            self.trie.insert(durak_adi, hatlar)

        self._arayuzu_kur()
        self._menuleri_doldur()
        self._tablo_guncelle(self.analiz.alfabetik_duraklar)
        self._tema_uygula(self._aktif_tema)
        self._gun_saat_degisti()

    def _arayuzu_kur(self):
        merkez = QWidget()
        self.setCentralWidget(merkez)
        ana_duzen = QHBoxLayout(merkez)
        ana_duzen.setContentsMargins(10, 10, 10, 10)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        ana_duzen.addWidget(splitter)

        self.harita_view = IstanbulHaritaView(self.motor)
        splitter.addWidget(self.harita_view)

        sag_panel = QWidget()
        sag_panel.setMinimumWidth(450)
        sag_panel.setMaximumWidth(530)
        sag_duzen = QVBoxLayout(sag_panel)
        sag_duzen.setContentsMargins(6, 0, 0, 0)
        sag_duzen.setSpacing(8)

        ust_baslik_satir = QHBoxLayout()
        self.lbl_ana_baslik = QLabel("İstanbul Ulaşım Rota Planlayıcı")
        self.lbl_ana_baslik.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        ust_baslik_satir.addWidget(self.lbl_ana_baslik)
        ust_baslik_satir.addStretch()

        self.btn_tema = QPushButton("☀️ Açık Mod")
        self.btn_tema.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_tema.clicked.connect(self._tema_degistir)
        ust_baslik_satir.addWidget(self.btn_tema)
        sag_duzen.addLayout(ust_baslik_satir)

        self.sekmeler = QTabWidget()
        sag_duzen.addWidget(self.sekmeler)

        self.sekmeler.addTab(self._rota_sekmesi_olustur(), "Rota Planla")
        self.sekmeler.addTab(self._kisitlama_sekmesi_olustur(), "Hat / Durak Kapat")
        self.sekmeler.addTab(self._analiz_sekmesi_olustur(), "Durak Analizi")

        splitter.addWidget(sag_panel)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes([890, 470])

    def _tema_degistir(self):
        yeni_tema = "acik" if self._aktif_tema == "koyu" else "koyu"
        self._tema_uygula(yeni_tema)

    def _tema_uygula(self, tema_adi):
        self._aktif_tema = tema_adi
        palet = TEMA_PALETLERI[tema_adi]
        self._palet = palet

        self.setStyleSheet(tema_qss_olustur(palet))
        self.lbl_ana_baslik.setStyleSheet(f"color: {palet['text_primary']}; padding: 2px 4px;")
        self.btn_tema.setText("🌙 Koyu Mod" if tema_adi == "acik" else "☀️ Açık Mod")

        self.baslangic_input.tema_uygula(palet)
        self.varis_input.tema_uygula(palet)
        self.rota_delegate.tema_uygula(palet)
        self.rota_listesi.viewport().update()

        if hasattr(self, "lbl_kisit_aciklama"):
            self.lbl_kisit_aciklama.setStyleSheet(
                f"color: {palet['text_secondary']}; font-size: 12px; padding: 4px;"
            )
        if hasattr(self, "binary_sonuc_etiketi"):
            self.binary_sonuc_etiketi.setStyleSheet(
                f"padding: 8px; background-color: {palet['card_bg']}; "
                f"border: 1px solid {palet['border']}; border-radius: 6px; color: {palet['text_primary']};"
            )

        self.harita_view.tema_uygula(palet)

    def _rota_sekmesi_olustur(self):
        sekme = QWidget()
        duzen = QVBoxLayout(sekme)
        duzen.setSpacing(10)

        secim_grubu = QGroupBox("Güzergah Seçimi (Trie Otomatik Tamamlama)")
        form = QVBoxLayout(secim_grubu)
        form.setSpacing(8)

        form.addWidget(QLabel("Başlangıç Durağı:"))
        self.baslangic_input = TrieAramaKutusu(self.trie, "Örn: Taksim, Yenikapı, Kadıköy...")
        self.baslangic_input.onay_istendi.connect(lambda: self._rota_hesapla(True))
        form.addWidget(self.baslangic_input)

        swap_satir = QHBoxLayout()
        swap_satir.addStretch()
        btn_swap = QPushButton("⇅ Durakları Değiştir")
        btn_swap.setStyleSheet("font-size: 11px; padding: 3px 10px;")
        btn_swap.clicked.connect(self._duraklari_degistir)
        swap_satir.addWidget(btn_swap)
        form.addLayout(swap_satir)

        form.addWidget(QLabel("Varış Durağı:"))
        self.varis_input = TrieAramaKutusu(self.trie, "Örn: Söğütlüçeşme, Hacıosman...")
        self.varis_input.onay_istendi.connect(lambda: self._rota_hesapla(True))
        form.addWidget(self.varis_input)

        zaman_satir = QHBoxLayout()
        zaman_satir.addWidget(QLabel("Gün:"))
        self.combo_gun = QComboBox()
        self.combo_gun.addItems(GUNLER)
        zaman_satir.addWidget(self.combo_gun, 1)

        zaman_satir.addWidget(QLabel("Saat:"))
        self.combo_saat = QComboBox()
        self.combo_saat.addItems([f"{s:02d}:00" for s in range(24)])
        self.combo_saat.setCurrentIndex(8)
        zaman_satir.addWidget(self.combo_saat, 1)
        form.addLayout(zaman_satir)

        self.combo_gun.currentIndexChanged.connect(lambda _: self._gun_saat_degisti())
        self.combo_saat.currentIndexChanged.connect(lambda _: self._gun_saat_degisti())

        algo_satir = QHBoxLayout()
        self.algoritma_grubu = QButtonGroup(self)
        self.rb_dijkstra = QRadioButton("En Kısa Süre (Dijkstra)")
        self.rb_bfs = QRadioButton("En Az Aktarma (BFS)")
        self.rb_dijkstra.setChecked(True)
        self.algoritma_grubu.addButton(self.rb_dijkstra)
        self.algoritma_grubu.addButton(self.rb_bfs)
        algo_satir.addWidget(self.rb_dijkstra)
        algo_satir.addWidget(self.rb_bfs)
        form.addLayout(algo_satir)

        aksiyon_satir = QHBoxLayout()
        btn_hesapla = QPushButton("Rotayı Hesapla")
        btn_hesapla.setObjectName("PrimaryBtn")
        btn_hesapla.setMinimumHeight(36)
        btn_hesapla.clicked.connect(lambda: self._rota_hesapla(True))

        btn_temizle = QPushButton("Haritayı Sıfırla")
        btn_temizle.setMinimumHeight(36)
        btn_temizle.clicked.connect(self._haritayi_temizle)

        aksiyon_satir.addWidget(btn_hesapla, 2)
        aksiyon_satir.addWidget(btn_temizle, 1)
        form.addLayout(aksiyon_satir)

        gecmis_satir = QHBoxLayout()
        self.btn_undo = QPushButton("← Önceki Arama (Undo)")
        self.btn_redo = QPushButton("Sonraki Arama (Redo) →")
        self.btn_undo.setEnabled(False)
        self.btn_redo.setEnabled(False)
        self.btn_undo.clicked.connect(self._undo_yap)
        self.btn_redo.clicked.connect(self._redo_yap)
        gecmis_satir.addWidget(self.btn_undo)
        gecmis_satir.addWidget(self.btn_redo)
        form.addLayout(gecmis_satir)

        duzen.addWidget(secim_grubu)

        self.chk_durak_isimleri = QCheckBox("Haritada Tüm Durak İsimlerini Göster")
        self.chk_durak_isimleri.setChecked(True)
        self.chk_durak_isimleri.toggled.connect(self._durak_isimleri_degisti)
        duzen.addWidget(self.chk_durak_isimleri)

        self.chk_yogunluk_etkili = QCheckBox("Yoğunluğu Rota Hesabına Dahil Et (Dijkstra)")
        self.chk_yogunluk_etkili.setChecked(False)
        self.chk_yogunluk_etkili.toggled.connect(self._yogunluk_modu_degisti)
        duzen.addWidget(self.chk_yogunluk_etkili)

        duzen.addWidget(QLabel("Adım Adım Yolculuk Planı:"))

        self.rota_listesi = QListWidget()
        self.rota_listesi.setSelectionMode(QListWidget.SelectionMode.NoSelection)
        self.rota_listesi.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.rota_listesi.setUniformItemSizes(True)
        self.rota_delegate = RotaAdimDelegate(self.rota_listesi, self._palet)
        self.rota_listesi.setItemDelegate(self.rota_delegate)
        duzen.addWidget(self.rota_listesi, 1)

        return sekme

    def _kisitlama_sekmesi_olustur(self):
        sekme = QWidget()
        duzen = QVBoxLayout(sekme)

        self.lbl_kisit_aciklama = QLabel(
            "Bakım veya arıza durumlarını simüle etmek için hat veya durak kapatabilirsiniz. "
            "Harita üzerindeki kesik çizgiler kapalı hatları gösterir."
        )
        self.lbl_kisit_aciklama.setWordWrap(True)
        duzen.addWidget(self.lbl_kisit_aciklama)

        grup = QGroupBox("Dinamik Kenar / Düğüm Engelleme")
        g_duzen = QVBoxLayout(grup)

        g_duzen.addWidget(QLabel("Hat Seçin:"))
        hat_satir = QHBoxLayout()
        self.combo_hatlar = QComboBox()
        btn_hat_kapat = QPushButton("Hattı Kapat")
        btn_hat_kapat.setObjectName("DangerBtn")
        btn_hat_kapat.clicked.connect(self._hat_kapat_tiklandi)
        hat_satir.addWidget(self.combo_hatlar, 2)
        hat_satir.addWidget(btn_hat_kapat, 1)
        g_duzen.addLayout(hat_satir)

        g_duzen.addWidget(QLabel("Durak Seçin:"))
        durak_satir = QHBoxLayout()
        self.combo_duraklar = QComboBox()
        btn_durak_kapat = QPushButton("Durağı Kapat")
        btn_durak_kapat.setObjectName("DangerBtn")
        btn_durak_kapat.clicked.connect(self._durak_kapat_tiklandi)
        durak_satir.addWidget(self.combo_duraklar, 2)
        durak_satir.addWidget(btn_durak_kapat, 1)
        g_duzen.addLayout(durak_satir)

        g_duzen.addWidget(QLabel("Aktif Kısıtlamalar:"))
        self.engel_listesi = QListWidget()
        g_duzen.addWidget(self.engel_listesi)

        alt_satir = QHBoxLayout()
        btn_secili_ac = QPushButton("Seçili Engeli Kaldır")
        btn_tumunu_ac = QPushButton("Tümünü Aç")
        btn_secili_ac.clicked.connect(self._secili_engeli_kaldir)
        btn_tumunu_ac.clicked.connect(self._tum_engelleri_kaldir)
        alt_satir.addWidget(btn_secili_ac)
        alt_satir.addWidget(btn_tumunu_ac)
        g_duzen.addLayout(alt_satir)

        duzen.addWidget(grup)
        return sekme

    def _analiz_sekmesi_olustur(self):
        sekme = QWidget()
        duzen = QVBoxLayout(sekme)

        arama_satir = QHBoxLayout()
        self.arama_kutusu = QLineEdit()
        self.arama_kutusu.setPlaceholderText("Tam durak adı (Örn: Yenikapı)...")
        self.arama_kutusu.setClearButtonEnabled(True)
        self.arama_kutusu.returnPressed.connect(self._binary_search_calistir)
        btn_binary = QPushButton("Binary Search O(log N)")
        btn_binary.setObjectName("PrimaryBtn")
        btn_binary.clicked.connect(self._binary_search_calistir)
        arama_satir.addWidget(self.arama_kutusu, 2)
        arama_satir.addWidget(btn_binary, 1)
        duzen.addLayout(arama_satir)

        siralama_satir = QHBoxLayout()
        btn_merge = QPushButton("Alfabetik (Merge)")
        btn_quick_azalan = QPushButton("En Yoğun (Quick)")
        btn_quick_artan = QPushButton("En Sakin (Quick)")
        btn_merge.clicked.connect(lambda: self._tablo_guncelle(self.analiz.alfabetik_duraklar))
        btn_quick_azalan.clicked.connect(lambda: self._tablo_guncelle(self.analiz.yogunluga_gore_sirala(True)))
        btn_quick_artan.clicked.connect(lambda: self._tablo_guncelle(self.analiz.yogunluga_gore_sirala(False)))
        siralama_satir.addWidget(btn_merge)
        siralama_satir.addWidget(btn_quick_azalan)
        siralama_satir.addWidget(btn_quick_artan)
        duzen.addLayout(siralama_satir)

        self.binary_sonuc_etiketi = QLabel("Durak sorgulama sonucu burada görünür.")
        self.binary_sonuc_etiketi.setWordWrap(True)
        duzen.addWidget(self.binary_sonuc_etiketi)

        self.analiz_tablosu = QTableWidget(0, 3)
        self.analiz_tablosu.setHorizontalHeaderLabels(["Durak Adı", "Hatlar", "Yoğunluk"])
        self.analiz_tablosu.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.analiz_tablosu.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        duzen.addWidget(self.analiz_tablosu)

        return sekme

    def _menuleri_doldur(self):
        tum_duraklar, tum_hatlar = self.motor.menuler_icin_verileri_getir()
        self.combo_hatlar.addItems([h for h in tum_hatlar if h != "Yaya Aktarma"])
        self.combo_duraklar.addItems(tum_duraklar)

    def _secili_gun_saat(self):
        gun = self.combo_gun.currentText() if hasattr(self, "combo_gun") else "Pazartesi"
        saat = int(self.combo_saat.currentIndex()) if hasattr(self, "combo_saat") else 8
        return gun, saat

    def _gun_saat_degisti(self):
        secili_gun, secili_saat = self._secili_gun_saat()
        self.harita_view.yogunluk_gorunumunu_guncelle(
            gun=secili_gun,
            saat=secili_saat,
            yogunluk_verisi=self.yogunluk_verisi,
            renk_aktif=True,
        )
        if (
            self.harita_view.overlay.isVisible()
            and self.harita_view._aktif_adimlar
            and len(self.harita_view._aktif_adimlar) > 1
        ):
            if (
                hasattr(self, "chk_yogunluk_etkili")
                and self.chk_yogunluk_etkili.isChecked()
                and self.rb_dijkstra.isChecked()
            ):
                self._rota_hesapla(gecmise_kaydet=False)
            else:
                ort_yog = self._rota_ortalama_yogunlugu(
                    self.harita_view._aktif_adimlar, secili_gun, secili_saat
                )
                self.harita_view.overlay.yogunluk_degeri_guncelle(ort_yog)
    def _rota_ortalama_yogunlugu(self, adimlar, gun, saat):
        if not adimlar or not self.yogunluk_verisi:
            return 50
        skorlar = [self.yogunluk_verisi.yogunluk_getir(adim[0], gun, saat) for adim in adimlar]
        return int(round(sum(skorlar) / len(skorlar))) if skorlar else 50

    def _duraklari_degistir(self):
        b_text = self.baslangic_input.text()
        b_durak = self.baslangic_input.secili_durak
        v_text = self.varis_input.text()
        v_durak = self.varis_input.secili_durak

        self.baslangic_input.durak_ayarla(v_durak, v_text)
        self.varis_input.durak_ayarla(b_durak, b_text)

        if self.baslangic_input.text().strip() and self.varis_input.text().strip():
            self._rota_hesapla(True)

    def _hat_kapat_tiklandi(self):
        hat = self.combo_hatlar.currentText()
        if hat:
            self.motor.hat_kapat(hat)
            self._engel_listesini_yenile()
            self.harita_view.haritayi_ciz(aktif_adimlar=None)

    def _durak_kapat_tiklandi(self):
        durak = self.combo_duraklar.currentText()
        if durak:
            self.motor.durak_kapat(durak)
            self._engel_listesini_yenile()
            self.harita_view.haritayi_ciz(aktif_adimlar=None)

    def _secili_engeli_kaldir(self):
        secili = self.engel_listesi.currentItem()
        if not secili:
            return
        tip, ad = secili.data(Qt.ItemDataRole.UserRole)
        if tip == "HAT":
            self.motor.hat_ac(ad)
        elif tip == "DURAK":
            self.motor.durak_ac(ad)
        self._engel_listesini_yenile()
        self.harita_view.haritayi_ciz(aktif_adimlar=None)

    def _tum_engelleri_kaldir(self):
        self.motor.tum_engelleri_temizle()
        self._engel_listesini_yenile()
        self.harita_view.haritayi_ciz(aktif_adimlar=None)

    def _engel_listesini_yenile(self):
        self.engel_listesi.clear()
        for hat in sorted(self.motor.kapali_hatlar):
            item = QListWidgetItem(f"HAT KAPALI: {hat}")
            item.setData(Qt.ItemDataRole.UserRole, ("HAT", hat))
            self.engel_listesi.addItem(item)
        for durak in sorted(self.motor.kapali_duraklar):
            item = QListWidgetItem(f"DURAK KAPALI: {durak}")
            item.setData(Qt.ItemDataRole.UserRole, ("DURAK", durak))
            self.engel_listesi.addItem(item)

        toplam_engel = len(self.motor.kapali_hatlar) + len(self.motor.kapali_duraklar)
        sekme_baslik = f"Hat / Durak Kapat ({toplam_engel})" if toplam_engel > 0 else "Hat / Durak Kapat"
        self.sekmeler.setTabText(1, sekme_baslik)

    def _durak_dogrula(self, input_kutusu):
        aday = input_kutusu.secili_durak or input_kutusu.text().split("  [")[0].strip()
        if aday in self.motor.duraklar:
            return aday
        for gercek_ad in self.motor.duraklar:
            if turkce_kucuk_harf(gercek_ad) == turkce_kucuk_harf(aday):
                return gercek_ad
        return None

    def _maliyet_hesapla(self, adimlar):
        if len(adimlar) < 2:
            return 0.0

        kullanilan_hatlar = []
        for adim in adimlar[1:]:
            hat = adim[1]
            if hat == "Yaya Aktarma":
                continue
            if not kullanilan_hatlar or kullanilan_hatlar[-1] != hat:
                kullanilan_hatlar.append(hat)

        aktarma_indirimleri = [19.50, 14.50, 9.50]
        toplam_ucret = 0.0

        for indeks, hat in enumerate(kullanilan_hatlar):
            if indeks == 0:
                toplam_ucret += 35.00 if hat in ("Marmaray", "Metrobüs") else 27.00
            else:
                if hat in ("Marmaray", "Metrobüs"):
                    toplam_ucret += 24.00
                else:
                    kademe = min(indeks - 1, len(aktarma_indirimleri) - 1)
                    toplam_ucret += aktarma_indirimleri[kademe]

        return toplam_ucret

    def _bfs_yedek(self, baslangic, varis):
        if baslangic in self.motor.kapali_duraklar or varis in self.motor.kapali_duraklar:
            return None, "Başlangıç veya varış durağı şu an kapalı."

        kuyruk = deque([(0, baslangic, None, [(baslangic, "Başlangıç", 0.0)])])
        en_az_aktarma = {}

        while kuyruk:
            aktarma, mevcut_durak, mevcut_hat, yol = kuyruk.popleft()
            if mevcut_durak == varis:
                return aktarma, yol

            durum = (mevcut_durak, mevcut_hat)
            if aktarma > en_az_aktarma.get(durum, float("inf")):
                continue

            for komsu in self.motor.graf.get(mevcut_durak, []):
                hedef = komsu["hedef"]
                hat = komsu["hat"]
                sure_dk = komsu["sure_dk"]

                if not self.motor.gecis_gecerli_mi(mevcut_durak, hedef, hat, mevcut_hat, varis):
                    continue

                if hat == "Yaya Aktarma":
                    degisim = 0
                else:
                    degisim = 1 if (mevcut_hat is not None and mevcut_hat != "Yaya Aktarma" and mevcut_hat != hat) else 0

                yeni_aktarma = aktarma + degisim
                yeni_durum = (hedef, hat)
                onceki_sure = yol[-1][2]
                yeni_sure = onceki_sure + sure_dk + (4.0 if degisim else 0.0)

                if yeni_aktarma < en_az_aktarma.get(yeni_durum, float("inf")):
                    en_az_aktarma[yeni_durum] = yeni_aktarma
                    yeni_yol = yol + [(hedef, hat, yeni_sure)]
                    if degisim == 0:
                        kuyruk.appendleft((yeni_aktarma, hedef, hat, yeni_yol))
                    else:
                        kuyruk.append((yeni_aktarma, hedef, hat, yeni_yol))

        return None, "Seçili kısıtlamalarla uygun rota bulunamadı."

    def _haritayi_temizle(self):
        self.rota_listesi.clear()
        self.harita_view.overlay.hide()
        self.harita_view.haritayi_ciz(aktif_adimlar=None)

    def _durak_isimleri_degisti(self, durum):
        self.harita_view._tum_durak_isimleri_goster = bool(durum)
        self.harita_view.haritayi_ciz(aktif_adimlar=self.harita_view._aktif_adimlar)

    def _yogunluk_modu_degisti(self, _):
        if (
            self.harita_view.overlay.isVisible()
            and self.harita_view._aktif_adimlar
            and self.rb_dijkstra.isChecked()
        ):
            self._rota_hesapla(gecmise_kaydet=False)

    def _rota_hesapla(self, gecmise_kaydet=True):
        try:
            baslangic = self._durak_dogrula(self.baslangic_input)
            varis = self._durak_dogrula(self.varis_input)

            if not baslangic or not varis:
                QMessageBox.warning(self, "Geçersiz Durak", "Lütfen listeden geçerli bir başlangıç ve varış durağı seçin.")
                return

            if baslangic == varis:
                QMessageBox.information(self, "Bilgi", "Başlangıç ve varış durağı aynı.")
                return

            mod = "DIJKSTRA" if self.rb_dijkstra.isChecked() else "BFS"

            if mod == "DIJKSTRA":
                secili_gun, secili_saat = self._secili_gun_saat()
                yog_etkili = (
                    hasattr(self, "chk_yogunluk_etkili")
                    and self.chk_yogunluk_etkili.isChecked()
                )
                deger, sonuc = self.motor.en_kisa_sure_dijkstra(
                    baslangic,
                    varis,
                    yogunluk_verisi=self.yogunluk_verisi if yog_etkili else None,
                    gun=secili_gun,
                    saat=secili_saat,
                    alfa=0.25,
                )
            else:
                if hasattr(self.motor, "en_az_aktarma_bfs"):
                    deger, sonuc = self.motor.en_az_aktarma_bfs(baslangic, varis)
                else:
                    deger, sonuc = self._bfs_yedek(baslangic, varis)

            if deger is None:
                QMessageBox.warning(self, "Rota Bulunamadı", str(sonuc))
                return

            if gecmise_kaydet:
                durum_kaydi = {
                    "baslangic": baslangic,
                    "varis": varis,
                    "mod": mod,
                    "kapali_hatlar": set(self.motor.kapali_hatlar),
                    "kapali_duraklar": set(self.motor.kapali_duraklar)
                }
                self.gecmis.yeni_arama_kaydet(durum_kaydi)
                self._stack_butonlarini_guncelle()

            self._sonuclari_goster(baslangic, varis, mod, deger, sonuc)
        except Exception:
            QMessageBox.critical(self, "Rota Hesaplama Hatası", traceback.format_exc())

    def _sonuclari_goster(self, baslangic, varis, mod, deger, adimlar):
        self.rota_listesi.setUpdatesEnabled(False)
        self.rota_listesi.clear()

        aktarma_sayaci = 0
        secili_gun, secili_saat = self._secili_gun_saat()

        kapali_duraklar = getattr(self.motor, "kapali_duraklar", set())

        for idx, adim in enumerate(adimlar):
            durak = adim[0]
            hat = adim[1]
            sure_metni = f"{adim[2]:.1f} dk" if len(adim) > 2 else ""
            durak_kapali_mi = durak in kapali_duraklar

            tip = "normal"
            durum_metni = (
                "Kapalı duraktan düz geçiş (aktarma/varış yok)"
                if durak_kapali_mi
                else ("Yaya aktarma tüneli / üstgeçidi" if hat == "Yaya Aktarma" else f"{hat} hattı ile devam")
            )
            sonraki_hat = None

            if idx == 0:
                tip = "baslangic"
                ilk_hat = adimlar[1][1] if len(adimlar) > 1 else ""
                durum_metni = f"Başlangıç noktası • {ilk_hat} hattına binin"
            elif idx == len(adimlar) - 1:
                tip = "varis"
                durum_metni = "Varış noktasına ulaştınız"
            else:
                aday_sonraki = adimlar[idx + 1][1]
                if hat != "Başlangıç" and hat != aday_sonraki:
                    tip = "aktarma"
                    sonraki_hat = aday_sonraki
                    durum_metni = f"AKTARMA: {hat} → {sonraki_hat}"
                    if hat != "Yaya Aktarma":
                        aktarma_sayaci += 1

            item = QListWidgetItem(self.rota_listesi)
            item.setData(Qt.ItemDataRole.UserRole, {
                "adim_no": idx + 1,
                "durak": durak,
                "hat": hat,
                "sonraki_hat": sonraki_hat,
                "durum_metni": durum_metni,
                "sure_metni": sure_metni,
                "tip": tip,
                "kapali": durak_kapali_mi,
            })
            self.rota_listesi.addItem(item)

        self.rota_listesi.setUpdatesEnabled(True)

        if mod == "DIJKSTRA":
            toplam_sure_str = f"{deger:.1f} dk"
        else:
            son_sure = adimlar[-1][2] if len(adimlar[-1]) > 2 else (len(adimlar) - 1) * 2.5 + aktarma_sayaci * 4.0
            toplam_sure_str = f"~{son_sure:.0f} dk"

        maliyet = self._maliyet_hesapla(adimlar)
        ort_yogunluk = self._rota_ortalama_yogunlugu(adimlar, secili_gun, secili_saat)

        self.harita_view.yogunluk_gorunumunu_guncelle(
            gun=secili_gun,
            saat=secili_saat,
            yogunluk_verisi=self.yogunluk_verisi,
            renk_aktif=True,
        )
        self.harita_view.haritayi_ciz(aktif_adimlar=adimlar)
        self.harita_view.rotaya_odaklan(adimlar)
        self.harita_view.overlay.guncelle(
            baslangic=baslangic,
            varis=varis,
            sure_metni=toplam_sure_str,
            aktarma_sayisi=aktarma_sayaci,
            maliyet_tl=maliyet,
            ort_yogunluk=ort_yogunluk,
        )

    def _durumu_geri_yukle(self, kayit):
        b_hat = ", ".join([h for h in self.motor.duraklar[kayit["baslangic"]] if h != "Yaya Aktarma"])
        v_hat = ", ".join([h for h in self.motor.duraklar[kayit["varis"]] if h != "Yaya Aktarma"])
        self.baslangic_input.durak_ayarla(kayit["baslangic"], f"{kayit['baslangic']}  [{b_hat}]")
        self.varis_input.durak_ayarla(kayit["varis"], f"{kayit['varis']}  [{v_hat}]")

        self.motor.kapali_hatlar = set(kayit["kapali_hatlar"])
        self.motor.kapali_duraklar = set(kayit["kapali_duraklar"])
        self._engel_listesini_yenile()

        if kayit["mod"] == "DIJKSTRA":
            self.rb_dijkstra.setChecked(True)
        else:
            self.rb_bfs.setChecked(True)

        self._rota_hesapla(gecmise_kaydet=False)
        self._stack_butonlarini_guncelle()

    def _undo_yap(self):
        onceki = self.gecmis.geri_al_undo()
        if onceki:
            self._durumu_geri_yukle(onceki)

    def _redo_yap(self):
        sonraki = self.gecmis.ileri_al_redo()
        if sonraki:
            self._durumu_geri_yukle(sonraki)

    def _stack_butonlarini_guncelle(self):
        self.btn_undo.setEnabled(len(self.gecmis.undo_stack) > 1)
        self.btn_redo.setEnabled(not self.gecmis.redo_stack.is_empty())

    def _binary_search_calistir(self):
        aranan = self.arama_kutusu.text().strip()
        if not aranan:
            return
        sonuc = self.analiz.durak_bilgisi_bul(aranan)
        if sonuc:
            hatlar_str = ", ".join([h for h in sonuc["hatlar"] if h != "Yaya Aktarma"])
            self.binary_sonuc_etiketi.setText(
                f"Bulundu → {sonuc['durak']}  |  Hatlar: {hatlar_str}  |  Yoğunluk: %{sonuc['yogunluk_puani']}"
            )
            self._tablo_guncelle([sonuc])
        else:
            self.binary_sonuc_etiketi.setText(f"'{aranan}' adlı durak alfabetik indekste bulunamadı.")

    def _tablo_guncelle(self, kayit_listesi):
        self.analiz_tablosu.setRowCount(0)
        for kayit in kayit_listesi:
            satir = self.analiz_tablosu.rowCount()
            self.analiz_tablosu.insertRow(satir)
            hatlar_str = ", ".join([h for h in kayit["hatlar"] if h != "Yaya Aktarma"])
            self.analiz_tablosu.setItem(satir, 0, QTableWidgetItem(kayit["durak"]))
            self.analiz_tablosu.setItem(satir, 1, QTableWidgetItem(hatlar_str))
            self.analiz_tablosu.setItem(satir, 2, QTableWidgetItem(f"%{kayit['yogunluk_puani']}"))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    pencere = RotaPlanlayiciPenceresi()
    pencere.show()
    sys.exit(app.exec())
