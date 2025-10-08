from __future__ import annotations

from datetime import datetime

from django.contrib import messages
from django.contrib.auth.decorators import permission_required
from django.core.paginator import Paginator
from django.db import models, transaction
from django.db.models import ExpressionWrapper, F, IntegerField, Q, Sum
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from tienda.models import Categoria, Producto
from ventas.models import Cliente, MovimientoInventario, Orden, OrdenItem
from ventas.reports import generar_reporte_diario
from ventas.services import crear_orden_desde_items
from .forms import CategoriaForm, ClienteForm, OrdenBackofficeForm, ProductoForm


@permission_required('tienda.view_producto', raise_exception=True)
@permission_required('ventas.view_orden', raise_exception=True)
def dashboard(request):
    productos_total = Producto.objects.count()
    productos_stock_bajo = Producto.objects.filter(stock_actual__lte=models.F('stock_minimo')).count()
    ordenes_hoy = Orden.objects.filter(creada_en__date=timezone.now().date())
    ventas_totales = ordenes_hoy.filter(estado='PAGADA').aggregate(total=Sum('total'))['total'] or 0
    ordenes_recientes = Orden.objects.select_related('cliente').order_by('-creada_en')[:8]
    return render(
        request,
        'backoffice/dashboard.html',
        {
            'productos_total': productos_total,
            'productos_stock_bajo': productos_stock_bajo,
            'ventas_hoy': ventas_totales,
            'ordenes_recientes': ordenes_recientes,
        },
    )


@permission_required('tienda.view_producto', raise_exception=True)
def productos_list(request):
    qs = Producto.objects.select_related('categoria').all()
    termino = request.GET.get('q', '').strip()
    categoria_slug = request.GET.get('categoria')
    activo = request.GET.get('activo')
    if termino:
        qs = qs.filter(Q(nombre__icontains=termino) | Q(sku__icontains=termino))
    if categoria_slug:
        qs = qs.filter(categoria__slug=categoria_slug)
    if activo in {'true', 'false'}:
        qs = qs.filter(activo=(activo == 'true'))
    paginator = Paginator(qs.order_by('nombre'), 20)
    page = request.GET.get('page')
    productos = paginator.get_page(page)
    categorias = Categoria.objects.filter(activa=True)
    return render(
        request,
        'backoffice/productos_list.html',
        {
            'productos': productos,
            'categorias': categorias,
            'termino': termino,
            'categoria_slug': categoria_slug,
            'activo': activo,
        },
    )


@permission_required('tienda.add_producto', raise_exception=True)
def producto_crear(request):
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES)
        if form.is_valid():
            producto = form.save()
            messages.success(request, f'Producto {producto.nombre} creado correctamente.')
            return redirect('backoffice:productos_list')
    else:
        form = ProductoForm()
    return render(request, 'backoffice/producto_form.html', {'form': form, 'titulo': 'Nuevo producto'})


@permission_required('tienda.change_producto', raise_exception=True)
def producto_editar(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    stock_anterior = producto.stock_actual
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES, instance=producto)
        if form.is_valid():
            producto = form.save()
            if producto.stock_actual != stock_anterior:
                MovimientoInventario.objects.create(
                    producto=producto,
                    tipo='AJUSTE',
                    cantidad=producto.stock_actual - stock_anterior,
                    motivo='Ajuste manual desde Back Office',
                    usuario=request.user,
                )
            messages.success(request, 'Producto actualizado correctamente.')
            return redirect('backoffice:productos_list')
    else:
        form = ProductoForm(instance=producto)
    return render(request, 'backoffice/producto_form.html', {'form': form, 'producto': producto, 'titulo': 'Editar producto'})


