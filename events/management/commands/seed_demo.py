from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from events.models import User, Event
from events import services

class Command(BaseCommand):
    help = 'Create disposable demo accounts and sample events; never use on a private production system.'

    def handle(self, *args, **options):
        users = {}
        for username, role in [('student_demo', User.Role.STUDENT), ('organizer_demo', User.Role.ORGANIZER),
                               ('admin_demo', User.Role.ADMIN), ('student_queue', User.Role.STUDENT)]:
            user, created = User.objects.get_or_create(username=username, defaults={'role': role})
            if created:
                user.set_password('CampusDemo!2026')
                user.save()
            users[username] = user
        now = timezone.now()
        samples = [('Applied Python Lab', 'workshop', 'Engineering Lab 2', 1),
                   ('Research Methods Forum', 'seminar', 'Hall A', 30),
                   ('Campus Coding Challenge', 'competition', 'Innovation Center', 20),
                   ('Science Museum Visit', 'trip', 'Main Gate', 15)]
        for i, (title, category, location, capacity) in enumerate(samples, 1):
            event, created = Event.objects.get_or_create(owner=users['organizer_demo'], title=title,
                defaults={'category': category, 'location': location, 'capacity': capacity,
                'description': 'A campus learning event for students and the university community.',
                'starts_at': now + timedelta(days=i+2), 'ends_at': now + timedelta(days=i+2, hours=2)})
            if created and i == 1:
                services.register(users['student_demo'], event.pk)
                services.register(users['student_queue'], event.pk)
        self.stdout.write(self.style.SUCCESS('Demo data ready.'))
