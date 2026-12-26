from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models
from django.db.models import Q

class CampusUserManager(UserManager):
    def create_superuser(self, username, email=None, password=None, **extra_fields):
        extra_fields['role'] = 'admin'
        return super().create_superuser(username, email, password, **extra_fields)

class User(AbstractUser):
    class Role(models.TextChoices):
        STUDENT = 'student', 'Student'
        ORGANIZER = 'organizer', 'Organizer'
        ADMIN = 'admin', 'Admin'
    role = models.CharField(max_length=12, choices=Role.choices, default=Role.STUDENT)
    objects = CampusUserManager()

    def save(self, *args, **kwargs):
        self.is_staff = self.role == self.Role.ADMIN
        self.is_superuser = self.role == self.Role.ADMIN
        if kwargs.get('update_fields') is not None:
            kwargs['update_fields'] = set(kwargs['update_fields']) | {'is_staff', 'is_superuser'}
        super().save(*args, **kwargs)

class Event(models.Model):
    class Category(models.TextChoices):
        WORKSHOP = 'workshop', 'Workshop'
        SEMINAR = 'seminar', 'Seminar'
        COMPETITION = 'competition', 'Competition'
        TRIP = 'trip', 'Field trip'
        OTHER = 'other', 'Other'
    owner = models.ForeignKey(User, on_delete=models.PROTECT, related_name='events')
    title = models.CharField(max_length=180)
    description = models.TextField()
    category = models.CharField(max_length=16, choices=Category.choices)
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    location = models.CharField(max_length=180)
    capacity = models.PositiveIntegerField()
    cancelled = models.BooleanField(default=False)
    class Meta:
        ordering = ['starts_at', 'id']
        constraints = [models.CheckConstraint(condition=Q(capacity__gt=0), name='positive_capacity'),
                       models.CheckConstraint(condition=Q(ends_at__gt=models.F('starts_at')), name='valid_event_times')]

class Registration(models.Model):
    class Status(models.TextChoices):
        CONFIRMED = 'confirmed', 'Confirmed'
        WAITLISTED = 'waitlisted', 'Waitlisted'
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='registrations')
    student = models.ForeignKey(User, on_delete=models.PROTECT, related_name='registrations')
    status = models.CharField(max_length=12, choices=Status.choices)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ['id']
        constraints = [models.UniqueConstraint(fields=['event', 'student'], name='one_registration_per_event')]
