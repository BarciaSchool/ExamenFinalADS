from django.core.management.base import BaseCommand
from django.core.management import call_command
from clientes.models import Clientes
from usuarios.models import CustomUser, Cargo, Departamento


class Command(BaseCommand):
    help = "Carga todos los datos iniciales necesarios en producción."

    def handle(self, *args, **options):
        try:
            if Clientes.objects.exists():
                self.stdout.write(self.style.WARNING("⚠️  Clientes ya cargados."))
            else:
                call_command('loaddata', 'app/fixtures/clientes_data.json')
                self.stdout.write(self.style.SUCCESS("✅ Datos de clientes cargados."))

            if CustomUser.objects.exists():
                self.stdout.write(self.style.WARNING("⚠️  Usuarios ya cargados."))
            else:
                call_command('loaddata', 'app/fixtures/usuarios.CustomUser.json')
                self.stdout.write(self.style.SUCCESS("✅ Usuarios iniciales cargados."))

            if Cargo.objects.exists():
                self.stdout.write(self.style.WARNING("⚠️  Cargos ya cargados."))
            else:
                call_command('loaddata', 'app/fixtures/usuarios.Cargo.json')
                self.stdout.write(self.style.SUCCESS("✅ Cargos iniciales cargados."))

            if Departamento.objects.exists():
                self.stdout.write(self.style.WARNING("⚠️  Departamentos ya cargados."))
            else:
                call_command('loaddata', 'app/fixtures/usuarios.departamento.json')
                self.stdout.write(self.style.SUCCESS("✅ Departamentos iniciales cargados."))

        except Exception as e:
            self.stderr.write(self.style.ERROR(f"❌ Error cargando fixtures: {e}"))
