from django.urls import path

from . import views

app_name = 'ventas'

urlpatterns = [
    path('carrito/agregar/', views.carrito_agregar, name='carrito_agregar'),
    path('carrito/actualizar/', views.carrito_actualizar, name='carrito_actualizar'),
    path('carrito/eliminar/', views.carrito_eliminar, name='carrito_eliminar'),
    path('carrito/resumen/', views.carrito_resumen, name='carrito_resumen'),
    path('checkout/', views.checkout, name='checkout'),
    path('orden/<str:codigo>/', views.orden_detalle, name='orden_detalle'),
    path('historial/', views.historial_ordenes, name='historial'),
]
