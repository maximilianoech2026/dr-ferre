(function () {
    const state = {
        sliderIndex: 0,
        sliderTimer: null,
        productosSlider: Array.from(document.querySelectorAll('.slider .producto')),
        popup: document.getElementById('carrito-popup'),
    };

    function rotateSlider() {
        if (state.productosSlider.length === 0) {
            return;
        }
        state.productosSlider[state.sliderIndex].classList.remove('active');
        state.sliderIndex = (state.sliderIndex + 1) % state.productosSlider.length;
        state.productosSlider[state.sliderIndex].classList.add('active');
    }

    if (state.productosSlider.length) {
        state.sliderTimer = setInterval(rotateSlider, 5000);
    }

    const catalogoBtn = document.getElementById('catalogoBtn');
    const catalogoMenu = document.getElementById('catalogoMenu');
    if (catalogoBtn && catalogoMenu) {
        catalogoBtn.setAttribute('aria-haspopup', 'true');
        catalogoBtn.setAttribute('aria-expanded', 'false');
        catalogoBtn.addEventListener('click', function (evt) {
            evt.preventDefault();
            const isOpen = catalogoMenu.classList.toggle('is-open');
            catalogoBtn.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
        });
        document.addEventListener('click', function (evt) {
            if (!catalogoMenu.contains(evt.target) && evt.target !== catalogoBtn) {
                catalogoMenu.classList.remove('is-open');
                catalogoBtn.setAttribute('aria-expanded', 'false');
            }
        });
        document.addEventListener('keydown', function (evt) {
            if (evt.key === 'Escape') {
                catalogoMenu.classList.remove('is-open');
                catalogoBtn.setAttribute('aria-expanded', 'false');
                catalogoBtn.focus();
            }
        });
    }

    const carritoBtn = document.getElementById('carritoBtn');
    const cerrarCarrito = document.getElementById('cerrarCarrito');
    const comprarCarrito = document.getElementById('comprarCarrito');
    const carritoItems = document.getElementById('carrito-items');
    const carritoTotal = document.getElementById('carrito-total');
    const carritoContador = document.getElementById('carrito-contador');

    function toggleCarrito(show) {
        if (!state.popup) {
            return;
        }
        state.popup.style.display = show ? 'flex' : 'none';
    }

    if (carritoBtn) {
        carritoBtn.addEventListener('click', function () {
            toggleCarrito(true);
            cargarCarrito();
        });
    }

    if (cerrarCarrito) {
        cerrarCarrito.addEventListener('click', function () {
            toggleCarrito(false);
        });
    }

    if (state.popup) {
        state.popup.addEventListener('click', function (evt) {
            if (evt.target === state.popup) {
                toggleCarrito(false);
            }
        });
    }

    const loginBtn = document.getElementById('loginBtn');
    const loginModal = document.getElementById('login-modal');
    const cerrarLogin = document.getElementById('cerrarLogin');
    if (loginBtn && loginModal) {
        loginBtn.addEventListener('click', function () {
            loginModal.style.display = 'flex';
            const usernameField = loginModal.querySelector('#id_username');
            if (usernameField) {
                usernameField.focus();
            }
        });
    }
    if (cerrarLogin && loginModal) {
        cerrarLogin.addEventListener('click', function () {
            loginModal.style.display = 'none';
        });
    }

    function csrfToken() {
        const cookies = document.cookie.split(';').map(function (cookie) {
            return cookie.trim();
        });
        for (const cookie of cookies) {
            if (cookie.startsWith('csrftoken=')) {
                return cookie.substring('csrftoken='.length);
            }
        }
        return (window.DRFerre && window.DRFerre.csrfToken) || '';
    }

    function formatearMonto(valor) {
        return '$' + new Intl.NumberFormat('es-CL').format(valor || 0);
    }

    function actualizarUI(carrito) {
        if (!carritoItems) {
            return;
        }
        carritoItems.innerHTML = '';
        (carrito.items || []).forEach(function (item) {
            const fila = document.createElement('tr');
            fila.innerHTML = `
                <td>${item.nombre}</td>
                <td>
                    <input type="number" class="cantidad-input" min="1" value="${item.cantidad}" data-id="${item.producto_id}">
                </td>
                <td>${formatearMonto(item.subtotal)}</td>
                <td><button class="btn eliminar-item" data-id="${item.producto_id}">X</button></td>
            `;
            carritoItems.appendChild(fila);
        });
        if (carritoTotal) carritoTotal.textContent = formatearMonto(carrito.total);
        if (carritoContador) carritoContador.textContent = carrito.total_items || 0;
    }

    function cargarCarrito() {
        fetch(window.DRFerre.endpoints.resumen, {
            headers: {
                'X-Requested-With': 'XMLHttpRequest',
            },
        })
            .then(function (response) { return response.json(); })
            .then(function (data) {
                if (data.ok) {
                    actualizarUI(data.carrito);
                }
            });
    }

    function postCarrito(url, payload) {
        return fetch(url, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken(),
                'X-Requested-With': 'XMLHttpRequest',
            },
            body: JSON.stringify(payload),
        })
            .then(function (response) { return response.json(); })
            .then(function (data) {
                if (data.ok) {
                    actualizarUI(data.carrito);
                }
                return data;
            });
    }

    document.addEventListener('click', function (evt) {
        const target = evt.target;
        if (target.classList.contains('agregar-carrito')) {
            const productoId = target.getAttribute('data-producto');
            if (productoId) {
                evt.preventDefault();
                postCarrito(window.DRFerre.endpoints.agregar, {
                    producto_id: productoId,
                    cantidad: 1,
                }).then(function () {
                    toggleCarrito(true);
                });
            }
        }

        if (target.classList.contains('eliminar-item')) {
            const productoId = target.getAttribute('data-id');
            postCarrito(window.DRFerre.endpoints.eliminar, {
                producto_id: productoId,
            });
        }
    });

    document.addEventListener('change', function (evt) {
        if (evt.target.classList.contains('cantidad-input')) {
            const productoId = evt.target.getAttribute('data-id');
            const cantidad = parseInt(evt.target.value || '1', 10);
            postCarrito(window.DRFerre.endpoints.actualizar, {
                producto_id: productoId,
                cantidad: cantidad,
            });
        }
    });

    if (comprarCarrito) {
        comprarCarrito.addEventListener('click', function () {
            window.location.href = window.DRFerre.endpoints.checkout;
        });
    }

    cargarCarrito();
})();





