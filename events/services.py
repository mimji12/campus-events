"""All event mutations acquire the event lock before inspecting registrations."""
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Count, Q
from django.utils import timezone
from .models import Event, Registration, User

C = Registration.Status.CONFIRMED
W = Registration.Status.WAITLISTED

def require_role(user, role):
    if not user.is_authenticated or user.role != role:
        raise PermissionDenied

def locked_event(pk):
    return Event.objects.select_for_update().get(pk=pk)

def public_events(query='', category=''):
    events = Event.objects.filter(cancelled=False, starts_at__gt=timezone.now()).annotate(
        confirmed=Count('registrations', filter=Q(registrations__status=C)))
    if query:
        events = events.filter(title__icontains=query)
    if category in Event.Category.values:
        events = events.filter(category=category)
    return events

def is_open(event):
    return not event.cancelled and event.starts_at > timezone.now()

def require_open(event):
    if not is_open(event):
        raise ValidationError('This event is no longer open for registration changes.')

def require_owner(user, event):
    require_role(user, User.Role.ORGANIZER)
    if event.owner_id != user.pk:
        raise PermissionDenied

def confirmed_count(event):
    return event.registrations.filter(status=C).count()

def promote(event):
    available = event.capacity - confirmed_count(event)
    ids = list(event.registrations.filter(status=W).order_by('id').values_list('id', flat=True)[:available])
    if ids:
        Registration.objects.filter(id__in=ids).update(status=C)

@transaction.atomic
def register(user, pk):
    require_role(user, User.Role.STUDENT)
    event = locked_event(pk)
    require_open(event)
    if event.registrations.filter(student=user).exists():
        raise ValidationError('You already have a registration for this event.')
    status = C if confirmed_count(event) < event.capacity else W
    return Registration.objects.create(event=event, student=user, status=status)

@transaction.atomic
def withdraw(user, pk):
    require_role(user, User.Role.STUDENT)
    event = locked_event(pk)
    require_open(event)
    reg = event.registrations.filter(student=user).first()
    if not reg:
        raise ValidationError('Registration not found.')
    was_confirmed = reg.status == C
    reg.delete()
    if was_confirmed:
        promote(event)

@transaction.atomic
def save_event(user, data, pk=None):
    require_role(user, User.Role.ORGANIZER)
    if pk:
        event = locked_event(pk)
        require_owner(user, event)
        if event.cancelled:
            raise ValidationError('Cancelled events cannot be edited.')
        if data['capacity'] < confirmed_count(event):
            raise ValidationError('Capacity cannot be below the confirmed count.')
    else:
        event = Event(owner=user)
    for key in ('title', 'description', 'category', 'starts_at', 'ends_at', 'location', 'capacity'):
        setattr(event, key, data[key])
    event.full_clean()
    event.save()
    if pk and event.starts_at > timezone.now():
        promote(event)
    return event

@transaction.atomic
def cancel_event(user, pk):
    event = locked_event(pk)
    require_owner(user, event)
    event.cancelled = True
    event.save(update_fields=['cancelled'])

def registration_state(event, user):
    if not user.is_authenticated:
        return None, None
    reg = event.registrations.filter(student=user).first()
    if reg and reg.status == W:
        return reg.status, event.registrations.filter(status=W, id__lte=reg.id).count()
    return (reg.status if reg else None), None

@transaction.atomic
def manage_user(actor, pk, role, active):
    require_role(actor, User.Role.ADMIN)
    target = User.objects.select_for_update().get(pk=pk)
    if target.pk == actor.pk or target.role == User.Role.ADMIN:
        raise PermissionDenied
    if role not in (User.Role.STUDENT, User.Role.ORGANIZER):
        raise ValidationError('Invalid role.')
    target.role = role
    target.is_active = active
    target.save(update_fields=['role', 'is_active'])
