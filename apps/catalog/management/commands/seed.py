import os

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

from apps.catalog.models import Category, Brand, Product

User = get_user_model()

# iMobile assortimenti: Apple ekotizimi + Dyson, PlayStation, Ray-Ban Meta, Whoop, atir, kamera
CATEGORIES = [
    ('iPhone',        'iphone',      '📱', 1),
    ('iPad',          'planshet',    '📲', 2),
    ('MacBook',       'macbook',     '💻', 3),
    ('Apple Watch',   'soat',        '⌚', 4),
    ('AirPods',       'quloqchin',   '🎧', 5),
    ('Dyson',         'dyson',       '💨', 6),
    ('PlayStation',   'playstation', '🎮', 7),
    ('Ray-Ban Meta',  'rayban-meta', '🕶', 8),
    ('Whoop',         'whoop',       '⌁', 9),
    ('Atirlar',       'atir',        '🌸', 10),
    ('Kameralar',     'kamera',      '📷', 11),
    ('Aksessuarlar',  'aksessuar',   '🔌', 12),
]

BRANDS = ['Apple', 'Dyson', 'Sony', 'Ray-Ban Meta', 'Whoop', 'Yandex']

# Kategoriya → standart brend. Mahsulot attributes'ida '_brand' bo'lsa, u ustun turadi.
CAT_BRAND = {
    'iphone': 'Apple', 'planshet': 'Apple', 'macbook': 'Apple',
    'soat': 'Apple', 'quloqchin': 'Apple', 'aksessuar': 'Apple',
    'dyson': 'Dyson',
    'playstation': 'Sony',
    'rayban-meta': 'Ray-Ban Meta',
    'whoop': 'Whoop',
    'kamera': 'Yandex',
    'atir': 'Apple',   # har bir atir o'z '_brand' qiymatini beradi
}

# Mahsulotlar rasmlari: iPhone'lar — real fayllar,
# qolganlari — verifikatsiyalangan Apple CDN, aks holda bo'sh (emoji placeholder chiqadi)
# Barcha rasmlar fon olib tashlangan shaffof PNG (static/img/nobg/).
# Qayta yaratish: python manage.py nobg_static
IMG = {
    'iphone_15_pro_max':  '/static/img/nobg/iphone15promax.png',
    'iphone_15':          '/static/img/nobg/iphone15.png',
    'iphone_14_pro':      '/static/img/nobg/iphone14pro.png',
    'iphone_14':          '/static/img/nobg/iphone14.png',
    'iphone_13':          '/static/img/nobg/iphone13.png',
    'ipad_pro':  '/static/img/nobg/ipad11m4.png',
    'ipad_air':  '/static/img/nobg/ipad11m2.png',
    'ipad_10':   '/static/img/nobg/ipad10.png',
    'macbook_pro_m3':  '/static/img/nobg/mbp14.png',
    'macbook_air_m3':  '/static/img/nobg/mba13.png',
    'macbook_air_m2':  '/static/img/nobg/mba13.png',
    'apple_watch_9':      '/static/img/nobg/applewatch9.png',
    'apple_watch_se':     '/static/img/nobg/applewatchse.png',
    'apple_watch_ultra':  '/static/img/nobg/applewatch249mm.png',
    'airpods_pro_2':  '/static/img/nobg/airpodspro2.png',
    'airpods_4':      '/static/img/nobg/airpods4.png',
    'airpods_max':    '/static/img/nobg/airpodsmax.png',
    'magsafe':  '/static/img/nobg/magsafe.png',
    'usb_c':    '/static/img/nobg/appleadapter.png',
    # Real rasmlar (Wikimedia Commons, fon olib tashlangan)
    'ps5':          '/static/img/nobg/ps5.png',
    'dualsense':    '/static/img/nobg/dualsense.png',
    'dior_sauvage': '/static/img/nobg/diorsauvage.png',
    'rayban':       '/static/img/nobg/rayban.png',
    'chanel':       '/static/img/nobg/chanel.png',
    'lancome':      '/static/img/nobg/lancome.png',
    'yandexcam':    '/static/img/nobg/yandexcam.png',
}


