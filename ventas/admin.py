from django.contrib import admin

from .models import Cliente, LogAccion, MovimientoInventario, Orden, OrdenItem


class OrdenItemInline(admin.TabularInline):
    model = OrdenItem
    extra = 0
    readonly_fields = ("producto", "cantidad", "precio_unitario", "subtotal_display")
    can_delete = False

    def subtotal_display(self, obj):
        return obj.subtotal

    subtotal_display.short_description = "Subtotal"


@admin.register(Orden)
class OrdenAdmin(admin.ModelAdmin):
    list_display = (
        "codigo",
        "estado",
        "tipo_doc",
        "total",
        "creada_en",
        "cliente_display",
        "atendido_por",
    )
    list_filter = ("estado", "tipo_doc", "creada_en")
    search_fields = (
        "codigo",
        "cliente__nombre",
        "cliente__apellido",
        "cliente__rut",
        "usuario_cliente__username",
    )
    date_hierarchy = "creada_en"
    ordering = ("-creada_en",)
    inlines = (OrdenItemInline,)
    readonly_fields = ("neto", "iva", "total", "creada_en", "actualizada_en")
    raw_id_fields = ("cliente", "usuario_cliente", "carrito", "atendido_por")
    fieldsets = (
        (
            "Información general",
            {
                "fields": (
                    "codigo",
                    "cliente",
                    "usuario_cliente",
                    "carrito",
                    "tipo_doc",
                    "estado",
                    "atendido_por",
                )
            },
        ),
        (
            "Totales",
            {"fields": ("neto", "iva", "total"), "classes": ("collapse",)},
        ),
        (
            "Metadatos",
            {"fields": ("creada_en", "actualizada_en"), "classes": ("collapse",)},
        ),
    )

    def cliente_display(self, obj):
        if obj.cliente:
            return f"{obj.cliente.nombre} {obj.cliente.apellido}".strip()
        if obj.usuario_cliente:
            return obj.usuario_cliente.get_full_name() or obj.usuario_cliente.username
        return "Anónimo"

    cliente_display.short_description = "Cliente"


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ("nombre", "apellido", "rut", "email", "telefono", "creado_en")
    search_fields = ("nombre", "apellido", "rut", "email", "telefono")
    list_filter = ("creado_en",)
    readonly_fields = ("creado_en",)


@admin.register(MovimientoInventario)
class MovimientoInventarioAdmin(admin.ModelAdmin):
    list_display = ("producto", "tipo", "cantidad", "timestamp", "usuario")
    list_filter = ("tipo", "timestamp")
    search_fields = ("producto__nombre", "motivo", "orden__codigo")
    raw_id_fields = ("producto", "orden", "usuario")
    readonly_fields = ("timestamp",)


@admin.register(LogAccion)
class LogAccionAdmin(admin.ModelAdmin):
    list_display = ("accion", "usuario", "creado")
    list_filter = ("accion", "creado")
    search_fields = ("accion", "detalle", "usuario__username")
    date_hierarchy = "creado"
    ordering = ("-creado",)

