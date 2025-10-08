from django.contrib import admin

from .models import Categoria, Producto


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("nombre", "activa", "creada", "actualizada")
    list_filter = ("activa", "creada")
    search_fields = ("nombre", "descripcion")
    prepopulated_fields = {"slug": ("nombre",)}
    ordering = ("nombre",)


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = (
        "nombre",
        "sku",
        "categoria",
        "precio_clp",
        "stock_actual",
        "stock_minimo",
        "activo",
        "destacado",
    )
    list_filter = ("categoria", "activo", "destacado")
    search_fields = ("nombre", "sku", "descripcion")
    list_editable = ("precio_clp", "stock_actual", "stock_minimo", "activo", "destacado")
    readonly_fields = ("creada", "actualizada")
    prepopulated_fields = {"slug": ("nombre",)}
    ordering = ("nombre",)

