from django.urls import path

from . import views

app_name = 'tienda'

urlpatterns = [
    path('', views.home, name='home'),
    path('catalogo/', views.catalogo, name='catalogo'),
    path('categoria/<slug:slug>/', views.categoria_detalle, name='categoria_detalle'),
    path('producto/<slug:slug>/', views.producto_detalle, name='producto_detalle'),
]
