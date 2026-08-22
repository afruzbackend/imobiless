from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Order, NasiyaApplication
from .telegram import notify_new_order, notify_new_nasiya


@receiver(post_save, sender=Order)
def _order_created(sender, instance, created, **kwargs):
    # Buyurtma birinchi marta yaratilganda va items qo'shilgan bo'lsa
    if not created:
        return
    # OrderItem'lar buyurtmadan keyin qo'shiladi, shuning uchun on_commit ishlatamiz
    from django.db import transaction

    def _send():
        # items bo'lmasa qayta tekshiraylik
        if instance.items.exists():
            notify_new_order(instance)

    transaction.on_commit(_send)


@receiver(post_save, sender=NasiyaApplication)
def _nasiya_created(sender, instance, created, **kwargs):
    if created:
        from django.db import transaction
        transaction.on_commit(lambda: notify_new_nasiya(instance))
