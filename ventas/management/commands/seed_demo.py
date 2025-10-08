from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import BaseCommand, call_command

from cuentas.models import crear_perfil_si_no_existe
from tienda.models import Categoria

User = get_user_model()


class Command(BaseCommand):
    help = 'Crea datos iniciales para Dr. Ferre (grupos, usuarios demo, datos base).'

    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING('Iniciando seed de demo...'))
        if Categoria.objects.count() == 0:
            self.stdout.write('Cargando fixture initial_data.json')
            call_command('loaddata', 'fixtures/initial_data.json')
        else:
            self.stdout.write('Categorias ya existen, omitiendo fixture.')

        grupos = {}
        for nombre in ['ADMIN', 'VENDEDOR', 'CLIENTE']:
            grupo, _ = Group.objects.get_or_create(name=nombre)
            grupos[nombre] = grupo
        self.stdout.write('Grupos verificados.')

        usuarios = [
            {
                'email': 'admin@demo.cl',
                'first_name': 'Ana',
                'last_name': 'Admin',
                'password': 'Admin123!',
                'rut': '11111111-1',
                'telefono': '+56 9 1111 1111',
                'rol': 'ADMIN',
                'is_staff': True,
                'is_superuser': True,
            },
            {
                'email': 'vend@demo.cl',
                'first_name': 'Victor',
                'last_name': 'Vendedor',
                'password': 'Vend123!',
                'rut': '22222222-2',
                'telefono': '+56 9 2222 2222',
                'rol': 'VENDEDOR',
                'is_staff': True,
                'is_superuser': False,
            },
            {
                'email': 'cli@demo.cl',
                'first_name': 'Clara',
                'last_name': 'Cliente',
                'password': 'Cli123!',
                'rut': '33333333-3',
                'telefono': '+56 9 3333 3333',
                'rol': 'CLIENTE',
                'is_staff': False,
                'is_superuser': False,
            },
        ]

        for data in usuarios:
            user, created = User.objects.get_or_create(
                username=data['email'],
                defaults={
                    'email': data['email'],
                    'first_name': data['first_name'],
                    'last_name': data['last_name'],
                    'is_staff': data['is_staff'],
                    'is_superuser': data['is_superuser'],
                },
            )
            if created:
                self.stdout.write(f"Usuario {data['email']} creado.")
            else:
                self.stdout.write(f"Usuario {data['email']} existente, actualizando.")
                user.first_name = data['first_name']
                user.last_name = data['last_name']
                user.is_staff = data['is_staff']
                user.is_superuser = data['is_superuser']
            user.set_password(data['password'])
            user.email = data['email']
            user.save()

            perfil = crear_perfil_si_no_existe(user)
            perfil.rut = data['rut']
            perfil.telefono = data['telefono']
            perfil.rol = data['rol']
            perfil.intentos_login = 0
            perfil.bloqueado_hasta = None
            perfil.save()

            grupo = grupos[data['rol']]
            user.groups.set([grupo])

        self.stdout.write(self.style.SUCCESS('Seed completado con exito.'))