# (title, category_slug, price, discount, condition, installment, featured, bestseller, attributes, description, img_key)
PRODUCTS = [
    # ── iPhone ──
    (
        'iPhone 15 Pro Max 256GB', 'iphone', 16500000, 15900000, 'Yangi', True, True, True,
        {'model': 'iPhone 15 Pro Max', 'storage': '256GB', 'ram': '8GB', 'battery': '100', 'color': 'Blue Titanium',
         'sketchfab_id': '70ef125d2a2d434297827dde38ac15ae'},
        "iPhone 15 Pro Max — Apple'ning eng zamonaviy flagmani. A17 Pro chip 3nm texnologiyada, "
        "titan korpus va professional 48MP kamera. ProMotion 6.7\" Super Retina XDR, Face ID, "
        "USB-C, MagSafe. iOS 17 tayyor holda, 5 yil yangilanish kafolati. Rasmiy, muhrlangan quti.",
        'iphone_15_pro_max',
    ),
    (
        'iPhone 15 128GB', 'iphone', 10900000, None, 'Yangi', True, True, False,
        {'model': 'iPhone 15', 'storage': '128GB', 'ram': '6GB', 'battery': '100', 'color': 'Pink',
         'sketchfab_id': 'd1bcfd0239f745d78a3115acb01b74d7'},
        "iPhone 15 — A16 Bionic chip, Dynamic Island, 48MP kamera va USB-C. Ceramic Shield, "
        "IP68 suvga chidamli. 6.1\" Super Retina XDR. iOS 17. Kunlik foydalanish uchun ideal.",
        'iphone_15',
    ),
    (
        'iPhone 14 Pro 256GB', 'iphone', 12500000, 11900000, 'Ideal', True, False, True,
        {'model': 'iPhone 14 Pro', 'storage': '256GB', 'ram': '6GB', 'battery': '94', 'color': 'Deep Purple',
         'sketchfab_id': 'adc4ea80bf314a14b8addcb687e6506a'},
        "iPhone 14 Pro — A16 Bionic, Always-On Display, Dynamic Island va 48MP ProRAW. "
        "Karobkasi bilan, ideal holatda. Batareya sig'imi 94%. Rasmiy servisdan tekshirilgan.",
        'iphone_14_pro',
    ),
    (
        'iPhone 14 128GB', 'iphone', 9800000, None, 'Ideal', True, True, False,
        {'model': 'iPhone 14', 'storage': '128GB', 'ram': '6GB', 'battery': '92', 'color': 'Midnight',
         'sketchfab_id': 'adc4ea80bf314a14b8addcb687e6506a'},
        "iPhone 14 — A15 Bionic, 12MP kamera, Crash Detection va Emergency SOS. "
        "Karobkasi bilan, 92% batareya. Bir kunlik foydalanishga chidaydi.",
        'iphone_14',
    ),
    (
        'iPhone 13 128GB', 'iphone', 7900000, 7500000, 'Yaxshi', True, False, True,
        {'model': 'iPhone 13', 'storage': '128GB', 'ram': '4GB', 'battery': '88', 'color': 'Starlight',
         'sketchfab_id': 'd56dac0a5e2849f19f51a4b788c4d142'},
        "iPhone 13 — arzon iOS flagman. A15 Bionic, Super Retina XDR 6.1\". "
        "Batareya 88%, tashqi ko'rinishi yaxshi. iOS 17 qo'llab-quvvatlanadi.",
        'iphone_13',
    ),

    # ── iPad ──
    (
        'iPad Pro 11" M4 256GB', 'planshet', 14500000, None, 'Yangi', True, True, True,
        {'model': 'iPad Pro 11 M4', 'chip': 'M4', 'storage': '256GB', 'ram': '8GB', 'screen': '11',
         'sketchfab_id': '1a76ebc17fdf4abd85fa3a12686b0e67'},
        "iPad Pro 11\" M4 — Ultra Retina XDR OLED ekran, M4 chip va Apple Pencil Pro qo'llab-quvvatlashi. "
        "Ingichka 5.3mm korpus. Professional ijodkorlar uchun. iPadOS 17.",
        'ipad_pro',
    ),
    (
        'iPad Air 11" M2 128GB', 'planshet', 9200000, 8800000, 'Yangi', True, True, False,
        {'model': 'iPad Air M2', 'chip': 'M2', 'storage': '128GB', 'ram': '8GB', 'screen': '11',
         'sketchfab_id': '8a113340443e49d3b905ab9f0b45efd6'},
        "iPad Air 11\" M2 — kuchli M2 chip, Liquid Retina, Wi-Fi 6E. "
        "Apple Pencil Pro va Magic Keyboard bilan mos. Studentlar va professionallar uchun.",
        'ipad_air',
    ),
    (
        'iPad 10 64GB', 'planshet', 5200000, None, 'Yangi', True, True, False,
        {'model': 'iPad 10', 'chip': 'A14', 'storage': '64GB', 'ram': '4GB', 'screen': '10.9',
         'sketchfab_id': '2b42db1b02bc4241b141b002511a86bd'},
        "iPad 10 avlod — A14 Bionic, 10.9\" Liquid Retina, USB-C. "
        "Kunlik foydalanish, ta'lim va o'yin uchun mukammal. Apple Pencil (1) qo'llab-quvvatlaydi.",
        'ipad_10',
    ),

    # ── MacBook ──
    (
        'MacBook Pro 14" M3 512GB', 'macbook', 22500000, 21900000, 'Yangi', True, True, True,
        {'model': 'MacBook Pro 14 M3', 'chip': 'M3', 'ram': '16GB', 'ssd': '512GB', 'screen': '14.2',
         'sketchfab_id': '8e34fc2b303144f78490007d91ff57c4'},
        "MacBook Pro 14\" M3 — Liquid Retina XDR, 22 soat batareya. "
        "M3 chip 8‑core CPU va 10‑core GPU. Professional video/dizayn ishlari uchun. macOS Sonoma.",
        'macbook_pro_m3',
    ),
    (
        'MacBook Air 13" M3 256GB', 'macbook', 15900000, None, 'Yangi', True, True, False,
        {'model': 'MacBook Air 13 M3', 'chip': 'M3', 'ram': '8GB', 'ssd': '256GB', 'screen': '13.6',
         'sketchfab_id': '8e34fc2b303144f78490007d91ff57c4'},
        "MacBook Air 13\" M3 — yupqa, yengil, 18 soat batareya. Liquid Retina ekran. "
        "M3 chipda katta o'sish. Studentlar va ofis ishlari uchun ideal.",
        'macbook_air_m3',
    ),
    (
        'MacBook Air 13" M2 256GB', 'macbook', 14200000, 13500000, 'Ideal', True, False, True,
        {'model': 'MacBook Air 13 M2', 'chip': 'M2', 'ram': '8GB', 'ssd': '256GB', 'screen': '13.6',
         'sketchfab_id': '8e34fc2b303144f78490007d91ff57c4'},
        "MacBook Air 13\" M2 — 100% batareya sig'imi, ideal holat. "
        "Silent design (venti yo'q), tinch va tez. macOS Sonoma. Karobkasi bilan.",
        'macbook_air_m2',
    ),

    # ── Apple Watch ──
    (
        'Apple Watch Series 9 45mm', 'soat', 4500000, 4200000, 'Yangi', True, True, True,
        {'model': 'Watch Series 9', 'size': '45', 'strap': 'Sport Band', 'color': 'Midnight',
         'sketchfab_id': '5de391669cc74c518aea94e372971bb0'},
        "Apple Watch Series 9 — S9 chip, Double Tap gesturasi, Always-On Retina. "
        "Salomatlik: yurak ritmi, SpO2, uyqu tahlili. GPS + Cellular varianti mavjud.",
        'apple_watch_9',
    ),
    (
        'Apple Watch SE 2 44mm', 'soat', 3200000, 2990000, 'Yangi', True, False, True,
        {'model': 'Watch SE 2', 'size': '44', 'strap': 'Sport Loop', 'color': 'Starlight',
         'sketchfab_id': '5de391669cc74c518aea94e372971bb0'},
        "Apple Watch SE 2 — asosiy salomatlik va fitnes funksiyalari qulay narxda. "
        "S8 chip, suvga chidamli, Crash Detection. Yangi boshlovchilar uchun ideal.",
        'apple_watch_se',
    ),
    (
        'Apple Watch Ultra 2 49mm', 'soat', 8900000, None, 'Yangi', True, True, False,
        {'model': 'Watch Ultra 2', 'size': '49', 'strap': 'Alpine Loop', 'color': 'Titanium',
         'sketchfab_id': 'f33263c457664b43909200c5ed5e6fa2'},
        "Apple Watch Ultra 2 — sarguzasht, sport va suv osti uchun. Titan korpus, 3000 nit ekran, "
        "Action button, 36 soat batareya. Dual‑frequency GPS.",
        'apple_watch_ultra',
    ),

    # ── AirPods ──
    (
        'AirPods Pro 2 (USB-C)', 'quloqchin', 2900000, 2700000, 'Yangi', True, True, True,
        {'model': 'AirPods Pro 2', 'bluetooth': '5.3', 'type': 'TWS', 'chip': 'H2',
         'sketchfab_id': 'f4a9fc9379fa4c21ab7bc225f934f31e'},
        "AirPods Pro 2 — H2 chip, Adaptive Audio, Personalized Spatial Audio. "
        "MagSafe zaryadlash keysi USB-C bilan. iPhone bilan yagona shundagi rejim.",
        'airpods_pro_2',
    ),
    (
        'AirPods 4 (ANC)', 'quloqchin', 1990000, None, 'Yangi', True, True, False,
        {'model': 'AirPods 4', 'bluetooth': '5.3', 'type': 'TWS', 'chip': 'H2',
         'sketchfab_id': 'd623d42d99a54d0ea90c7c1dec272a1e'},
        "AirPods 4 — Active Noise Cancellation va Adaptive Audio. "
        "Yangi H2 chip. Kunlik foydalanish uchun engil va qulay dizayn.",
        'airpods_4',
    ),
    (
        'AirPods Max', 'quloqchin', 6500000, None, 'Yangi', True, False, False,
        {'model': 'AirPods Max', 'bluetooth': '5.0', 'type': 'Over-ear', 'color': 'Sky Blue',
         'sketchfab_id': 'ad2eaf86e4674b26b81f57afc773b91a'},
        "AirPods Max — over-ear premium quloqchin. Studio darajasidagi tovush, "
        "aluminium korpus, Dynamic Head Tracking. Apple ekotizimi bilan mukammal integratsiya.",
        'airpods_max',
    ),

    # ── Aksessuarlar (Apple only) ──
    (
        'MagSafe Charger (USB-C)', 'aksessuar', 490000, 449000, 'Yangi', False, False, True,
        {'type': 'Wireless charger', 'power': '15W', 'compatible': 'iPhone 12+'},
        "MagSafe Charger — 15W simsiz zaryadlash. iPhone 12 va yuqori modellar bilan mos. "
        "Rasmiy Apple aksessuari.",
        'magsafe',
    ),
    (
        'Apple 20W USB-C Power Adapter', 'aksessuar', 290000, None, 'Yangi', False, False, True,
        {'type': 'Adapter', 'power': '20W', 'compatible': 'USB-C'},
        "Apple 20W USB-C Power Adapter — iPhone, iPad va AirPods uchun tez zaryadlash. "
        "Rasmiy Apple mahsulot, universal USB-C.",
        'usb_c',
    ),

    # ── Dyson ──
    (
        'Dyson Airwrap i.d. Multi-styler', 'dyson', 9800000, 9300000, 'Yangi', True, True, True,
        {'model': 'Airwrap i.d.', 'type': 'Styler / Airwrap', 'power': '1300', 'attachments': '6'},
        "Dyson Airwrap i.d. — Coanda effekti bilan sochni kuydirmasdan turlaydi. "
        "Aqlli harorat nazorati (sekundiga 40 marta o'lchaydi), 6 ta nasadka. "
        "Quritish, jingalak qilish va tekislash — bitta qurilmada.",
        '',
    ),
    (
        'Dyson Supersonic Nural fen', 'dyson', 6900000, None, 'Yangi', True, True, False,
        {'model': 'Supersonic Nural', 'type': 'Fen', 'power': '1600', 'attachments': '5'},
        "Dyson Supersonic Nural — sochni issiqlikdan himoya qiladigan aqlli fen. "
        "Bosh terisini himoya qilish rejimi, 5 ta magnitli nasadka, kuchli raqamli motor.",
        '',
    ),
    (
        'Dyson V15 Detect chang yutgich', 'dyson', 11500000, 10900000, 'Yangi', True, False, True,
        {'model': 'V15 Detect', 'type': 'Chang yutgich', 'power': '240', 'battery_life': '60'},
        "Dyson V15 Detect — lazerli yorug'lik mayda changni ko'rsatadi, "
        "pyezo-sensor zarralarni sanaydi. 60 daqiqagacha ishlaydi, HEPA filtratsiya.",
        '',
    ),

    # ── PlayStation ──
    (
        'PlayStation 5 Slim (Disk)', 'playstation', 8900000, 8500000, 'Yangi', True, True, True,
        {'model': 'PS5 Slim', 'storage': '1TB', 'edition': 'Disk versiyasi', 'controllers': '1',
         'region': 'EU'},
        "PlayStation 5 Slim — 1TB SSD, 4K 120Hz qo'llab-quvvatlash, ray tracing. "
        "DualSense joystik haptik javob bilan. Disk versiyasi — o'yin disklarini o'ynaydi.",
        'ps5',
    ),
    (
        'PlayStation 5 Pro', 'playstation', 14500000, None, 'Yangi', True, True, False,
        {'model': 'PS5 Pro', 'storage': '2TB', 'edition': 'Digital (disksiz)', 'controllers': '1',
         'region': 'EU'},
        "PlayStation 5 Pro — kuchaytirilgan GPU, PSSR AI upscaling va ilg'or ray tracing. "
        "2TB SSD. Eng yuqori grafik sifat uchun.",
        'ps5',
    ),
    (
        'DualSense Wireless Controller', 'playstation', 890000, 820000, 'Yangi', False, False, True,
        {'model': 'PS5', 'controllers': '1', 'region': 'EU'},
        "DualSense joystik — adaptiv triggerlar va haptik javob. "
        "O'rnatilgan mikrofon, USB-C zaryadlash. Barcha PS5 modellariga mos.",
        'dualsense',
    ),

    # ── Ray-Ban Meta ──
    (
        'Ray-Ban Meta Wayfarer (Gen 2)', 'rayban-meta', 4900000, 4600000, 'Yangi', True, True, True,
        {'model': 'Wayfarer', 'lens': 'Polarized', 'frame': 'Matte Black', 'camera': '12MP Ultra-wide'},
        "Ray-Ban Meta Wayfarer — 12MP kamera, ochiq quloq dinamiklari va Meta AI. "
        "Qo'lni bo'shatib foto/video oling, musiqa tinglang, qo'ng'iroqqa javob bering. "
        "Polarizatsiyalangan linzalar.",
        'rayban',
    ),
    (
        'Ray-Ban Meta Headliner', 'rayban-meta', 4500000, None, 'Yangi', True, False, False,
        {'model': 'Headliner', 'lens': 'Transitions', 'frame': 'Shiny Black',
         'camera': '12MP Ultra-wide'},
        "Ray-Ban Meta Headliner — Transitions linzalar yorug'likka moslashadi. "
        "Meta AI ovozli yordamchi, 5 soatlik faol ishlash, keys bilan 32 soat.",
        'rayban',
    ),

    # ── Whoop ──
    (
        'Whoop 4.0 (12 oylik obuna)', 'whoop', 3900000, None, 'Yangi', True, True, False,
        {'model': 'Whoop 4.0', 'band': 'Onyx SuperKnit', 'battery_days': '5', 'subscription': 'Ha'},
        "Whoop 4.0 — ekransiz salomatlik trekeri. Uyqu, tiklanish (recovery) va "
        "kunlik yuklama (strain) tahlili. Suv o'tkazmaydi, 5 kun batareya, "
        "zaryadlashda yechish shart emas.",
        '',
    ),
    (
        'Whoop MG', 'whoop', 5400000, 5100000, 'Yangi', True, True, True,
        {'model': 'Whoop MG', 'band': 'Onyx', 'battery_days': '14', 'subscription': 'Ha'},
        "Whoop MG — tibbiy darajadagi sensorlar: EKG, qon bosimi tendensiyasi, "
        "yurak ritmi buzilishini aniqlash. 14 kunlik batareya.",
        '',
    ),

    # ── Atirlar ──
    (
        'Dior Sauvage EDP 100ml', 'atir', 1950000, 1790000, 'Yangi', False, True, True,
        {'_brand': 'Dior', 'brand_line': 'Dior Sauvage', 'volume': '100ml',
         'type': 'EDP (Eau de Parfum)', 'gender': 'Erkak',
         'notes': 'Bergamot, Sichuan qalampiri, Ambroxan'},
        "Dior Sauvage Eau de Parfum — yangi va kuchli erkaklar atiri. "
        "Bergamot ochilishi, Ambroxan asosi. Uzoq davom etadi. Original, plyonkada.",
        'dior_sauvage',
    ),
    (
        'Chanel Bleu de Chanel EDP 100ml', 'atir', 2400000, None, 'Yangi', False, True, False,
        {'_brand': 'Chanel', 'brand_line': 'Bleu de Chanel', 'volume': '100ml',
         'type': 'EDP (Eau de Parfum)', 'gender': 'Erkak',
         'notes': 'Sitrus, Zanjabil, Sandal daraxti'},
        "Bleu de Chanel EDP — zamonaviy va nafis erkaklar atiri. "
        "Sitrusli ochilish, yog'och asos. Kechki va ishbilarmonlik uchun.",
        'chanel',
    ),
    (
        'Lancome La Vie Est Belle EDP 75ml', 'atir', 1750000, 1650000, 'Yangi', False, False, True,
        {'_brand': 'Lancome', 'brand_line': 'La Vie Est Belle', 'volume': '75ml',
         'type': 'EDP (Eau de Parfum)', 'gender': 'Ayol',
         'notes': 'Iris, Patchouli, Vanil'},
        "La Vie Est Belle — shirin gulli-gurmand ayollar atiri. "
        "Iris va vanil kombinatsiyasi. Kunduzi ham, kechqurun ham mos.",
        'lancome',
    ),

    # ── Kameralar ──
    (
        'Yandex Alisa smart kamera', 'kamera', 890000, 790000, 'Yangi', False, True, True,
        {'model': 'Yandex Smart Camera', 'resolution': '1080p (Full HD)', 'fov': '110',
         'wifi': 'Ha', 'night_vision': 'Ha', 'storage_type': 'microSD + Bulut'},
        "Yandex smart kamera — Alisa bilan boshqariladi. Full HD, kechasi ko'rish, "
        "harakat va tovush sensori. Telefoningizdan istalgan joydan kuzating. "
        "Bulut yozuv va microSD qo'llab-quvvatlanadi.",
        'yandexcam',
    ),
    (
        'Yandex Alisa 4K kamera', 'kamera', 1490000, None, 'Yangi', False, False, False,
        {'model': 'Yandex Camera 4K', 'resolution': '4K (UHD)', 'fov': '130',
         'wifi': 'Ha', 'night_vision': 'Ha', 'storage_type': 'Bulut'},
        "Yandex 4K kamera — yuqori aniqlikdagi kuzatuv. 130° keng burchak, "
        "IR kechasi ko'rish, ikki tomonlama audio. Alisa ekotizimiga to'liq integratsiya.",
        'yandexcam',
    ),
]


