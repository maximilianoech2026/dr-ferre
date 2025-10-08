from django.conf import settings
from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator

from tienda.models import Producto


from .taxes import split_iva_from_gross
class Cliente(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='clientes', on_delete=models.SET_NULL, blank=True, null=True)
    nombre = models.CharField(max_length=120)
    apellido = models.CharField(max_length=120)
    rut = models.CharField(max_length=15, unique=True)
    email = models.EmailField()
    telefono = models.CharField(max_length=20)
    direccion = models.CharField(max_length=255, blank=True)
    creado_en = models.DateTimeField(default=timezone.now, editable=False)

    class Meta:
        ordering = ['nombre', 'apellido']

    def __str__(self) -> str:
        return f"{self.nombre} {self.apellido}".strip()


class Carrito(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, blank=True, null=True, on_delete=models.CASCADE)
    session_key = models.CharField(max_length=64, blank=True, db_index=True)
    creado = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)
    activo = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Carrito'
        verbose_name_plural = 'Carritos'

    def __str__(self) -> str:
        return f"Carrito {self.pk}"

    @property
    def total_items(self) -> int:
        return sum(item.cantidad for item in self.items.all())

    @property
    def subtotal(self) -> int:
        return sum(item.subtotal for item in self.items.all())


class CarritoItem(models.Model):
    carrito = models.ForeignKey(Carrito, related_name='items', on_delete=models.CASCADE)
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT)
    cantidad = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    precio_unitario = models.PositiveIntegerField()
    creado = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Carrito Item'
        verbose_name_plural = 'Carrito Items'
        unique_together = ('carrito', 'producto')

    def __str__(self) -> str:
        return f"{self.producto} x {self.cantidad}"

    @property
    def subtotal(self) -> int:
        return self.precio_unitario * self.cantidad


class Orden(models.Model):
    TIPO_DOCUMENTO = [
        ('BOLETA', 'Boleta'),
        ('FACTURA', 'Factura'),
    ]
    ESTADOS = [
        ('PENDIENTE', 'Pendiente'),
        ('PAGADA', 'Pagada'),
        ('CANCELADA', 'Cancelada'),
    ]

    usuario_cliente = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name='ordenes_cliente',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
    )
    cliente = models.ForeignKey(Cliente, related_name='ordenes', on_delete=models.SET_NULL, blank=True, null=True)
    carrito = models.ForeignKey('Carrito', blank=True, null=True, on_delete=models.SET_NULL)
    codigo = models.CharField(max_length=20, unique=True)
    tipo_doc = models.CharField(max_length=10, choices=TIPO_DOCUMENTO, default='BOLETA')
    estado = models.CharField(max_length=12, choices=ESTADOS, default='PENDIENTE')
    neto = models.PositiveIntegerField()
    iva = models.PositiveIntegerField()
    total = models.PositiveIntegerField()
    creada_en = models.DateTimeField(default=timezone.now, editable=False)
    actualizada_en = models.DateTimeField(auto_now=True)
    notas = models.TextField(blank=True)
    atendido_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name='ordenes_atendidas',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
    )

    class Meta:
        ordering = ['-creada_en']
        verbose_name = 'Orden'
        verbose_name_plural = 'Ordenes'

    def __str__(self) -> str:
        return f"Orden {self.codigo}"

    def calcular_totales(self):
        total = sum(item.subtotal for item in self.items.all())
        neto, iva = split_iva_from_gross(total)
        self.neto = neto
        self.iva = iva
        self.total = total
        return self.neto, self.iva, self.total

    def marcar_pagada(self):
        self.estado = 'PAGADA'
        self.actualizada_en = timezone.now()
        self.save(update_fields=['estado', 'actualizada_en'])


class OrdenItem(models.Model):
    orden = models.ForeignKey(Orden, related_name='items', on_delete=models.CASCADE)
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT)
    cantidad = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    precio_unitario = models.PositiveIntegerField()

    class Meta:
        verbose_name = 'Orden Item'
        verbose_name_plural = 'Orden Items'

    @property
    def subtotal(self) -> int:
        return self.precio_unitario * self.cantidad


class MovimientoInventario(models.Model):
    TIPO = [
        ('ENTRADA', 'Entrada'),
        ('SALIDA', 'Salida'),
        ('AJUSTE', 'Ajuste'),
    ]

    producto = models.ForeignKey(Producto, related_name='movimientos', on_delete=models.CASCADE)
    tipo = models.CharField(max_length=10, choices=TIPO)
    cantidad = models.IntegerField()
    motivo = models.CharField(max_length=255, blank=True)
    orden = models.ForeignKey(Orden, blank=True, null=True, on_delete=models.SET_NULL)
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, blank=True, null=True)
    timestamp = models.DateTimeField(default=timezone.now, editable=False)

    class Meta:
        verbose_name = 'Movimiento Inventario'
        verbose_name_plural = 'Movimientos Inventario'
        ordering = ['-timestamp']

    def __str__(self) -> str:
        return f"{self.tipo} {self.producto} ({self.cantidad})"


class LogAccion(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, blank=True, null=True, on_delete=models.SET_NULL)
    accion = models.CharField(max_length=120)
    detalle = models.TextField(blank=True)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Log Accion'
        verbose_name_plural = 'Logs Acciones'
        ordering = ['-creado']

    def __str__(self) -> str:
        return f"{self.accion} ({self.creado:%Y-%m-%d %H:%M})"


class Proveedor(models.Model):
    nombre = models.CharField(max_length=150)
    rut = models.CharField(max_length=12, unique=True)
    telefono = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    direccion = models.CharField(max_length=200, blank=True)
    activo = models.BooleanField(default=True)

    class Meta:
        ordering = ['nombre']

    def __str__(self) -> str:
        return self.nombre


class OrdenCompra(models.Model):
    ESTADOS = [
        ('PENDIENTE', 'Pendiente'),
        ('RECIBIDA', 'Recibida'),
        ('CANCELADA', 'Cancelada'),
    ]

    proveedor = models.ForeignKey(Proveedor, on_delete=models.PROTECT)
    codigo = models.CharField(max_length=20, unique=True)
    estado = models.CharField(max_length=10, choices=ESTADOS, default='PENDIENTE')
    notas = models.TextField(blank=True)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-creado']
        verbose_name = 'Orden Compra'
        verbose_name_plural = 'Ordenes Compra'

    def __str__(self) -> str:
        return f"OC {self.codigo}"


class OrdenCompraItem(models.Model):
    orden = models.ForeignKey(OrdenCompra, related_name='items', on_delete=models.CASCADE)
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT)
    cantidad = models.PositiveIntegerField()
    costo_unitario = models.PositiveIntegerField()

    class Meta:
        verbose_name = 'Orden Compra Item'
        verbose_name_plural = 'Orden Compra Items'

    @property
    def subtotal(self) -> int:
        return self.costo_unitario * self.cantidad


