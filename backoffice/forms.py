from __future__ import annotations

import json

from django import forms
from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import transaction

from tienda.models import Categoria, Producto
from ventas.models import Cliente, Orden

User = get_user_model()


class BaseStyledForm(forms.ModelForm):
    field_classes = {
        forms.CharField: 'form-control',
        forms.EmailField: 'form-control',
        forms.IntegerField: 'form-control',
        forms.BooleanField: 'form-check-input',
        forms.ModelChoiceField: 'form-select',
    }

    def _apply_styles(self):
        for field in self.fields.values():
            widget = field.widget
            if isinstance(field, forms.BooleanField):
                widget.attrs.setdefault('class', 'form-check-input')
            elif isinstance(widget, (forms.Select, forms.SelectMultiple)):
                widget.attrs.setdefault('class', 'form-select')
            else:
                widget.attrs.setdefault('class', 'form-control')


class CategoriaForm(BaseStyledForm):
    class Meta:
        model = Categoria
        fields = ['nombre', 'slug', 'descripcion', 'activa']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_styles()


class ProductoForm(BaseStyledForm):
    class Meta:
        model = Producto
        fields = [
            'categoria',
            'sku',
            'nombre',
            'descripcion',
            'precio_clp',
            'stock_actual',
            'stock_minimo',
            'activo',
            'destacado',
            'imagen',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_styles()

    def clean_stock_actual(self):
        stock = self.cleaned_data['stock_actual']
        if stock < 0:
            raise forms.ValidationError('El stock no puede ser negativo.')
        return stock

    def clean_stock_minimo(self):
        minimo = self.cleaned_data['stock_minimo']
        if minimo < 0:
            raise forms.ValidationError('El stock minimo no puede ser negativo.')
        return minimo


class ClienteForm(BaseStyledForm):
    crear_usuario = forms.BooleanField(required=False, initial=False, label='Crear usuario asociado')
    password = forms.CharField(required=False, widget=forms.PasswordInput, help_text='Opcional, se genera automatico si se deja vacio.')

    class Meta:
        model = Cliente
        fields = ['nombre', 'apellido', 'rut', 'email', 'telefono', 'direccion']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._apply_styles()
        self.fields['crear_usuario'].widget.attrs.setdefault('class', 'form-check-input')
        self.fields['password'].widget.attrs.setdefault('class', 'form-control')

    def save(self, commit=True):
        cliente = super().save(commit=False)
        crear_usuario = self.cleaned_data.get('crear_usuario')
        password = self.cleaned_data.get('password')
        if crear_usuario and not cliente.user:
            with transaction.atomic():
                user = User.objects.create_user(
                    username=self.cleaned_data['email'],
                    email=self.cleaned_data['email'],
                    password=password or User.objects.make_random_password(),
                    first_name=self.cleaned_data['nombre'],
                    last_name=self.cleaned_data['apellido'],
                )
                cliente.user = user
        if commit:
            cliente.save()
        return cliente


class OrdenBackofficeForm(forms.ModelForm):
    items = forms.CharField(widget=forms.HiddenInput)

    class Meta:
        model = Orden
        fields = ['cliente', 'usuario_cliente', 'tipo_doc', 'estado', 'notas']
        widgets = {
            'cliente': forms.Select(attrs={'class': 'form-select'}),
            'usuario_cliente': forms.Select(attrs={'class': 'form-select'}),
            'estado': forms.Select(attrs={'class': 'form-select'}),
            'tipo_doc': forms.Select(attrs={'class': 'form-select'}),
            'notas': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        }

    def clean_items(self):
        raw = self.cleaned_data.get('items')
        try:
            data = json.loads(raw)
        except (TypeError, ValueError, json.JSONDecodeError):
            raise forms.ValidationError('Formato de items invalido.')
        if not data:
            raise forms.ValidationError('Debe agregar al menos un producto.')
        return data

    def save(self, usuario, commit=True):
        orden = super().save(commit=False)
        orden.atendido_por = usuario
        if not orden.codigo:
            from core.utils import generar_codigo

            orden.codigo = generar_codigo('BO')
        if commit:
            orden.save()
        return orden
