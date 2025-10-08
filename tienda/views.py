from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from tienda.models import Categoria, Producto


def home(request):
    destacados = Producto.objects.activos().filter(destacado=True)[:5]
    ofertas = Producto.objects.activos()[:8]
    categorias = Categoria.objects.filter(activa=True)
    termino = request.GET.get('q', '')
    resultados = None
    if termino:
        resultados = Producto.objects.activos().filter(
            Q(nombre__icontains=termino) | Q(descripcion__icontains=termino)
        )
    contexto = {
        'destacados': destacados,
        'ofertas': ofertas,
        'categorias': categorias,
        'termino': termino,
        'resultados': resultados,
    }
    return render(request, 'tienda/home.html', contexto)


def catalogo(request):
    productos = Producto.objects.activos()
    categoria_slug = request.GET.get('categoria')
    if categoria_slug:
        productos = productos.filter(categoria__slug=categoria_slug)
    termino = request.GET.get('q')
    if termino:
        productos = productos.filter(Q(nombre__icontains=termino) | Q(descripcion__icontains=termino))
    paginator = Paginator(productos, 12)
    pagina = request.GET.get('page')
    productos_page = paginator.get_page(pagina)
    contexto = {
        'productos': productos_page,
        'categorias': Categoria.objects.filter(activa=True),
        'categoria_slug': categoria_slug,
        'termino': termino or '',
    }
    return render(request, 'tienda/catalogo.html', contexto)


def producto_detalle(request, slug):
    producto = get_object_or_404(Producto, slug=slug, activo=True)
    relacionados = Producto.objects.activos().filter(categoria=producto.categoria).exclude(id=producto.id)[:4]
    return render(
        request,
        'tienda/producto_detalle.html',
        {
            'producto': producto,
            'relacionados': relacionados,
        },
    )


def categoria_detalle(request, slug):
    categoria = get_object_or_404(Categoria, slug=slug, activa=True)
    productos = Producto.objects.activos().filter(categoria=categoria)
    paginator = Paginator(productos, 12)
    pagina = request.GET.get('page')
    productos_page = paginator.get_page(pagina)
    return render(
        request,
        'tienda/catalogo.html',
        {
            'productos': productos_page,
            'categorias': Categoria.objects.filter(activa=True),
            'categoria': categoria,
            'categoria_slug': slug,
        },
    )
