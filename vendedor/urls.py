from django.urls import path

from . import views

app_name = 'vendedor'

urlpatterns = [
    path('panel/', views.panel, name='panel'),
    path('productos/', views.productos, name='productos'),
    path('productos/nuevo/', views.producto_nuevo, name='producto_nuevo'),
    path('productos/<int:pk>/editar/', views.producto_editar, name='producto_editar'),
    path('ordenes/', views.ordenes, name='ordenes'),
    path('ordenes/<str:codigo>/', views.orden_gestion, name='orden_gestion'),
    path('reportes/diario/', views.reporte_diario, name='reporte_diario'),
]




