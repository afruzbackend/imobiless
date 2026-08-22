"""
Fon olib tashlash uchun U2-Net ONNX modelini yuklab oladi.

    python manage.py download_bgmodel

Model rembg loyihasining rasmiy GitHub relizidan olinadi (~176MB) va
settings.REMBG_MODEL_PATH (default: BASE_DIR/models/u2net.onnx) ga saqlanadi.
MD5 tekshiruvi bajariladi — mos kelmasa fayl o'chiriladi.
"""

import hashlib
import shutil
import sys
import urllib.request

from django.core.management.base import BaseCommand, CommandError

from apps.catalog.imaging import model_path

URL = 'https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2net.onnx'
MD5 = '60024c5c889badc19c04ad937298a77b'
SIZE_MB = 176


class Command(BaseCommand):
    help = 'U2-Net ONNX modelini yuklab oladi (rasm foni uchun, ~176MB).'

    def add_arguments(self, parser):
        parser.add_argument('--force', action='store_true',
                            help='Model mavjud bo\'lsa ham qayta yuklab oladi')

    def handle(self, *args, **options):
        dest = model_path()

        if dest.exists() and not options['force']:
            self.stdout.write(self.style.SUCCESS(
                f'Model allaqachon mavjud: {dest} '
                f'({dest.stat().st_size / 1024 / 1024:.0f}MB). '
                f'Qayta yuklash uchun --force.'))
            return

        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_suffix('.part')

        self.stdout.write(f'Yuklab olinmoqda (~{SIZE_MB}MB): {URL}')
        try:
            with urllib.request.urlopen(URL) as resp, tmp.open('wb') as out:
                total = int(resp.headers.get('Content-Length') or 0)
                done = 0
                while chunk := resp.read(1024 * 256):
                    out.write(chunk)
                    done += len(chunk)
                    if total:
                        pct = done * 100 // total
                        sys.stdout.write(f'\r  {pct}%  ({done // 1024 // 1024}MB)')
                        sys.stdout.flush()
            sys.stdout.write('\n')
        except Exception as exc:
            tmp.unlink(missing_ok=True)
            raise CommandError(f'Yuklab olinmadi: {exc}')

        digest = hashlib.md5(tmp.read_bytes()).hexdigest()
        if digest != MD5:
            tmp.unlink(missing_ok=True)
            raise CommandError(
                f'MD5 mos kelmadi (kutilgan {MD5}, olingan {digest}) — fayl o\'chirildi.')

        shutil.move(str(tmp), str(dest))
        self.stdout.write(self.style.SUCCESS(
            f'Model saqlandi: {dest} ({dest.stat().st_size / 1024 / 1024:.0f}MB)'))
