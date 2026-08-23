# telefon.uzb

Gadjet do'koni uchun internet-do'kon: Apple, Dyson, PlayStation, Ray-Ban Meta, Whoop,
atirlar va kameralar. Django 5 + DRF asosida.

## Imkoniyatlar

- 🛍️ Mahsulotlar katalogi (kategoriya, brend, rasm, narx, chegirma)
- 🗂️ 12 kategoriya: iPhone, iPad, MacBook, Apple Watch, AirPods, Dyson, PlayStation,
  Ray-Ban Meta, Whoop, Atirlar, Kameralar, Aksessuarlar
- 🧩 **Dinamik admin forma** — kategoriya tanlanganda faqat kerakli maydonlar chiqadi
  (iPhone → xotira/RAM, Dyson → turi/quvvat/nasadkalar, PS5 → xotira/komplekt/joystik,
  atir → hajm/konsentratsiya/notalar)
- ✂️ **Rasm foni avtomatik olib tashlanadi** (U2-Net) — yuklashda logo bilan kutish oynasi
- 🧊 Sketchfab 3D ko'rish — model yuklanguncha brend loader
- 🔎 Aqlli qidiruv + realtime autocomplete
- 👤 Guest ko'rish; xarid/nasiya uchun ro'yxatdan o'tish shart
- 📧 Email tasdiqlash kodi + parolni tiklash
- 🛒 Savat, checkout, buyurtma, sevimlilar, solishtirish
- 💳 To'lov (demo/mock): Payme, Click, UzCard, Humo
- 📆 Nasiyaga ariza
- 🌗 Monoxrom light/dark rejim (oq-qora, Apple uslubida)
- 📱 Responsive dizayn
- 📊 Boshqaruv paneli (`/im-panel-k9r4/`) — mahsulot, kategoriya, brend, buyurtma, Excel eksport

## Ishga tushirish

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
cp .env.example .env      # SECRET_KEY va SEED_ADMIN_PASSWORD ni to'ldiring
.venv/Scripts/python manage.py migrate
.venv/Scripts/python manage.py seed --reset
.venv/Scripts/python manage.py download_bgmodel    # rasm foni uchun model (~176MB, bir marta)
.venv/Scripts/python manage.py runserver
```

- Sayt: http://127.0.0.1:8000
- Boshqaruv paneli: http://127.0.0.1:8000/im-panel-k9r4/
- Django admin: http://127.0.0.1:8000/boshqaruv/

## Rasm foni avtomatik olib tashlash

Boshqaruv panelida mahsulot rasmi yuklanganda orqa fon avtomatik olib tashlanadi va
shaffof PNG saqlanadi. Asl nusxa `media/products/asl/` da qoladi.

- Model: U2-Net (ONNX), `onnxruntime` orqali ishlaydi — internet talab qilmaydi
- Bir rasmga ~2-5 sekund; shu vaqtda logo bilan kutish oynasi chiqadi
- Model fayli: `models/u2net.onnx` (`python manage.py download_bgmodel` bilan yuklanadi)
- O'chirish: `.env` da `REMBG_ENABLED=False`
- Har bir rasm uchun formada alohida "Orqa fonni avtomatik olib tashlash" belgisi bor

Model topilmasa yoki xato bo'lsa sayt ishlashda davom etadi — rasm asl holida saqlanadi.

**Katalog namuna rasmlari** allaqachon shaffof (`static/img/nobg/*.png`). Qayta yaratish
yoki yangi manba qo'shilganda:

```bash
.venv/Scripts/python manage.py nobg_static
```

Real fotosi bo'lmagan kategoriyalar (Dyson, PlayStation, Whoop, atir, kamera) uchun
`static/img/products/*.svg` — monoxrom shaffof chizmalar avtomatik ko'rsatiladi
(`Product.display_image` → `Category.placeholder_image`).

## Do'kon ma'lumotlari

Telefon, manzil, Instagram, Telegram, ish vaqti — hammasi bitta joyda:
`config/settings.py` → `STORE`. Sayt bo'ylab `{{ store }}` orqali ishlatiladi.

> ⚠️ Hozircha telefon raqami placeholder (`+998 90 000-00-00`). Mijozdan olgach
> `STORE['phones']` va `STORE['phone_labels']` ni yangilang.

## Super Admin

`seed` buyrug'i `.env` dagi `SEED_ADMIN_USERNAME` / `SEED_ADMIN_PASSWORD` bo'yicha
super admin yaratadi. Parol bo'sh bo'lsa admin yaratilmaydi — qo'lda:

```bash
.venv/Scripts/python manage.py createsuperuser
```

> ⚠️ **Production'ga chiqarishdan oldin**: `SECRET_KEY` ni yangilang, `DEBUG=False`,
> `ALLOWED_HOSTS` va `CSRF_TRUSTED_ORIGINS` ni to'ldiring, super admin parolini o'zgartiring.

## Email (tasdiqlash kodi)

Hozircha **dev rejim**: kodlar terminalga (console) chiqadi.
Haqiqiy yuborish uchun `.env` da Gmail App Password kiriting:

```
EMAIL_HOST_USER=<gmail>
EMAIL_HOST_PASSWORD=<Gmail App Password>
```

## Telegram bildirishnoma

Yangi buyurtma haqida adminga xabar. `.env` da:

```
TELEGRAM_BOT_TOKEN=<@BotFather'dan>
TELEGRAM_CHAT_ID=<getUpdates orqali>
```

Token kodda saqlanmaydi — faqat `.env` dan o'qiladi.

## To'lov

Hozircha **demo rejim** (`PAYMENT_MODE=demo`): haqiqiy pul yechilmaydi, buyurtma
"to'landi" deb belgilanadi. Payme/Click kalitlari olingach ulanadi.

## PostgreSQL (ixtiyoriy)

`.env` faylida:

```
DB_ENGINE=postgresql
DB_NAME=telefon_uzb
DB_USER=postgres
DB_PASSWORD=...
DB_HOST=127.0.0.1
DB_PORT=5432
```
va `pip install "psycopg[binary]"`, so'ng `migrate`.

## Struktura

```
config/            — settings (STORE, email, telegram), urls
apps/accounts/     — user, auth, register, verify, forgot/reset
apps/catalog/      — Category, Brand, Product, schemas.py (dinamik maydonlar),
                     imaging.py (fon olib tashlash), qidiruv API
apps/cart/         — session savat (middleware)
apps/orders/       — Order, OrderItem, NasiyaApplication, demo to'lov, telegram
apps/pages/        — home, about, kontakt, sitemap
apps/dashboard/    — boshqaruv paneli
templates/         — barcha HTML (_icons.html — SVG sprite, _loader.html — kutish oynasi)
static/            — css (style.css, dashboard.css), js, logo
models/            — u2net.onnx (git'ga kirmaydi)
```

## API

- `GET /api/suggest/?q=...` — qidiruv autocomplete (JSON)

DRF o'rnatilgan — kelajakda mobil ilova uchun endpointlar qo'shish mumkin.
