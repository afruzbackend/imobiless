"""Telegram bot xabar yuborish moduli.

Sozlash uchun:
1. @BotFather'ga o'ting → /newbot → botni yarating → TOKEN'ni oling
2. Yaratgan botga /start bosing
3. https://api.telegram.org/bot<TOKEN>/getUpdates ochib CHAT_ID'ni oling
4. .env'ga qo'shing:
   TELEGRAM_BOT_TOKEN=1234567890:ABC...
   TELEGRAM_CHAT_ID=123456789
"""

import logging
from urllib.parse import quote
from urllib.request import Request, urlopen

from django.conf import settings

logger = logging.getLogger(__name__)


def send_message(text, parse_mode='HTML'):
    """Adminga Telegram orqali xabar yuborish. Xato bo'lsa jimgina o'tadi (sayt ishlashiga xalaqit bermasin)."""
    token = getattr(settings, 'TELEGRAM_BOT_TOKEN', '') or ''
    chat_id = getattr(settings, 'TELEGRAM_CHAT_ID', '') or ''
    if not token or not chat_id:
        return False  # sozlanmagan — ovozsiz o'tamiz

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    data = f"chat_id={quote(str(chat_id))}&text={quote(text)}&parse_mode={parse_mode}&disable_web_page_preview=true"
    try:
        req = Request(url, data=data.encode('utf-8'),
                      headers={'Content-Type': 'application/x-www-form-urlencoded'})
        with urlopen(req, timeout=6) as resp:
            return resp.status == 200
    except Exception as e:
        logger.warning("Telegram send failed: %s", e)
        return False


def notify_new_order(order):
    """Yangi buyurtma haqida adminga xabar."""
    lines = [
        f"🛒 <b>Yangi buyurtma #{order.pk}</b>",
        f"👤 <b>Mijoz:</b> {order.full_name}",
        f"📞 <b>Telefon:</b> <a href='tel:{order.phone}'>{order.phone}</a>",
    ]
    if order.address:
        lines.append(f"📍 <b>Manzil:</b> {order.address}")
    if order.note:
        lines.append(f"📝 <b>Izoh:</b> {order.note}")

    lines.append("\n<b>Mahsulotlar:</b>")
    for item in order.items.select_related('product'):
        model = ''
        if item.product and item.product.attributes:
            model = item.product.attributes.get('model', '')
        model_str = f" ({model})" if model else ''
        lines.append(f"• {item.title}{model_str} × {item.qty} = {int(item.total):,} so'm")

    lines.append(f"\n💰 <b>Jami:</b> {int(order.total):,} so'm")
    lines.append(f"💳 <b>To'lov:</b> {order.get_payment_method_display()}")
    return send_message("\n".join(lines))


def notify_new_nasiya(app):
    """Yangi nasiya arizasi haqida adminga xabar."""
    product_line = app.product.title if app.product else '-'
    model = ''
    if app.product and app.product.attributes:
        model = app.product.attributes.get('model', '')
    if model:
        product_line = f"{product_line} ({model})"
    text = (
        f"📆 <b>Yangi nasiya arizasi #{app.pk}</b>\n"
        f"👤 <b>Mijoz:</b> {app.full_name}\n"
        f"📞 <b>Telefon:</b> <a href='tel:{app.phone}'>{app.phone}</a>\n"
        f"📦 <b>Mahsulot:</b> {product_line}\n"
        f"⏱ <b>Muddat:</b> {app.months} oy"
    )
    if app.passport:
        text += f"\n🪪 <b>Passport:</b> {app.passport}"
    if app.note:
        text += f"\n📝 <b>Izoh:</b> {app.note}"
    return send_message(text)
