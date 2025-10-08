from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

from django.conf import settings
from django.db import transaction

from core.observers import venta_monitor
from core.singleton import ConfiguracionGlobal
from core.utils import generar_codigo
from tienda.models import Producto
from .adapters.sii import SIIAdapter
from .factories.document_factory import DocumentoFactory
from .models import Carrito, CarritoItem, Cliente, LogAccion, MovimientoInventario, Orden, OrdenItem
from .taxes import split_iva_from_gross


@dataclass
class CarritoResumen:
    items: List[Dict]
    total_items: int
    subtotal: int
    iva: int
    total: int


def _obtener_session_key(request) -> str:
    if not request.session.session_key:
        request.session.save()
    return request.session.session_key


def obtener_carrito(request) -> Carrito:
    session_key = _obtener_session_key(request)
    carrito_id = request.session.get(settings.CART_SESSION_KEY)
    carrito = None
    if carrito_id:
        carrito = Carrito.objects.filter(id=carrito_id, activo=True).first()
    if request.user.is_authenticated:
        carrito = carrito or Carrito.objects.filter(usuario=request.user, activo=True).first()
    if not carrito:
        carrito = Carrito.objects.create(
            usuario=request.user if request.user.is_authenticated else None,
            session_key=session_key,
        )
    elif carrito.usuario is None and request.user.is_authenticated:
        carrito.usuario = request.user
        carrito.save(update_fields=['usuario'])
    request.session[settings.CART_SESSION_KEY] = carrito.id
    return carrito


def _carrito_dict(carrito: Carrito) -> Dict:
    items = []
    total_bruto = 0
    for item in carrito.items.select_related('producto'):
        total_bruto += item.subtotal
        items.append({
            'id': item.id,
            'producto_id': item.producto_id,
            'nombre': item.producto.nombre,
            'precio': item.precio_unitario,
            'cantidad': item.cantidad,
            'subtotal': item.subtotal,
            'imagen': item.producto.imagen.url if item.producto.imagen else '',
        })
    neto, iva = split_iva_from_gross(total_bruto)
    return {
        'items': items,
        'subtotal': neto,
        'iva': iva,
        'total': total_bruto,
        'total_items': sum(i['cantidad'] for i in items),
    }


def resumen_carrito(carrito: Carrito) -> CarritoResumen:
    data = _carrito_dict(carrito)
    return CarritoResumen(
        items=data['items'],
        total_items=data['total_items'],
        subtotal=data['subtotal'],
        iva=data['iva'],
        total=data['total'],
    )


def _obtener_cliente_para_usuario(user) -> Cliente | None:
    if not getattr(user, 'is_authenticated', False):
        return None
    cliente = Cliente.objects.filter(user=user).first()
    if cliente:
        return cliente
    nombre = user.first_name or user.username
    apellido = user.last_name or ''
    rut = getattr(user, 'perfil', None)
    rut_value = getattr(rut, 'rut', '') if rut else ''
    cliente = Cliente.objects.create(
        user=user,
        nombre=nombre or 'Cliente',
        apellido=apellido,
        rut=rut_value or f'RUT-{user.id}',
        email=user.email or '',
        telefono=getattr(rut, 'telefono', '') if rut else '',
        direccion='',
    )
    return cliente


def agregar_producto_a_carrito(carrito: Carrito, producto: Producto, cantidad: int = 1) -> CarritoResumen:
    item, creado = CarritoItem.objects.get_or_create(
        carrito=carrito,
        producto=producto,
        defaults={'cantidad': cantidad, 'precio_unitario': producto.precio_clp},
    )
    if not creado:
        item.cantidad += cantidad
        item.precio_unitario = producto.precio_clp
        item.save(update_fields=['cantidad', 'precio_unitario', 'actualizado'])
    return resumen_carrito(carrito)


def actualizar_item_carrito(carrito: Carrito, producto: Producto, cantidad: int) -> CarritoResumen:
    item = CarritoItem.objects.filter(carrito=carrito, producto=producto).first()
    if not item:
        return resumen_carrito(carrito)
    if cantidad <= 0:
        item.delete()
    else:
        item.cantidad = cantidad
        item.save(update_fields=['cantidad', 'actualizado'])
    return resumen_carrito(carrito)


def eliminar_item_carrito(carrito: Carrito, producto: Producto) -> CarritoResumen:
    CarritoItem.objects.filter(carrito=carrito, producto=producto).delete()
    return resumen_carrito(carrito)


def limpiar_carrito(carrito: Carrito):
    carrito.items.all().delete()


