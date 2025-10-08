from django.db.models.signals import post_save
from django.dispatch import receiver

from core.observers import stock_monitor
from .models import Producto


@receiver(post_save, sender=Producto)
def notificar_stock_bajo(sender, instance, **kwargs):
    if instance.stock_bajo:
        stock_monitor.notify(producto=instance)
