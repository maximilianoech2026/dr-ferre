from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import Group

from core.validators import validar_rut
from ventas.models import Cliente

User = get_user_model()


class EmailAuthenticationForm(AuthenticationForm):
    username = forms.EmailField(label='Correo', widget=forms.EmailInput(attrs={'autocomplete': 'email'}))


class RegistroClienteForm(UserCreationForm):
    email = forms.EmailField(label='Correo', max_length=150)
    rut = forms.CharField(max_length=15, validators=[validar_rut])
    telefono = forms.CharField(max_length=20)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('first_name', 'last_name', 'email', 'rut', 'telefono')

    def clean_email(self):
        email = self.cleaned_data['email'].lower()
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('El correo ya esta registrado.')
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        email = self.cleaned_data['email'].lower()
        user.username = email
        user.email = email
        user.is_active = True
        if commit:
            user.save()
            perfil = user.perfil
            perfil.rut = self.cleaned_data['rut']
            perfil.telefono = self.cleaned_data['telefono']
            perfil.rol = 'CLIENTE'
            perfil.save(update_fields=['rut', 'telefono', 'rol'])
            Cliente.objects.update_or_create(
                rut=self.cleaned_data['rut'],
                defaults={
                    'user': user,
                    'nombre': user.first_name or 'Cliente',
                    'apellido': user.last_name or '',
                    'email': user.email,
                    'telefono': self.cleaned_data['telefono'],
                    'direccion': '',
                },
            )
            grupo = Group.objects.filter(name='CLIENTE').first()
            if grupo:
                user.groups.add(grupo)
        return user


class DesbloqueoForm(forms.Form):
    respuesta = forms.IntegerField(label='Resultado de la suma')
    nueva_password = forms.CharField(label='Nueva contraseña', widget=forms.PasswordInput)
    confirmar_password = forms.CharField(label='Confirmar contraseña', widget=forms.PasswordInput)

    def clean(self):
        cleaned = super().clean()
        password = cleaned.get('nueva_password')
        confirmar = cleaned.get('confirmar_password')
        if password and password != confirmar:
            raise forms.ValidationError('Las contrasenas no coinciden.')
        return cleaned
