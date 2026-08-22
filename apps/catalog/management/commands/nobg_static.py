"""
Katalog uchun statik mahsulot fotolarining fonini olib tashlaydi (U2-Net).

    python manage.py nobg_static

Manba rasmlar (lokal fayl yoki Apple CDN URL) → shaffof PNG → static/img/nobg/.
Natijalar seed.py dagi IMG dict tomonidan ishlatiladi. Model kerak:
    python manage.py download_bgmodel
"""

import io
import urllib.request
from pathlib import Path

from django.conf import settings
from django.core.files.base import File
from django.core.management.base import BaseCommand, CommandError

CDN = 'https://store.storeimages.cdn-apple.com/8756/as-images.apple.com/is/'

# (chiqish nomi, manba: BASE_DIR ga nisbatan lokal yo'l yoki to'liq URL)
JOBS = [
    ('iphone15promax', 'static/img/iphones/iphone15promax.webp'),
    ('iphone15',       'static/img/iphones/iphone15.jpg'),
    ('iphone14pro',    'static/img/iphones/iphone14pro.jpg'),
    ('iphone14',       'static/img/iphones/iphone14.jpg'),
    ('iphone13',       'static/img/iphones/iphone13.webp'),
    ('ipad11m4',       'static/img/ipad11m4.webp'),
    ('ipad11m2',       'static/img/ipad11m2.png'),
    ('ipad10',         'static/img/ipad10.webp'),
    ('applewatch9',    'static/img/applewatch9.jpg'),
    ('applewatchse',   'static/img/applewatchse.webp'),
    ('applewatch249mm','static/img/applewatch249mm.webp'),
    ('airpodspro2',    'static/img/airpodspro2.webp'),
    ('appleadapter',   'static/img/appleadapter.webp'),
    ('mbp14',   CDN + 'mbp14-spaceblack-select-202410?wid=904&hei=840&fmt=jpeg&qlt=90&.v=1729264981617'),
    ('mba13',   CDN + 'mba13-midnight-select-202402?wid=904&hei=840&fmt=jpeg&qlt=90&.v=1708367688034'),
    ('airpods4',   CDN + 'MXP63?wid=940&hei=1112&fmt=png-alpha&.v=1724041669550'),
    ('airpodsmax', CDN + 'MGYJ3?wid=940&hei=1112&fmt=png-alpha&.v=1633623894000'),
    ('magsafe',    CDN + 'MX6X3?wid=940&hei=1112&fmt=png-alpha&.v=1693949471000'),
]


class Command(BaseCommand):
    help = 'Statik mahsulot fotolarining fonini olib tashlab static/img/nobg/ ga saqlaydi.'

    def add_arguments(self, parser):
        parser.add_argument('--force', action='store_true',
                            help='Mavjud PNG ustiga qayta yozadi')

    def handle(self, *args, **options):
        from apps.catalog.imaging import remove_background, _get_session

        if _get_session() is None:
            raise CommandError('U2-Net modeli topilmadi. Avval: python manage.py download_bgmodel')

        base = Path(settings.BASE_DIR)
        out_dir = base / 'static' / 'img' / 'nobg'
        out_dir.mkdir(parents=True, exist_ok=True)

        ok = skip = fail = 0
        for name, src in JOBS:
            dest = out_dir / f'{name}.png'
            if dest.exists() and not options['force']:
                skip += 1
                continue
            try:
                raw = self._load(src, base)
                result = remove_background(File(io.BytesIO(raw), name=f'{name}.png'),
                                           filename=f'{name}.png')
                if result is None:
                    fail += 1
                    self.stdout.write(self.style.WARNING(f'  {name}: ishlov berilmadi'))
                    continue
                dest.write_bytes(result.read())
                ok += 1
                self.stdout.write(self.style.SUCCESS(
                    f'  {name}.png ({dest.stat().st_size // 1024} KB)'))
            except Exception as exc:
                fail += 1
                self.stdout.write(self.style.WARNING(f'  {name}: {exc}'))

        self.stdout.write(self.style.SUCCESS(
            f'Tayyor: {ok} yangi, {skip} mavjud, {fail} xato. Papka: {out_dir}'))

    @staticmethod
    def _load(src, base):
        if src.startswith('http'):
            req = urllib.request.Request(src, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read()
        return (base / src).read_bytes()
