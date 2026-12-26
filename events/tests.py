from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import close_old_connections, connections
from django.test import TestCase, TransactionTestCase
from django.urls import reverse
from django.utils import timezone
from . import services as s
from .models import User, Event, Registration

def make_event(owner, capacity=1):
    start = timezone.now() + timedelta(days=2)
    return Event.objects.create(owner=owner, title='Python workshop', description='Hands on',
        category='workshop', starts_at=start, ends_at=start + timedelta(hours=2),
        location='Lab 1', capacity=capacity)

def make_user(name, role=User.Role.STUDENT):
    return User.objects.create_user(username=name, password='TestPass123!', role=role)

class RulesTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = make_user('organizer', User.Role.ORGANIZER)
        cls.other = make_user('other', User.Role.ORGANIZER)
        cls.a = make_user('alice')
        cls.b = make_user('bob')
        cls.c = make_user('carol')
        cls.event = make_event(cls.owner)

    def test_r1_capacity(self):
        s.register(self.a, self.event.pk)
        s.register(self.b, self.event.pk)
        self.assertEqual(s.confirmed_count(self.event), 1)

    def test_r2_fifo_and_r3_promotion(self):
        s.register(self.a, self.event.pk)
        s.register(self.b, self.event.pk)
        s.register(self.c, self.event.pk)
        self.assertEqual(s.registration_state(self.event, self.c), (s.W, 2))
        s.withdraw(self.a, self.event.pk)
        self.assertEqual(s.registration_state(self.event, self.b), (s.C, None))
        self.assertEqual(s.registration_state(self.event, self.c), (s.W, 1))

    def test_r4_duplicate_confirmed_and_waitlisted(self):
        s.register(self.a, self.event.pk)
        s.register(self.b, self.event.pk)
        for user in (self.a, self.b):
            with self.assertRaises(ValidationError): s.register(user, self.event.pk)

    def test_r5_started(self):
        s.register(self.a, self.event.pk)
        Event.objects.filter(pk=self.event.pk).update(starts_at=timezone.now()-timedelta(hours=1))
        with self.assertRaises(ValidationError): s.register(self.b, self.event.pk)
        with self.assertRaises(ValidationError): s.withdraw(self.a, self.event.pk)

    def test_r6_capacity_reduction(self):
        Event.objects.filter(pk=self.event.pk).update(capacity=2)
        s.register(self.a, self.event.pk)
        s.register(self.b, self.event.pk)
        data = {k: getattr(self.event, k) for k in ('title','description','category','starts_at','ends_at','location','capacity')}
        data['capacity'] = 1
        with self.assertRaises(ValidationError): s.save_event(self.owner, data, self.event.pk)

    def test_r7_cancelled_visibility(self):
        s.register(self.a, self.event.pk)
        s.cancel_event(self.owner, self.event.pk)
        self.client.force_login(self.a)
        self.assertNotContains(self.client.get(reverse('index')), self.event.title)
        self.assertContains(self.client.get(reverse('my_events')), 'Cancelled')
        with self.assertRaises(ValidationError): s.register(self.b, self.event.pk)

    def test_role_and_ownership(self):
        with self.assertRaises(PermissionDenied): s.register(self.owner, self.event.pk)
        with self.assertRaises(PermissionDenied): s.cancel_event(self.other, self.event.pk)
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(reverse('event_edit', args=[self.event.pk])).status_code, 403)
        self.assertEqual(self.client.get(reverse('participants', args=[self.event.pk])).status_code, 403)
        self.client.force_login(self.a)
        self.assertEqual(self.client.get(reverse('event_new')).status_code, 403)
        self.assertEqual(self.client.get('/admin/').status_code, 403)

    def test_login_logout(self):
        self.assertTrue(self.client.login(username='alice', password='TestPass123!'))
        self.assertEqual(self.client.post(reverse('logout')).status_code, 302)
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_signup_and_login_views(self):
        response = self.client.post(reverse('signup'), {'username': 'newstudent',
            'email': 'new@example.com', 'password1': 'StrongDemo!342', 'password2': 'StrongDemo!342'})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(User.objects.get(username='newstudent').role, User.Role.STUDENT)
        self.client.post(reverse('logout'))
        response = self.client.post(reverse('login'), {'username': 'newstudent', 'password': 'StrongDemo!342'})
        self.assertEqual(response.status_code, 302)

    def test_organizer_create_and_edit(self):
        self.client.force_login(self.owner)
        start = timezone.now() + timedelta(days=3)
        data = {'title': 'New seminar', 'description': 'Research', 'category': 'seminar',
                'starts_at': start.strftime('%Y-%m-%dT%H:%M'),
                'ends_at': (start+timedelta(hours=1)).strftime('%Y-%m-%dT%H:%M'),
                'location': 'Hall B', 'capacity': 5}
        self.assertEqual(self.client.post(reverse('event_new'), data).status_code, 302)
        event = Event.objects.get(title='New seminar')
        self.assertEqual(event.owner, self.owner)
        data['title'] = 'Updated seminar'
        self.assertEqual(self.client.post(reverse('event_edit', args=[event.pk]), data).status_code, 302)
        event.refresh_from_db()
        self.assertEqual(event.title, 'Updated seminar')

    def test_admin_can_grant_organizer(self):
        admin = make_user('admin', User.Role.ADMIN)
        self.client.force_login(admin)
        self.assertEqual(self.client.get('/admin/').status_code, 200)
        self.assertEqual(self.client.post(reverse('admin_user', args=[self.a.pk]),
            {'role': 'organizer', 'active': 'on'}).status_code, 302)
        self.a.refresh_from_db()
        self.assertEqual(self.a.role, User.Role.ORGANIZER)
        self.assertFalse(self.a.is_staff)

class ConcurrencyTest(TransactionTestCase):
    def test_simultaneous_registration_respects_capacity(self):
        owner = make_user('host', User.Role.ORGANIZER)
        event = make_event(owner, 2)
        users = [make_user(f'student{i}') for i in range(6)]
        barrier = Barrier(len(users))
        def enroll(user):
            close_old_connections()
            try:
                barrier.wait(timeout=20)
                return s.register(user, event.pk).status
            finally:
                connections.close_all()
        with ThreadPoolExecutor(max_workers=len(users)) as pool:
            results = list(pool.map(enroll, users))
        self.assertEqual(results.count(s.C), 2)
        self.assertEqual(results.count(s.W), 4)
        self.assertEqual(Registration.objects.filter(event=event, status=s.C).count(), 2)