STORE_PHONE = '+998 90 000-00-00'          # settings.STORE bilan bir xil bo'lsin
STORE_LOCATION = "iMobile — Toshkent, Buyuk Ipak Yo'li 53 (C1 Ecorn)"


class Command(BaseCommand):
    help = 'iMobile katalogini to\'ldiradi: kategoriyalar, brendlar, namuna mahsulotlar, super admin.'

    def add_arguments(self, parser):
        parser.add_argument('--reset', action='store_true',
                            help='Barcha eski mahsulot/kategoriya/brendlarni tozalab, qaytadan to\'ldiradi')

    def handle(self, *args, **options):
        if options['reset']:
            Product.objects.all().delete()
            Category.objects.all().delete()
            Brand.objects.all().delete()
            self.stdout.write(self.style.WARNING('Eski katalog tozalandi.'))

        self._create_admin()

        for name, slug, icon, order in CATEGORIES:
            Category.objects.update_or_create(
                slug=slug,
                defaults={'name': name, 'icon': icon, 'order': order, 'is_active': True},
            )
        self.stdout.write(self.style.SUCCESS(f'{len(CATEGORIES)} ta kategoriya tayyor.'))

        for name in BRANDS:
            Brand.objects.get_or_create(name=name)

        created = 0
        for (title, cat_slug, price, disc, cond, inst, feat, best, attrs, desc, img_key) in PRODUCTS:
            category = Category.objects.get(slug=cat_slug)

            # '_brand' — mahsulotga xos brend (masalan atirlar), aks holda kategoriya brendi
            attrs = dict(attrs)
            brand_name = attrs.pop('_brand', None) or CAT_BRAND.get(cat_slug, 'Apple')
            brand, _ = Brand.objects.get_or_create(name=brand_name)

            Product.objects.update_or_create(
                title=title,
                defaults={
                    'category': category, 'brand': brand,
                    'price': price, 'discount_price': disc, 'condition': cond,
                    'installment': inst, 'is_featured': feat, 'is_bestseller': best,
                    'in_stock': True, 'is_active': True, 'attributes': attrs,
                    'phone': STORE_PHONE,
                    'location': STORE_LOCATION,
                    'description': desc,
                    'image_url': IMG.get(img_key, ''),
                },
            )
            created += 1

        brand_count = Brand.objects.count()
        self.stdout.write(self.style.SUCCESS(
            f'{created} ta mahsulot, {brand_count} ta brend tayyor.'))
        self.stdout.write(self.style.SUCCESS('iMobile katalogi yakunlandi.'))

    def _create_admin(self):
        """Super admin — parol .env dan olinadi, kodda saqlanmaydi."""
        username = os.environ.get('SEED_ADMIN_USERNAME', 'admin')
        email = os.environ.get('SEED_ADMIN_EMAIL', 'admin@imobile.uz')
        password = os.environ.get('SEED_ADMIN_PASSWORD')

        if User.objects.filter(username=username).exists():
            self.stdout.write(f'Super admin allaqachon mavjud: {username}')
            return
        if not password:
            self.stdout.write(self.style.WARNING(
                'SEED_ADMIN_PASSWORD .env da yo\'q — super admin yaratilmadi. '
                'Qo\'lda yarating: python manage.py createsuperuser'))
            return

        User.objects.create_superuser(
            username=username, email=email, password=password, email_verified=True,
        )
        self.stdout.write(self.style.SUCCESS(f'Super admin yaratildi: {username}'))