@permission_required('tienda.delete_producto', raise_exception=True)
def producto_eliminar(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        nombre = producto.nombre
        producto.delete()
        messages.success(request, f'Producto {nombre} eliminado.')
        return redirect('backoffice:productos_list')
    return render(request, 'backoffice/confirm_delete.html', {'obj': producto, 'volver': 'backoffice:productos_list'})


@permission_required('tienda.view_categoria', raise_exception=True)
def categorias_list(request):
    qs = Categoria.objects.all()
    termino = request.GET.get('q', '').strip()
    if termino:
        qs = qs.filter(nombre__icontains=termino)
    paginator = Paginator(qs.order_by('nombre'), 20)
    categorias = paginator.get_page(request.GET.get('page'))
    return render(request, 'backoffice/categorias_list.html', {'categorias': categorias, 'termino': termino})


@permission_required('tienda.add_categoria', raise_exception=True)
def categoria_crear(request):
    if request.method == 'POST':
        form = CategoriaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Categoría creada correctamente.')
            return redirect('backoffice:categorias_list')
    else:
        form = CategoriaForm()
    return render(request, 'backoffice/categoria_form.html', {'form': form, 'titulo': 'Nueva categoria'})


@permission_required('tienda.change_categoria', raise_exception=True)
def categoria_editar(request, pk):
    categoria = get_object_or_404(Categoria, pk=pk)
    if request.method == 'POST':
        form = CategoriaForm(request.POST, instance=categoria)
        if form.is_valid():
            form.save()
            messages.success(request, 'Categoría actualizada correctamente.')
            return redirect('backoffice:categorias_list')
    else:
        form = CategoriaForm(instance=categoria)
    return render(request, 'backoffice/categoria_form.html', {'form': form, 'titulo': 'Editar categoria'})


@permission_required('tienda.delete_categoria', raise_exception=True)
def categoria_eliminar(request, pk):
    categoria = get_object_or_404(Categoria, pk=pk)
    if request.method == 'POST':
        nombre = categoria.nombre
        categoria.delete()
        messages.success(request, f'Categoría {nombre} eliminada.')
        return redirect('backoffice:categorias_list')
    return render(request, 'backoffice/confirm_delete.html', {'obj': categoria, 'volver': 'backoffice:categorias_list'})


@permission_required('ventas.view_cliente', raise_exception=True)
def clientes_list(request):
    qs = Cliente.objects.all()
    termino = request.GET.get('q', '').strip()
    if termino:
        qs = qs.filter(
            Q(nombre__icontains=termino)
            | Q(apellido__icontains=termino)
            | Q(rut__icontains=termino)
            | Q(email__icontains=termino)
        )
    paginator = Paginator(qs.order_by('nombre', 'apellido'), 25)
    clientes = paginator.get_page(request.GET.get('page'))
    return render(request, 'backoffice/clientes_list.html', {'clientes': clientes, 'termino': termino})


@permission_required('ventas.add_cliente', raise_exception=True)
def cliente_crear(request):
    if request.method == 'POST':
        form = ClienteForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente registrado correctamente.')
            return redirect('backoffice:clientes_list')
    else:
        form = ClienteForm()
    return render(request, 'backoffice/cliente_form.html', {'form': form, 'titulo': 'Nuevo cliente'})


@permission_required('ventas.change_cliente', raise_exception=True)
def cliente_editar(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    if request.method == 'POST':
        form = ClienteForm(request.POST, instance=cliente)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente actualizado correctamente.')
            return redirect('backoffice:clientes_list')
    else:
        form = ClienteForm(instance=cliente)
    return render(request, 'backoffice/cliente_form.html', {'form': form, 'titulo': 'Editar cliente'})


@permission_required('ventas.delete_cliente', raise_exception=True)
def cliente_eliminar(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    if request.method == 'POST':
        nombre = str(cliente)
        cliente.delete()
        messages.success(request, f'Cliente {nombre} eliminado.')
        return redirect('backoffice:clientes_list')
    return render(request, 'backoffice/confirm_delete.html', {'obj': cliente, 'volver': 'backoffice:clientes_list'})


@permission_required('ventas.view_orden', raise_exception=True)
def ordenes_list(request):
    qs = Orden.objects.select_related('cliente', 'usuario_cliente', 'atendido_por').order_by('-creada_en')
    estado = request.GET.get('estado')
    fecha_desde = request.GET.get('desde')
    fecha_hasta = request.GET.get('hasta')
    termino = request.GET.get('q', '').strip()

    if estado:
        qs = qs.filter(estado=estado)
    if termino:
        qs = qs.filter(Q(codigo__icontains=termino) | Q(cliente__nombre__icontains=termino) | Q(cliente__apellido__icontains=termino))
    try:
        if fecha_desde:
            qs = qs.filter(creada_en__date__gte=datetime.strptime(fecha_desde, '%Y-%m-%d').date())
        if fecha_hasta:
            qs = qs.filter(creada_en__date__lte=datetime.strptime(fecha_hasta, '%Y-%m-%d').date())
    except ValueError:
        messages.warning(request, 'Formato de fecha inválido, use YYYY-MM-DD.')

    paginator = Paginator(qs, 25)
    ordenes = paginator.get_page(request.GET.get('page'))
    total_dia = Orden.objects.filter(creada_en__date=timezone.now().date()).aggregate(total=Sum('total'))['total'] or 0
    return render(
        request,
        'backoffice/ordenes_list.html',
        {
            'ordenes': ordenes,
            'estado': estado,
            'fecha_desde': fecha_desde,
            'fecha_hasta': fecha_hasta,
            'termino': termino,
            'total_dia': total_dia,
        },
    )


@permission_required('ventas.view_orden', raise_exception=True)
def orden_detalle(request, codigo):
    orden = get_object_or_404(Orden.objects.select_related('cliente', 'usuario_cliente', 'atendido_por'), codigo=codigo)
    return render(request, 'backoffice/orden_detalle.html', {'orden': orden})


@permission_required('ventas.change_orden', raise_exception=True)
def orden_cancelar(request, codigo):
    orden = get_object_or_404(Orden.objects.select_related('cliente'), codigo=codigo)
    if orden.estado == 'CANCELADA':
        messages.info(request, 'La orden ya se encuentra cancelada.')
        return redirect('backoffice:orden_detalle', codigo=orden.codigo)
    if request.method == 'POST':
        with transaction.atomic():
            for item in orden.items.select_related('producto'):
                producto = item.producto
                producto.stock_actual += item.cantidad
                producto.save(update_fields=['stock_actual'])
                MovimientoInventario.objects.create(
                    producto=producto,
                    tipo='AJUSTE',
                    cantidad=item.cantidad,
                    motivo=f'Retorno por cancelacion orden {orden.codigo}',
                    orden=orden,
                    usuario=request.user,
                )
            orden.estado = 'CANCELADA'
            orden.actualizada_en = timezone.now()
            orden.save(update_fields=['estado', 'actualizada_en'])
        messages.success(request, 'Orden cancelada y stock revertido.')
        return redirect('backoffice:orden_detalle', codigo=orden.codigo)
    return render(request, 'backoffice/confirm_cancel.html', {'orden': orden})


@permission_required('ventas.add_orden', raise_exception=True)
def orden_crear(request):
    if request.method == 'POST':
        form = OrdenBackofficeForm(request.POST)
        if form.is_valid():
            items = [
                {'producto_id': item['producto'], 'cantidad': item['cantidad']}
                for item in form.cleaned_data['items']
            ]
            orden = crear_orden_desde_items(
                items=items,
                usuario=request.user,
                cliente=form.cleaned_data.get('cliente'),
                usuario_cliente=form.cleaned_data.get('usuario_cliente'),
                tipo_doc=form.cleaned_data['tipo_doc'],
                notas=form.cleaned_data['notas'],
            )
            if form.cleaned_data.get('estado') and form.cleaned_data['estado'] != orden.estado:
                orden.estado = form.cleaned_data['estado']
                orden.save(update_fields=['estado'])
            messages.success(request, f'Orden {orden.codigo} generada correctamente.')
            return redirect('backoffice:orden_detalle', codigo=orden.codigo)
    else:
        form = OrdenBackofficeForm()
        form.fields['items'].initial = '[]'
    productos = Producto.objects.filter(activo=True).order_by('nombre')
    clientes = Cliente.objects.order_by('nombre', 'apellido')
    return render(
        request,
        'backoffice/orden_crear.html',
        {
            'form': form,
            'productos': productos,
            'clientes': clientes,
        },
    )


@permission_required('ventas.view_orden', raise_exception=True)
def reportes_diarios(request):
    fecha = request.GET.get('fecha')
    try:
        fecha_dt = datetime.strptime(fecha, '%Y-%m-%d').date() if fecha else timezone.now().date()
    except ValueError:
        fecha_dt = timezone.now().date()
        messages.warning(request, 'Formato de fecha inválido, usando fecha actual.')
    ordenes = Orden.objects.filter(creada_en__date=fecha_dt)
    resumen = {
        'total_ordenes': ordenes.count(),
        'neto': ordenes.aggregate(total=Sum('neto'))['total'] or 0,
        'iva': ordenes.aggregate(total=Sum('iva'))['total'] or 0,
        'total': ordenes.aggregate(total=Sum('total'))['total'] or 0,
        'canceladas': ordenes.filter(estado='CANCELADA').count(),
        'top': (
            OrdenItem.objects.filter(orden__in=ordenes)
            .annotate(
                subtotal=ExpressionWrapper(
                    F('cantidad') * F('precio_unitario'),
                    output_field=IntegerField(),
                )
            )
            .values('producto__nombre')
            .annotate(
                cantidad=Sum('cantidad'),
                monto=Sum('subtotal'),
            )
            .order_by('-cantidad')[:5]
        ),
        'ordenes': ordenes.select_related('cliente')[:50],
    }
    return render(request, 'backoffice/reportes_diarios.html', {'resumen': resumen, 'fecha': fecha_dt})


@permission_required('ventas.view_orden', raise_exception=True)
def reporte_diario_csv(request):
    fecha = request.GET.get('fecha')
    try:
        fecha_dt = datetime.strptime(fecha, '%Y-%m-%d').date() if fecha else timezone.now().date()
    except ValueError:
        fecha_dt = timezone.now().date()
    csv_data = generar_reporte_diario(fecha_dt)
    response = HttpResponse(csv_data, content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="reporte_diario_{fecha_dt.isoformat()}.csv"'
    return response













