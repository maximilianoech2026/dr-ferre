from django.conf import settings

from .models import Carrito


def cart_context(request):
    total_items = 0
    total = 0
    carrito_id = request.session.get(settings.CART_SESSION_KEY)
    carrito = None
    if carrito_id:
        carrito = Carrito.objects.filter(id=carrito_id, activo=True).first()
    elif request.user.is_authenticated:
        carrito = Carrito.objects.filter(usuario=request.user, activo=True).first()
    if carrito:
        for item in carrito.items.all():
            total_items += item.cantidad
            total += item.subtotal
    return {
        'carrito_total_items': total_items,
        'carrito_total_monto': total,
    }
