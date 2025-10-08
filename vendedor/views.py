from datetime import datetime

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import permission_required
from django.db import models
from django.db.models import Sum
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from cuentas.models import Perfil
from tienda.models import Producto
from ventas.models import MovimientoInventario, Orden
from ventas.reports import generar_reporte_diario
from .forms import OrdenEstadoForm, ProductoForm


@permission_required('tienda.view_producto', raise_exception=True)
@permission_required('ventas.view_orden', raise_exception=True)
def panel(request):
    productos_total = Producto.objects.count()
    productos_stock_bajo = Producto.objects.filter(stock_actual__lte=models.F('stock_minimo')).count()
    ordenes = Orden.objects.order_by('-creada_en')[:10]
    metricas = {
        'total_ordenes': Orden.objects.count(),
        'total_ventas': Orden.objects.filter(estado='PAGADA').aggregate(total=Sum('total'))['total'] or 0,
    }
    vendedores = []
    if request.user.is_superuser or request.user.has_perm('auth.view_user'):
        vendedores = (
            Perfil.objects.filter(rol=settings.ROLE_VENDEDOR)
            .select_related('user')
            .order_by('user__first_name', 'user__last_name')
        )
    return render(
        request,
        'vendedor/panel.html',
        {
            'productos_total': productos_total,
            'productos_stock_bajo': productos_stock_bajo,
            'ordenes_recientes': ordenes,
            'metricas': metricas,
            'vendedores': vendedores,
        },
    )


@permission_required('tienda.view_producto', raise_exception=True)
def productos(request):
    termino = request.GET.get('q', '')
    qs = Producto.objects.all()
    if termino:
        qs = qs.filter(nombre__icontains=termino)
    return render(request, 'vendedor/productos.html', {'productos': qs, 'termino': termino})


@permission_required('tienda.add_producto', raise_exception=True)
def producto_nuevo(request):
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Producto creado.')
            return redirect('vendedor:productos')
    else:
        form = ProductoForm()
    return render(request, 'vendedor/producto_form.html', {'form': form})


@permission_required('tienda.change_producto', raise_exception=True)
def producto_editar(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES, instance=producto)
        if form.is_valid():
            form.save()
            messages.success(request, 'Producto actualizado.')
            return redirect('vendedor:productos')
    else:
        form = ProductoForm(instance=producto)
    return render(request, 'vendedor/producto_form.html', {'form': form, 'producto': producto})


@permission_required('ventas.view_orden', raise_exception=True)
def ordenes(request):
    qs = Orden.objects.order_by('-creada_en')
    estado = request.GET.get('estado')
    if estado:
        qs = qs.filter(estado=estado)
    return render(request, 'vendedor/ordenes.html', {'ordenes': qs, 'estado': estado})


@permission_required('ventas.change_orden', raise_exception=True)
def orden_gestion(request, codigo):
    orden = get_object_or_404(Orden, codigo=codigo)
    if request.method == 'POST':
        form = OrdenEstadoForm(request.POST, instance=orden)
        if form.is_valid():
            nueva = form.cleaned_data['estado']
            if nueva == 'CANCELADA' and orden.estado != 'CANCELADA':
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
            form.save()
            messages.success(request, 'Orden actualizada.')
            return redirect('vendedor:ordenes')
    else:
        form = OrdenEstadoForm(instance=orden)
    return render(request, 'vendedor/orden_gestion.html', {'orden': orden, 'form': form})


@permission_required('ventas.view_orden', raise_exception=True)
def reporte_diario(request):
    fecha_param = request.GET.get('fecha')
    fecha = None
    if fecha_param:
        try:
            fecha = datetime.strptime(fecha_param, '%Y-%m-%d').date()
        except ValueError:
            fecha = None
    fecha = fecha or timezone.now().date()
    csv_data = generar_reporte_diario(fecha)
    response = HttpResponse(csv_data, content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="reporte_diario_{fecha.isoformat()}.csv"'
    return response
