from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import models
from django.utils import timezone

User = get_user_model()


class Perfil(models.Model):
    user = models.OneToOneField(User, related_name='perfil', on_delete=models.CASCADE)
    rut = models.CharField(max_length=15, unique=True)
    telefono = models.CharField(max_length=20)
    rol = models.CharField(max_length=10, choices=settings.ROLE_CHOICES, default=settings.ROLE_CLIENTE)
    intentos_login = models.PositiveIntegerField(default=0)
    bloqueado_hasta = models.DateTimeField(blank=True, null=True)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Perfil'
        verbose_name_plural = 'Perfiles'

    def __str__(self) -> str:
        return f"Perfil {self.user.get_full_name()}"

    @property
    def esta_bloqueado(self) -> bool:
        return bool(self.bloqueado_hasta and self.bloqueado_hasta > timezone.now())

    def registrar_intento_fallido(self):
        self.intentos_login += 1
        if self.intentos_login >= 3 and self.rol == settings.ROLE_CLIENTE:
            self.bloqueado_hasta = timezone.now() + timezone.timedelta(minutes=15)
        self.save(update_fields=['intentos_login', 'bloqueado_hasta'])

    def resetear_intentos(self):
        self.intentos_login = 0
        self.bloqueado_hasta = None
        self.save(update_fields=['intentos_login', 'bloqueado_hasta'])


def crear_perfil_si_no_existe(user: User):
    defaults = {
        'rut': f'SIN-RUT-{user.pk or "0"}',
        'telefono': '',
        'rol': settings.ROLE_CLIENTE,
    }
    perfil, _ = Perfil.objects.get_or_create(user=user, defaults=defaults)
    return perfil
