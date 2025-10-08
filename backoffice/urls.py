from django.urls import path

from . import views

app_name = 'backoffice'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('productos/', views.productos_list, name='productos_list'),
    path('productos/nuevo/', views.producto_crear, name='producto_crear'),
    path('productos/<int:pk>/editar/', views.producto_editar, name='producto_editar'),
    path('productos/<int:pk>/eliminar/', views.producto_eliminar, name='producto_eliminar'),
    path('categorias/', views.categorias_list, name='categorias_list'),
    path('categorias/nueva/', views.categoria_crear, name='categoria_crear'),
    path('categorias/<int:pk>/editar/', views.categoria_editar, name='categoria_editar'),
    path('categorias/<int:pk>/eliminar/', views.categoria_eliminar, name='categoria_eliminar'),
    path('clientes/', views.clientes_list, name='clientes_list'),
    path('clientes/nuevo/', views.cliente_crear, name='cliente_crear'),
    path('clientes/<int:pk>/editar/', views.cliente_editar, name='cliente_editar'),
    path('clientes/<int:pk>/eliminar/', views.cliente_eliminar, name='cliente_eliminar'),
    path('ordenes/', views.ordenes_list, name='ordenes_list'),
    path('ordenes/crear/', views.orden_crear, name='orden_crear'),
    path('ordenes/<str:codigo>/', views.orden_detalle, name='orden_detalle'),
    path('ordenes/<str:codigo>/cancelar/', views.orden_cancelar, name='orden_cancelar'),
    path('reportes/diario/', views.reportes_diarios, name='reportes_diarios'),
    path('reportes/diario/csv/', views.reporte_diario_csv, name='reporte_diario_csv'),
]
