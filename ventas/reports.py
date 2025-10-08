import csv
from io import StringIO

from django.db.models import F, IntegerField, Sum
from django.utils import timezone

from .models import Orden, OrdenItem


def generar_reporte_diario(fecha=None):
    fecha = fecha or timezone.now().date()
    ordenes = Orden.objects.filter(creada_en__date=fecha)
    neto = ordenes.aggregate(total=Sum('neto'))['total'] or 0
    iva = ordenes.aggregate(total=Sum('iva'))['total'] or 0
    total = ordenes.aggregate(total=Sum('total'))['total'] or 0
    cantidad = ordenes.count()
    canceladas = ordenes.filter(estado='CANCELADA').count()

    top_items = (
        OrdenItem.objects.filter(orden__in=ordenes)
        .values('producto__nombre')
        .annotate(
            cantidad=Sum('cantidad'),
            monto=Sum(F('cantidad') * F('precio_unitario'), output_field=IntegerField()),
        )
        .order_by('-cantidad')[:5]
    )

    buffer = StringIO()
    writer = csv.writer(buffer)
    writer.writerow(['Fecha', 'Neto', 'IVA', 'Total', 'Ordenes', 'Canceladas'])
    writer.writerow([fecha.isoformat(), neto, iva, total, cantidad, canceladas])
    writer.writerow([])
    writer.writerow(['Top productos'])
    writer.writerow(['Producto', 'Cantidad', 'Monto'])
    for item in top_items:
        writer.writerow([item['producto__nombre'], item['cantidad'], item['monto']])
    return buffer.getvalue()

