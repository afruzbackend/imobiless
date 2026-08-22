"""
Mahsulot rasmlarining orqa fonini avtomatik olib tashlash.

U2-Net segmentatsiya modeli to'g'ridan-to'g'ri onnxruntime orqali ishlatiladi
(rembg kutubxonasi emas — u numba/pymatting'ga bog'liq va Windows'da ABI
muammolari beradi). Bu yerda faqat onnxruntime + numpy + Pillow kerak.

Foydalanish:
    from .imaging import remove_background
    new_file = remove_background(product_image.image)   # ContentFile yoki None

Model fayli:
    python manage.py download_bgmodel
  yuklab oladi (~176MB) va settings.REMBG_MODEL_PATH ga saqlaydi.
  Model bo'lmasa funksiya None qaytaradi — rasm asl holida saqlanadi.
"""

import io
import logging
import threading

from django.conf import settings
from django.core.files.base import ContentFile

logger = logging.getLogger(__name__)

# U2-Net kirish o'lchami va ImageNet normalizatsiya parametrlari
_INPUT_SIZE = (320, 320)
_MEAN = (0.485, 0.456, 0.406)
_STD = (0.229, 0.224, 0.225)

_session = None
_session_lock = threading.Lock()
_session_failed = False


def is_enabled():
    return getattr(settings, 'REMBG_ENABLED', True)


def model_path():
    from pathlib import Path
    p = getattr(settings, 'REMBG_MODEL_PATH', None)
    return Path(p) if p else Path(settings.BASE_DIR) / 'models' / 'u2net.onnx'


def _get_session():
    """ONNX sessiyasini bir marta yaratadi (thread-safe, lazy)."""
    global _session, _session_failed
    if _session is not None or _session_failed:
        return _session

    with _session_lock:
        if _session is not None or _session_failed:
            return _session
        path = model_path()
        if not path.exists():
            _session_failed = True
            logger.warning(
                'Fon olib tashlash modeli topilmadi: %s — rasmlar asl holida saqlanadi. '
                'Yuklab olish uchun: python manage.py download_bgmodel', path)
            return None
        try:
            import onnxruntime as ort
            opts = ort.SessionOptions()
            opts.log_severity_level = 3
            _session = ort.InferenceSession(
                str(path), providers=['CPUExecutionProvider'], sess_options=opts)
            logger.info('Fon olib tashlash modeli yuklandi: %s', path)
        except Exception:
            _session_failed = True
            logger.warning('ONNX sessiyasi ochilmadi — rasmlar asl holida saqlanadi.',
                           exc_info=True)
    return _session


def _predict_mask(img):
    """RGB rasm uchun 0..255 oraliqdagi alpha maskasini (PIL "L") qaytaradi."""
    import numpy as np
    from PIL import Image

    session = _get_session()
    small = img.convert('RGB').resize(_INPUT_SIZE, Image.LANCZOS)

    arr = np.array(small, dtype=np.float32)
    peak = arr.max()
    arr = arr / peak if peak else arr
    for c in range(3):
        arr[:, :, c] = (arr[:, :, c] - _MEAN[c]) / _STD[c]

    tensor = np.expand_dims(arr.transpose(2, 0, 1), 0).astype(np.float32)
    inp = session.get_inputs()[0].name
    pred = session.run(None, {inp: tensor})[0][:, 0, :, :]

    lo, hi = pred.min(), pred.max()
    pred = (pred - lo) / (hi - lo) if hi > lo else np.zeros_like(pred)

    mask = Image.fromarray((np.squeeze(pred) * 255).astype('uint8'), mode='L')
    return mask.resize(img.size, Image.LANCZOS)


def _clean_alpha(mask):
    """Chekkalardagi yarim-shaffof "tuman"ni tozalaydi."""
    import numpy as np
    from PIL import Image

    a = np.array(mask, dtype=np.int16)
    a[a < 12] = 0        # deyarli shaffof -> to'liq shaffof
    a[a > 243] = 255     # deyarli to'q -> to'liq to'q
    return Image.fromarray(a.astype('uint8'), mode='L')


def _downscale(img, max_side):
    """Katta rasmni ishlovdan oldin kichraytiradi — tezlik va xotira uchun."""
    if max_side and max(img.size) > max_side:
        ratio = max_side / max(img.size)
        return img.resize((max(1, int(img.width * ratio)),
                           max(1, int(img.height * ratio))))
    return img


def remove_background(django_file, filename=None):
    """
    Orqa foni olib tashlangan shaffof PNG'ni ContentFile sifatida qaytaradi.
    Ishlov bermasa (o'chirilgan / model yo'q / xato) — None.
    Hech qachon exception ko'tarmaydi.
    """
    if not is_enabled() or _get_session() is None:
        return None

    try:
        from PIL import Image

        django_file.open('rb')
        raw = django_file.read()
        django_file.seek(0)

        img = Image.open(io.BytesIO(raw))
        img = _downscale(img.convert('RGBA'),
                         getattr(settings, 'REMBG_MAX_SIDE', 1600))

        mask = _clean_alpha(_predict_mask(img))
        out = Image.new('RGBA', img.size)
        out.paste(img, mask=mask)

        buf = io.BytesIO()
        out.save(buf, format='PNG', optimize=True)
        buf.seek(0)

        name = filename or getattr(django_file, 'name', 'image')
        stem = name.rsplit('/', 1)[-1].rsplit('.', 1)[0]
        return ContentFile(buf.read(), name=f'{stem}-nobg.png')

    except Exception:
        logger.warning('Rasm foni olib tashlanmadi (%s) — asl rasm saqlanadi.',
                       getattr(django_file, 'name', '?'), exc_info=True)
        return None
