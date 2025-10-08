from pathlib import Path

from django.conf import settings


class DocumentoTributario:
    tipo = 'DOC'

    def emitir(self, orden, iva_rate):
        nombre = f"{self.tipo.lower()}_{orden.codigo}.html"
        ruta = Path(settings.REPORT_EXPORT_DIR) / nombre
        html = self._render_html(orden, iva_rate)
        ruta.write_text(html, encoding='utf-8')
        return ruta

    def _render_html(self, orden, iva_rate):
        filas = ''.join(
            f"<tr><td>{item.producto.nombre}</td><td>{item.cantidad}</td><td></td><td></td></tr>"
            for item in orden.items.select_related('producto')
        )
        return f"""
        <html>
            <head><title>{self.tipo} {orden.codigo}</title></head>
            <body>
                <h1>{self.tipo} Dr. Ferre</h1>
                <p>Orden: {orden.codigo}</p>
                <table border='1' cellpadding='5'>
                    <tr><th>Producto</th><th>Cantidad</th><th>Precio</th><th>Subtotal</th></tr>
                    {filas}
                </table>
                <p>Neto: </p>
                <p>IVA ({int(iva_rate*100)}%): </p>
                <p>Total: </p>
            </body>
        </html>
        """


class BoletaGenerator(DocumentoTributario):
    tipo = 'BOLETA'


class FacturaGenerator(DocumentoTributario):
    tipo = 'FACTURA'


class DocumentoFactory:
    def __init__(self):
        self._generadores = {
            'BOLETA': BoletaGenerator(),
            'FACTURA': FacturaGenerator(),
        }

    def emitir(self, orden, iva_rate):
        generador = self._generadores.get(orden.tipo_doc, BoletaGenerator())
        return generador.emitir(orden, iva_rate)
