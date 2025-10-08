from tienda.models import Categoria


def categorias_disponibles(request):
    return {
        'categorias_globales': Categoria.objects.filter(activa=True),
    }
