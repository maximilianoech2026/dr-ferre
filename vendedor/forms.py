from django import forms

from tienda.models import Producto
from ventas.models import Orden


class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = ['categoria', 'sku', 'nombre', 'slug', 'descripcion', 'precio_clp', 'stock_actual', 'stock_minimo', 'activo', 'destacado', 'imagen']
        widgets = {
            'descripcion': forms.Textarea(attrs={'rows': 3}),
        }


class OrdenEstadoForm(forms.ModelForm):
    class Meta:
        model = Orden
        fields = ['estado']