def crear_orden_desde_carrito(
    carrito: Carrito,
    usuario,
    tipo_doc: str = 'BOLETA',
    notas: str = '',
    comprador: dict | None = None,
) -> Orden:
    config = ConfiguracionGlobal()
    iva_rate = config.obtener_iva()
    cliente = None
    if comprador:
        direccion = ''
        if comprador.get('envio') == 'despacho':
            direccion = ', '.join(filter(None, [
                comprador.get('direccion'),
                comprador.get('comuna'),
                comprador.get('region'),
            ]))
        defaults = {
            'nombre': comprador.get('nombres', ''),
            'apellido': comprador.get('apellidos', ''),
            'email': comprador.get('correo', ''),
            'telefono': comprador.get('telefono', ''),
            'direccion': direccion or '',
        }
        if getattr(usuario, 'is_authenticated', False):
            defaults['user'] = usuario
        rut = comprador.get('rut')
        if rut:
            cliente, _ = Cliente.objects.update_or_create(rut=rut, defaults=defaults)
        else:
            cliente = Cliente.objects.create(**defaults)
    if cliente is None:
        cliente = _obtener_cliente_para_usuario(usuario)
    with transaction.atomic():
        orden = Orden.objects.create(
            usuario_cliente=usuario if getattr(usuario, 'is_authenticated', False) else None,
            cliente=cliente,
            carrito=carrito,
            codigo=generar_codigo('V'),
            tipo_doc=tipo_doc,
            neto=0,
            iva=0,
            total=0,
            notas=notas,
            atendido_por=usuario if getattr(usuario, 'perfil', None) and getattr(usuario.perfil, 'rol', '') in {settings.ROLE_ADMIN, settings.ROLE_VENDEDOR} else None,
        )
        for item in carrito.items.select_related('producto'):
            OrdenItem.objects.create(
                orden=orden,
                producto=item.producto,
                cantidad=item.cantidad,
                precio_unitario=item.precio_unitario,
            )
            item.producto.stock_actual = max(0, item.producto.stock_actual - item.cantidad)
            item.producto.save(update_fields=['stock_actual'])
            MovimientoInventario.objects.create(
                producto=item.producto,
                tipo='SALIDA',
                cantidad=item.cantidad * -1,
                motivo=f'Venta orden {orden.codigo}',
                orden=orden,
                usuario=usuario if getattr(usuario, 'is_authenticated', False) else None,
            )
        orden.calcular_totales()
        orden.save(update_fields=['neto', 'iva', 'total'])
        LogAccion.objects.create(
            usuario=usuario if getattr(usuario, 'is_authenticated', False) else None,
            accion='VENTA',
            detalle=f'Orden {orden.codigo} creada',
        )
        limpiar_carrito(carrito)
        carrito.activo = False
        carrito.save(update_fields=['activo'])
        DocumentoFactory().emitir(orden, iva_rate)
        SIIAdapter().enviar_documento(orden)
        venta_monitor.notify(orden=orden)
    return orden


def carrito_json_response(carrito: Carrito) -> Dict:
    return _carrito_dict(carrito)

def crear_orden_desde_items(items: List[Dict], usuario, cliente=None, usuario_cliente=None, tipo_doc: str = 'BOLETA', notas: str = '') -> Orden:
    if not items:
        raise ValueError('Se requieren productos para generar la orden.')
    with transaction.atomic():
        orden = Orden.objects.create(
            usuario_cliente=usuario_cliente,
            cliente=cliente,
            codigo=generar_codigo('BO'),
            tipo_doc=tipo_doc,
            neto=0,
            iva=0,
            total=0,
            notas=notas,
            atendido_por=usuario if getattr(usuario, 'is_authenticated', False) else None,
        )
        total_bruto = 0
        for item in items:
            producto = Producto.objects.select_for_update().get(pk=item['producto_id'])
            cantidad = int(item['cantidad'])
            precio = producto.precio_clp
            OrdenItem.objects.create(
                orden=orden,
                producto=producto,
                cantidad=cantidad,
                precio_unitario=precio,
            )
            total_bruto += precio * cantidad
            producto.stock_actual = max(0, producto.stock_actual - cantidad)
            producto.save(update_fields=['stock_actual'])
            MovimientoInventario.objects.create(
                producto=producto,
                tipo='SALIDA',
                cantidad=cantidad * -1,
                motivo=f'Venta backoffice {orden.codigo}',
                orden=orden,
                usuario=usuario if getattr(usuario, 'is_authenticated', False) else None,
            )
        neto, iva = split_iva_from_gross(total_bruto)
        orden.neto = neto
        orden.iva = iva
        orden.total = total_bruto
        orden.save(update_fields=['neto', 'iva', 'total'])
        LogAccion.objects.create(
            usuario=usuario if getattr(usuario, 'is_authenticated', False) else None,
            accion='VENTA_BACKOFFICE',
            detalle=f'Orden {orden.codigo} creada desde backoffice',
        )
        venta_monitor.notify(orden=orden)
    return orden

