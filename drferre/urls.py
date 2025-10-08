from django.contrib import admin
from django.urls import include, path
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('tienda.urls', namespace='tienda')),
    path('cuentas/', include('cuentas.urls', namespace='cuentas')),
    path('vendedor/', include('vendedor.urls', namespace='vendedor')),
    path('ventas/', include('ventas.urls', namespace='ventas')),
    path('backoffice/', include('backoffice.urls', namespace='backoffice')),
    path('core/', include('core.urls', namespace='core')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)


handler403 = 'core.views.error_403'
