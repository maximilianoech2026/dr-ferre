from django.shortcuts import redirect
from django.contrib import messages
from django.utils import timezone


class PerfilBloqueadoMiddleware:
    """Impide acceso a clientes bloqueados por intentos fallidos."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, 'user', None)
        if user is not None and user.is_authenticated:
            perfil = getattr(user, 'perfil', None)
            if perfil and perfil.rol == 'CLIENTE' and perfil.bloqueado_hasta:
                if perfil.bloqueado_hasta > timezone.now():
                    if request.path not in ('/cuentas/desbloqueo/', '/cuentas/logout/'):
                        messages.warning(request, 'Tu cuenta esta temporalmente bloqueada.')
                        return redirect('cuentas:desbloqueo')
        response = self.get_response(request)
        return response
