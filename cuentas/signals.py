from django.contrib.auth import get_user_model
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import crear_perfil_si_no_existe

User = get_user_model()


@receiver(post_save, sender=User)
def crear_perfil_post_save(sender, instance, created, **kwargs):
    if created:
        crear_perfil_si_no_existe(instance)
