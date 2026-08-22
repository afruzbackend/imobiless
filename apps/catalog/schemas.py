"""
Category-specific attribute schemas.

Each category slug maps to a list of extra fields. When an admin picks a
category, the product form shows exactly these fields (plus the common ones
defined on the Product model). Values are stored in Product.attributes (JSON).

Field types: text, number, select, bool
"""

CONDITION_CHOICES = ['Yangi', 'Ideal', 'Yaxshi', "O'rtacha", 'Ishlatilgan']

# Common extras reused by phone-like categories
_PHONE_FIELDS = [
    {'key': 'model', 'label': 'Model', 'type': 'text'},
    {'key': 'storage', 'label': 'Xotira', 'type': 'select',
     'choices': ['32GB', '64GB', '128GB', '256GB', '512GB', '1TB']},
    {'key': 'ram', 'label': 'RAM', 'type': 'select',
     'choices': ['2GB', '3GB', '4GB', '6GB', '8GB', '12GB', '16GB']},
    {'key': 'battery', 'label': "Batareya sig'imi (%)", 'type': 'number', 'min': 0, 'max': 100, 'step': 1},
]

SCHEMAS = {
    'iphone': _PHONE_FIELDS,
    'samsung': _PHONE_FIELDS,
    'xiaomi': _PHONE_FIELDS,
    'poco': _PHONE_FIELDS,
    'honor': _PHONE_FIELDS,
    'nokia': _PHONE_FIELDS,
    'verizon': _PHONE_FIELDS,

    'macbook': [
        {'key': 'model', 'label': 'Model', 'type': 'text'},
        {'key': 'chip', 'label': 'Protsessor (chip)', 'type': 'select',
         'choices': ['Intel i5', 'Intel i7', 'Intel i9', 'M1', 'M2', 'M3', 'M4']},
        {'key': 'ram', 'label': 'RAM', 'type': 'select',
         'choices': ['8GB', '16GB', '24GB', '32GB', '64GB']},
        {'key': 'ssd', 'label': 'SSD', 'type': 'select',
         'choices': ['128GB', '256GB', '512GB', '1TB', '2TB']},
    ],
    'planshet': [
        {'key': 'model', 'label': 'Model', 'type': 'text'},
        {'key': 'storage', 'label': 'Xotira', 'type': 'select',
         'choices': ['32GB', '64GB', '128GB', '256GB', '512GB', '1TB']},
        {'key': 'ram', 'label': 'RAM', 'type': 'select',
         'choices': ['3GB', '4GB', '6GB', '8GB', '12GB', '16GB']},
        {'key': 'screen', 'label': 'Ekran (dyum)', 'type': 'text'},
    ],
    'quloqchin': [
        {'key': 'model', 'label': 'Model', 'type': 'text'},
        {'key': 'bluetooth', 'label': 'Bluetooth versiyasi', 'type': 'text'},
        {'key': 'type', 'label': 'Turi', 'type': 'select',
         'choices': ['TWS', 'Simli', 'Nakladnoy', 'Vakuum']},
    ],
    'soat': [
        {'key': 'model', 'label': 'Model', 'type': 'text'},
        {'key': 'strap', 'label': 'Remen materiali', 'type': 'text'},
        {'key': 'size', 'label': "O'lchami (mm)", 'type': 'text'},
    ],
    'rayban-meta': [
        {'key': 'model', 'label': 'Model', 'type': 'select',
         'choices': ['Wayfarer', 'Headliner', 'Skyler', 'Meta Oakley HSTN']},
        {'key': 'lens', 'label': 'Linza turi', 'type': 'select',
         'choices': ['Standart', 'Polarized', 'Transitions', 'Prescription-ready']},
        {'key': 'frame', 'label': 'Ramka rangi', 'type': 'text'},
        {'key': 'camera', 'label': 'Kamera', 'type': 'text'},
    ],
    'aksessuar': [
        {'key': 'type', 'label': 'Aksessuar turi', 'type': 'text'},
        {'key': 'compatible', 'label': 'Moslik', 'type': 'text'},
    ],

    # ───── iMobile assortimenti ─────
    'dyson': [
        {'key': 'model', 'label': 'Model', 'type': 'text'},
        {'key': 'type', 'label': 'Turi', 'type': 'select',
         'choices': ['Fen', 'Styler / Airwrap', 'Tekislagich', 'Chang yutgich',
                     'Havo tozalagich', 'Ventilyator']},
        {'key': 'power', 'label': 'Quvvat (W)', 'type': 'number', 'min': 0, 'step': 10},
        {'key': 'attachments', 'label': 'Nasadkalar soni', 'type': 'number', 'min': 0, 'step': 1},
        {'key': 'battery_life', 'label': 'Batareya (daqiqa)', 'type': 'number', 'min': 0, 'step': 5},
    ],
    'whoop': [
        {'key': 'model', 'label': 'Model', 'type': 'select',
         'choices': ['Whoop 4.0', 'Whoop MG', 'Whoop 5.0']},
        {'key': 'band', 'label': 'Band rangi / materiali', 'type': 'text'},
        {'key': 'battery_days', 'label': 'Batareya (kun)', 'type': 'number', 'min': 0, 'step': 1},
        {'key': 'subscription', 'label': 'Obuna kiritilgan', 'type': 'bool'},
    ],
    'playstation': [
        {'key': 'model', 'label': 'Model', 'type': 'select',
         'choices': ['PS5', 'PS5 Slim', 'PS5 Pro', 'PS5 Digital', 'PS4 Pro', 'PS Portal']},
        {'key': 'storage', 'label': 'Xotira', 'type': 'select',
         'choices': ['500GB', '825GB', '1TB', '2TB']},
        {'key': 'edition', 'label': 'Komplekt', 'type': 'select',
         'choices': ['Disk versiyasi', 'Digital (disksiz)']},
        {'key': 'controllers', 'label': 'Joystik soni', 'type': 'number', 'min': 1, 'max': 4, 'step': 1},
        {'key': 'region', 'label': 'Region', 'type': 'text'},
    ],
    'atir': [
        {'key': 'brand_line', 'label': 'Brend / liniya', 'type': 'text'},
        {'key': 'volume', 'label': 'Hajmi', 'type': 'select',
         'choices': ['30ml', '50ml', '75ml', '100ml', '125ml', '200ml']},
        {'key': 'type', 'label': 'Konsentratsiya', 'type': 'select',
         'choices': ['EDT (Eau de Toilette)', 'EDP (Eau de Parfum)', 'Parfum', 'Cologne']},
        {'key': 'gender', 'label': 'Kimga', 'type': 'select',
         'choices': ['Erkak', 'Ayol', 'Unisex']},
        {'key': 'notes', 'label': 'Asosiy notalar', 'type': 'text'},
    ],
    'kamera': [
        {'key': 'model', 'label': 'Model', 'type': 'text'},
        {'key': 'resolution', 'label': 'Rezolyutsiya', 'type': 'select',
         'choices': ['1080p (Full HD)', '2K (QHD)', '4K (UHD)']},
        {'key': 'fov', 'label': "Ko'rish burchagi (°)", 'type': 'number', 'min': 0, 'max': 360, 'step': 5},
        {'key': 'wifi', 'label': 'Wi-Fi', 'type': 'bool'},
        {'key': 'night_vision', 'label': "Kechasi ko'rish", 'type': 'bool'},
        {'key': 'storage_type', 'label': 'Xotira turi', 'type': 'select',
         'choices': ['microSD', 'Bulut', 'microSD + Bulut']},
    ],
}

# Default extras if a category has no specific schema
DEFAULT_SCHEMA = [
    {'key': 'model', 'label': 'Model', 'type': 'text'},
]


def get_schema(slug):
    return SCHEMAS.get(slug, DEFAULT_SCHEMA)
