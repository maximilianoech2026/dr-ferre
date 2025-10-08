from django.shortcuts import redirect, render


def redireccion(request):
    if not request.user.is_authenticated:
        return redirect('tienda:home')
    if request.user.is_superuser or (
        request.user.has_perm('tienda.view_producto') and request.user.has_perm('ventas.view_orden')
    ):
        return redirect('backoffice:dashboard')
    return redirect('tienda:home')


def error_403(request, exception, template_name='errors/403.html'):
    return render(request, template_name, status=403)
