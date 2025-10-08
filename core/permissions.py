from functools import wraps

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def role_required(*roles):
    """Decorator simple basado en roles definidos en Perfil."""

    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def _wrapped(request, *args, **kwargs):
            perfil = getattr(request.user, 'perfil', None)
            rol_usuario = getattr(perfil, 'rol', None)
            if roles:
                if rol_usuario in roles:
                    return view_func(request, *args, **kwargs)
            else:
                if rol_usuario:
                    return view_func(request, *args, **kwargs)
            if request.user.is_superuser and settings.ROLE_ADMIN in roles:
                return view_func(request, *args, **kwargs)
            raise PermissionDenied('No tienes permisos suficientes.')

        return _wrapped

    return decorator
