from django.core.management.base import BaseCommand
from django.contrib.auth.models import User

from clinic.models import UserProfile


class Command(BaseCommand):
    help = 'Seed initial data'

    def handle(self, *args, **kwargs):
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@example.com',
                'is_staff': True,
                'is_superuser': True,
            }
        )

        if created:
            admin_user.set_password('admin12345')
            admin_user.save()

        UserProfile.objects.get_or_create(
            user=admin_user,
            defaults={
                'role': UserProfile.ROLE_ADMIN
            }
        )

        self.stdout.write(self.style.SUCCESS('Seed data created successfully.'))