import json

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_POST

from tienda.models import Producto
from .forms import CheckoutForm
from .data import REGIONES_COMUNAS
from .models import Cliente, Orden
from .services import (
    agregar_producto_a_carrito,
    carrito_json_response,
    crear_orden_desde_carrito,
    eliminar_item_carrito,
    obtener_carrito,
    resumen_carrito,
    actualizar_item_carrito,
)


def _cantidad_valida(valor, default=1, minimo=1):
    try:
        cantidad = int(valor)
    except (TypeError, ValueError):
        cantidad = default
    return max(cantidad, minimo)


def _cargar_payload(request):
    if request.content_type == 'application/json':
        try:
            return json.loads(request.body.decode('utf-8'))
        except (json.JSONDecodeError, UnicodeDecodeError):
            return {}
    return request.POST


def _respuesta_carrito(carrito):
    data = carrito_json_response(carrito)
    return JsonResponse({'ok': True, 'carrito': data})


@require_POST
def carrito_agregar(request):
    data = _cargar_payload(request)
    producto_id = data.get('producto_id')
    cantidad = _cantidad_valida(data.get('cantidad', 1))
    producto = get_object_or_404(Producto, id=producto_id, activo=True)
    carrito = obtener_carrito(request)
    agregar_producto_a_carrito(carrito, producto, cantidad)
    return _respuesta_carrito(carrito)


@require_POST
def carrito_actualizar(request):
    data = _cargar_payload(request)
    producto_id = data.get('producto_id')
    cantidad = _cantidad_valida(data.get('cantidad', 1), minimo=0)
    producto = get_object_or_404(Producto, id=producto_id, activo=True)
    carrito = obtener_carrito(request)
    actualizar_item_carrito(carrito, producto, cantidad)
    return _respuesta_carrito(carrito)


@require_POST
def carrito_eliminar(request):
    data = _cargar_payload(request)
    producto_id = data.get('producto_id')
    producto = get_object_or_404(Producto, id=producto_id, activo=True)
    carrito = obtener_carrito(request)
    eliminar_item_carrito(carrito, producto)
    return _respuesta_carrito(carrito)


@require_GET
def carrito_resumen(request):
    carrito = obtener_carrito(request)
    return _respuesta_carrito(carrito)


def checkout(request):
    carrito = obtener_carrito(request)
    resumen = resumen_carrito(carrito)
    if resumen.total_items == 0:
        messages.info(request, 'Tu carrito esta vacio.')
        return redirect('tienda:home')

    initial = {}
    if request.user.is_authenticated:
        initial['nombres'] = request.user.first_name or request.user.username
        initial['apellidos'] = request.user.last_name or ''
        initial['correo'] = request.user.email or ''
        cliente_existente = Cliente.objects.filter(user=request.user).first()
        if cliente_existente:
            initial.update({
                'nombres': cliente_existente.nombre or initial.get('nombres', ''),
                'apellidos': cliente_existente.apellido or initial.get('apellidos', ''),
                'rut': cliente_existente.rut,
                'telefono': cliente_existente.telefono,
                'direccion': cliente_existente.direccion,
            })

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
    else:
        form = CheckoutForm(initial=initial)

    if form.is_valid():
        comprador = {
            'nombres': form.cleaned_data['nombres'],
            'apellidos': form.cleaned_data['apellidos'],
            'rut': form.cleaned_data['rut'],
            'correo': form.cleaned_data['correo'],
            'telefono': form.cleaned_data['telefono'],
            'envio': form.cleaned_data['envio'],
            'direccion': form.cleaned_data.get('direccion', ''),
            'region': form.cleaned_data.get('region', ''),
            'comuna': form.cleaned_data.get('comuna', ''),
            'pago': form.cleaned_data['pago'],
        }
        notas_detalle = []
        if comprador['envio'] == 'despacho':
            destino = ', '.join(filter(None, [comprador['direccion'], comprador.get('comuna'), comprador.get('region')]))
            notas_detalle.append(f'Despacho a: {destino}')
        else:
            notas_detalle.append('Retiro en tienda')
        notas_detalle.append(f"Pago: {comprador['pago'].capitalize()}")
        if form.cleaned_data['notas']:
            notas_detalle.append(form.cleaned_data['notas'])
        notas_texto = ' | '.join(notas_detalle)

        orden = crear_orden_desde_carrito(
            carrito=carrito,
            usuario=request.user if request.user.is_authenticated else None,
            tipo_doc=form.cleaned_data['tipo_doc'],
            notas=notas_texto,
            comprador=comprador,
        )
        messages.success(request, f'Orden {orden.codigo} generada correctamente.')
        if request.user.is_authenticated:
            return redirect('ventas:orden_detalle', codigo=orden.codigo)
        return redirect('tienda:home')

    return render(
        request,
        'ventas/checkout.html',
        {
            'resumen': resumen,
            'form': form,
            'regiones_json': json.dumps(REGIONES_COMUNAS),
        },
    )

@login_required
def orden_detalle(request, codigo):
    orden = get_object_or_404(Orden, codigo=codigo, usuario_cliente=request.user)
    return render(request, 'ventas/orden_detalle.html', {'orden': orden})


@login_required
def historial_ordenes(request):
    ordenes = Orden.objects.filter(usuario_cliente=request.user).order_by('-creada_en')
    return render(request, 'ventas/historial.html', {'ordenes': ordenes})


