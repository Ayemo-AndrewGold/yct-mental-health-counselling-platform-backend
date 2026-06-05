from django.core.management.base import BaseCommand
from accounts.models import User

class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        if not User.objects.filter(email='admin@yabatech.edu.ng').exists():
            u = User(
                email='admin@yabatech.edu.ng',
                full_name='Admin User',
                role='admin',
                department='Administration',
                is_staff=True,
                is_superuser=True,
            )
            u.set_password('Admin123!')
            u.save()
            self.stdout.write('Admin created!')
        else:
            self.stdout.write('Admin already exists.')