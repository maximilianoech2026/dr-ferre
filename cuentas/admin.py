from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import Perfil


@admin.register(Perfil)
class PerfilAdmin(admin.ModelAdmin):
    list_display = ("user", "rol", "telefono", "esta_bloqueado", "creado")
    list_filter = ("rol", "bloqueado_hasta")
    search_fields = (
        "user__username",
        "user__first_name",
        "user__last_name",
        "user__email",
        "rut",
        "telefono",
    )
    readonly_fields = ("creado", "bloqueado_hasta", "intentos_login")
    fieldsets = (
        (None, {"fields": ("user", "rol", "telefono", "rut")}),
        ("Estado", {"fields": ("intentos_login", "bloqueado_hasta", "creado"), "classes": ("collapse",)}),
    )


class PerfilInline(admin.StackedInline):
    model = Perfil
    can_delete = False
    fk_name = "user"
    extra = 0
    readonly_fields = ("intentos_login", "bloqueado_hasta", "creado")


User = get_user_model()


class UserAdmin(DjangoUserAdmin):
    inlines = (PerfilInline,)
    list_display = DjangoUserAdmin.list_display + ("get_rol",)
    list_filter = DjangoUserAdmin.list_filter + ("perfil__rol",)
    search_fields = DjangoUserAdmin.search_fields + ("perfil__rut", "perfil__telefono")

    def get_rol(self, obj):
        return getattr(getattr(obj, "perfil", None), "rol", "-")

    get_rol.short_description = "Rol"


try:
    admin.site.unregister(User)
except admin.sites.NotRegistered:
    pass
admin.site.register(User, UserAdmin)
