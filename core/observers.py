from typing import List, Protocol

from ventas.models import LogAccion


class Observer(Protocol):
    def update(self, **kwargs):
        ...


class Observable:
    def __init__(self) -> None:
        self._observers: List[Observer] = []

    def attach(self, observer: Observer):
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer: Observer):
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self, **kwargs):
        for observer in self._observers:
            observer.update(**kwargs)


class StockMonitor(Observable):
    pass


class VentaMonitor(Observable):
    pass


class StockBajoObserver:
    def update(self, **kwargs):
        producto = kwargs.get('producto')
        if producto:
            LogAccion.objects.create(
                usuario=None,
                accion='STOCK_BAJO',
                detalle=f'Stock bajo para {producto.nombre} (stock {producto.stock_actual})',
            )


class PostVentaObserver:
    def update(self, **kwargs):
        orden = kwargs.get('orden')
        if orden:
            LogAccion.objects.create(
                usuario=orden.atendido_por or orden.usuario_cliente,
                accion='POST_VENTA',
                detalle=f'Orden {orden.codigo} emitida, total ',
            )


stock_monitor = StockMonitor()
stock_monitor.attach(StockBajoObserver())

venta_monitor = VentaMonitor()
venta_monitor.attach(PostVentaObserver())

