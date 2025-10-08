from django.contrib import messages
from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.urls import reverse

from core.utils import generar_desafio_aritmetico
from .forms import DesbloqueoForm, EmailAuthenticationForm, RegistroClienteForm

User = get_user_model()


def login_view(request):
    form = EmailAuthenticationForm(request, data=request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            user = form.get_user()
            perfil = getattr(user, 'perfil', None)
            if perfil and perfil.esta_bloqueado:
                messages.error(request, 'Tu cuenta esta bloqueada, completa el desafio.')
                return redirect('cuentas:desbloqueo')
            login(request, user)
            if perfil:
                perfil.resetear_intentos()
            messages.success(request, 'Bienvenido a Dr. Ferre.')
            return redirect('core:redireccion')
        else:
            email = request.POST.get('username', '').lower()
            usuario = User.objects.filter(username=email).first()
            if usuario and hasattr(usuario, 'perfil'):
                perfil = usuario.perfil
                if perfil.rol == 'CLIENTE':
                    perfil.registrar_intento_fallido()
                    if perfil.esta_bloqueado:
                        a, b, resultado = generar_desafio_aritmetico()
                        request.session['desafio_usuario'] = usuario.id
                        request.session['desafio_datos'] = {'a': a, 'b': b, 'resultado': resultado}
                        messages.error(request, 'Cuenta bloqueada. Resuelve la suma para recuperar acceso.')
                        return redirect('cuentas:desbloqueo')
            messages.error(request, 'Credenciales invalidas.')
    return render(request, 'cuentas/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'Sesion finalizada.')
    return redirect('tienda:home')


def registro_view(request):
    if request.method == 'POST':
        form = RegistroClienteForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registro completado correctamente.')
            return redirect('core:redireccion')
    else:
        form = RegistroClienteForm()
    return render(request, 'cuentas/registro.html', {'form': form})


def desbloqueo_view(request):
    user_id = request.session.get('desafio_usuario')
    datos = request.session.get('desafio_datos')
    if not user_id or not datos:
        messages.info(request, 'No hay desafios pendientes.')
        return redirect('cuentas:login')

    usuario = User.objects.filter(id=user_id).first()
    if not usuario or not hasattr(usuario, 'perfil'):
        messages.error(request, 'Usuario no valido.')
        return redirect('cuentas:login')

    perfil = usuario.perfil

    if request.method == 'POST':
        form = DesbloqueoForm(request.POST)
        if form.is_valid():
            if form.cleaned_data['respuesta'] != datos['resultado']:
                messages.error(request, 'Respuesta incorrecta.')
            else:
                nuevo = form.cleaned_data['nueva_password']
                usuario.set_password(nuevo)
                usuario.save()
                perfil.resetear_intentos()
                request.session.pop('desafio_usuario', None)
                request.session.pop('desafio_datos', None)
                messages.success(request, 'Cuenta desbloqueada, inicia sesion con tu nueva clave.')
                return redirect('cuentas:login')
    else:
        form = DesbloqueoForm()

    contexto = {
        'form': form,
        'a': datos['a'],
        'b': datos['b'],
    }
    return render(request, 'cuentas/desbloqueo.html', contexto)
