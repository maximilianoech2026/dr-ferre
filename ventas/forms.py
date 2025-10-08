from __future__ import annotations

from django import forms

from .data import REGION_CHOICES, REGIONES_COMUNAS
from .models import Orden


class CheckoutForm(forms.Form):
    TIPO_ENVIO = (
        ('retiro', 'Retiro en tienda'),
        ('despacho', 'Despacho a domicilio'),
    )
    TIPO_PAGO = (
        ('credito', 'Tarjeta de crédito'),
        ('debito', 'Tarjeta de débito'),
        ('transferencia', 'Transferencia bancaria'),
    )

    nombres = forms.CharField(max_length=30, label='Nombres')
    apellidos = forms.CharField(max_length=30, label='Apellidos')
    rut = forms.CharField(max_length=12, label='RUT')
    correo = forms.EmailField(max_length=30, label='Correo')
    telefono = forms.CharField(max_length=12, label='Teléfono')
    envio = forms.ChoiceField(choices=TIPO_ENVIO, widget=forms.RadioSelect, label='Tipo de envío', initial='retiro')
    direccion = forms.CharField(max_length=120, label='Dirección', required=False)
    region = forms.ChoiceField(choices=[('', 'Selecciona una región')] + list(REGION_CHOICES), required=False)
    comuna = forms.ChoiceField(choices=[('', 'Selecciona una comuna')], required=False)
    pago = forms.ChoiceField(choices=TIPO_PAGO, widget=forms.RadioSelect, label='Tipo de pago', initial='credito')
    tipo_doc = forms.ChoiceField(choices=Orden.TIPO_DOCUMENTO, label='Documento tributario', initial='BOLETA')
    notas = forms.CharField(label='Notas adicionales', widget=forms.Textarea(attrs={'rows': 3}), required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        region_value = self['region'].value()
        if region_value and region_value in REGIONES_COMUNAS:
            comunas = REGIONES_COMUNAS[region_value]
            self.fields['comuna'].choices = [('', 'Selecciona una comuna')] + [(c, c) for c in comunas]
        else:
            self.fields['comuna'].choices = [('', 'Selecciona una comuna')]

    def clean(self):
        cleaned = super().clean()
        envio = cleaned.get('envio')
        if envio == 'despacho':
            if not cleaned.get('direccion'):
                self.add_error('direccion', 'Debes ingresar la dirección de envío.')
            region = cleaned.get('region')
            if not region:
                self.add_error('region', 'Selecciona una región.')
            comuna = cleaned.get('comuna')
            if not comuna:
                self.add_error('comuna', 'Selecciona una comuna.')
            elif region and comuna and comuna not in REGIONES_COMUNAS.get(region, []):
                self.add_error('comuna', 'La comuna no corresponde a la región seleccionada.')
        return cleaned
