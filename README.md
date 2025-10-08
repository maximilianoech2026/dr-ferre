# Dr. Ferre

Proyecto Django que transforma el front existente de la ferreteria Dr. Ferre en un backend completo para ventas, inventario y reportes, manteniendo el look & feel original.

## Caracteristicas principales
- Catalogo publico con slider, ofertas y popup de carrito conectado a backend.
- Calculo automatico de IVA 19% y generacion de boleta/factura HTML (Factory pattern) con stub de envio SII (Adapter).
- Roles basados en grupos: ADMIN (panel Django), VENDEDOR (panel propio) y CLIENTE (catalogo, carrito, historial).
- Bloqueo de clientes tras 3 intentos fallidos con desafio aritmetico para desbloqueo.
- Control de stock con Observer para alertar stock bajo y movimientos de inventario.
- Reporte diario en CSV (totales, IVA, top productos, cancelaciones).
- Seeds y fixtures con 35 productos y usuarios demo.

## Requisitos
- Python 3.11+
- Pipenv o pip

## Instalacion rapida
```bash
python -m venv .venv
.\.venv\Scripts\activate  
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo  # Carga fixture, grupos y usuarios demo
python manage.py runserver
```

cargar solo los productos puedes ejecutar:
```bash
python manage.py loaddata fixtures/initial_data.json
python manage.py seed_demo
```

## Credenciales demo
- ADMIN: admin@demo.cl / Admin123!
- VENDEDOR: vend@demo.cl / Vend123!
- CLIENTE: cli@demo.cl / Cli123!



## Estructura
- `tienda/`: paginas publicas (home, catalogo, detalle) + context processor de categorias.
- `ventas/`: carrito, ordenes, servicios, factories/adapters, reportes y seed.
- `vendedor/`: panel de gestion para vendedores (productos, ordenes, reportes).
- `cuentas/`: autenticacion con perfiles y bloqueo temporal.
- `static/` y `templates/`: conversion del front original a Django (`base.html`, `styles.css`, `app.js`).


## Notas
- `EMAIL_BACKEND` usa consola para simplicidad.
- Archivos de documentos tributarios se guardan en `exports/`.
- Para limpiar datos demo puedes borrar `db.sqlite3` y ejecutar de nuevo los comandos iniciales.
