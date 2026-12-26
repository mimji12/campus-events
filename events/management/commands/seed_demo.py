import os
from datetime import timedelta
from django.conf import settings
from django.core.management.base import CommandError
from django.db import transaction
from django.core.management.base import BaseCommand
from django.utils import timezone
from events.models import User, Event
from events import services

class Command(BaseCommand):
    help = 'Create disposable demo accounts and sample events; never use on a private production system.'

    @transaction.atomic
    def handle(self, *args, **options):
        passwords = {}
        if not settings.DEBUG:
            if User.objects.exists():
                return
            passwords = {'admin_demo': os.getenv('INITIAL_ADMIN_PASSWORD'),
                         'organizer_demo': os.getenv('INITIAL_ORGANIZER_PASSWORD')}
            if any(not p or len(p) < 20 for p in passwords.values()):
                raise CommandError('Initial deployment passwords are missing or too short.')
        users = {}
        for username, role in [('student_demo', User.Role.STUDENT), ('organizer_demo', User.Role.ORGANIZER),
                               ('admin_demo', User.Role.ADMIN), ('student_queue', User.Role.STUDENT)]:
            user, created = User.objects.get_or_create(username=username, defaults={'role': role})
            if created:
                user.set_password(passwords.get(username) if not settings.DEBUG else 'CampusDemo!2026')
                user.save()
            users[username] = user
        now = timezone.now()
        samples = [('کارگاه عملی پایتون', 'workshop', 'آزمایشگاه مهندسی ۲', 1),
                   ('سمینار روش تحقیق', 'seminar', 'تالار الف', 30),
                   ('مسابقه برنامه‌نویسی دانشگاه', 'competition', 'مرکز نوآوری', 20),
                   ('بازدید از موزه علوم', 'trip', 'ورودی اصلی دانشگاه', 15),
                   ('کارگاه طراحی رابط کاربری', 'workshop', 'استودیوی طراحی', 12),
                   ('نشست مسیر شغلی دانشجویان', 'seminar', 'سالن اندیشه', 40),
                   ('مسابقه شطرنج دانشجویی', 'competition', 'خانه ورزش', 16),
                   ('بازدید از رصدخانه', 'trip', 'میدان دانشگاه', 10),
                   ('دورهمی باشگاه کتاب', 'other', 'کتابخانه مرکزی', 18),
                   ('کارگاه عکاسی با موبایل', 'workshop', 'نگارخانه دانشگاه', 12),
                   ('مسابقه طراحی بازی', 'competition', 'مرکز بازی‌سازی', 24),
                   ('نشست کارآموزی و رزومه', 'seminar', 'تالار دانش', 35)]
        extras = {
            'مسابقه طراحی بازی': ('در گروه‌های کوچک یک بازی کوتاه طراحی می‌کنید و در پایان نمونه خود را به داوران نشان می‌دهید.',
                                    ['به کدام بخش ساخت بازی علاقه دارید؟', 'با چه ابزارهایی کار کرده‌اید؟']),
            'نشست کارآموزی و رزومه': ('رزومه‌های نمونه را بررسی می‌کنیم و برای مصاحبه کارآموزی تمرین می‌کنیم. یک نسخه از رزومه خود همراه داشته باشید.',
                                     ['در چه حوزه‌ای دنبال کارآموزی هستید؟']),
        }
        for i, (title, category, location, capacity) in enumerate(samples, 1):
            event, created = Event.objects.get_or_create(owner=users['organizer_demo'], title=title,
                defaults={'category': category, 'location': location, 'capacity': capacity,
                'description': extras[title][0] if title in extras else 'این برنامه برای دانشجویان و اعضای دانشگاه برگزار می‌شود.',
                'starts_at': now + timedelta(days=i+2), 'ends_at': now + timedelta(days=i+2, hours=2)})
            if created and title in extras:
                for prompt in extras[title][1]:
                    services.add_question(users['organizer_demo'], event.pk, prompt)
            elif created and i == 1:
                services.register(users['student_demo'], event.pk)
                services.register(users['student_queue'], event.pk)
            elif created and i in (5, 6, 8):
                services.register(users['student_queue'], event.pk)
            elif created and title == 'کارگاه عکاسی با موبایل':
                host = users['organizer_demo']
                level = services.add_question(host, event.pk, 'چقدر تجربه عکاسی دارید؟', True)
                topic = services.add_question(host, event.pk, 'دوست دارید چه موضوعی را تمرین کنید؟')
                services.register(users['student_queue'], event.pk, {
                    level.pk: 'تازه شروع کرده‌ام.', topic.pk: 'عکاسی در نور کم و ترکیب‌بندی تصویر',
                })
        self.stdout.write(self.style.SUCCESS('Demo data ready.'))
