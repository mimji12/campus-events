"""All event mutations acquire the event lock before inspecting registrations."""
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Count, Q
from django.utils import timezone
from .models import Answer, Event, EventCover, Question, Registration, User

C = Registration.Status.CONFIRMED
W = Registration.Status.WAITLISTED

def require_role(user, role):
    if not user.is_authenticated or user.role != role:
        raise PermissionDenied

def locked_event(pk):
    return Event.objects.select_for_update().get(pk=pk)

def public_events(query='', category=''):
    events = Event.objects.filter(cancelled=False, starts_at__gt=timezone.now()).annotate(
        confirmed=Count('registrations', filter=Q(registrations__status=C), distinct=True))
    if query:
        events = events.filter(title__icontains=query)
    if category in Event.Category.values:
        events = events.filter(category=category)
    return events

def is_open(event):
    return not event.cancelled and event.starts_at > timezone.now()

def require_open(event):
    if not is_open(event):
        raise ValidationError('مهلت ثبت‌نام و لغو ثبت‌نام این رویداد تمام شده است.')

def require_owner(user, event):
    require_role(user, User.Role.ORGANIZER)
    if event.owner_id != user.pk:
        raise PermissionDenied

def require_event_editor(user, event):
    if event is not None and user.is_authenticated and user.role == User.Role.ADMIN:
        return
    if event is None:
        require_role(user, User.Role.ORGANIZER)
    else:
        require_owner(user, event)

def confirmed_count(event):
    return event.registrations.filter(status=C).count()

def promote(event):
    available = event.capacity - confirmed_count(event)
    ids = list(event.registrations.filter(status=W).order_by('id').values_list('id', flat=True)[:available])
    if ids:
        Registration.objects.filter(id__in=ids).update(status=C)

@transaction.atomic
def register(user, pk, answers=None):
    require_role(user, User.Role.STUDENT)
    event = locked_event(pk)
    require_open(event)
    if event.registrations.filter(student=user).exists():
        raise ValidationError('قبلاً در این رویداد ثبت‌نام کرده‌اید.')
    status = C if confirmed_count(event) < event.capacity else W
    registration = Registration.objects.create(event=event, student=user, status=status)
    _save_answers(registration, answers or {})
    return registration


@transaction.atomic
def add_question(user, pk, prompt, required=False):
    event = locked_event(pk)
    require_owner(user, event)
    require_open(event)
    prompt = prompt.strip()
    if event.questions.filter(active=True, prompt=prompt).exists():
        raise ValidationError('این سؤال قبلاً اضافه شده است.')
    question = Question(event=event, prompt=prompt, required=required)
    question.full_clean()
    question.save()
    return question


@transaction.atomic
def archive_question(user, pk, question_id):
    event = locked_event(pk)
    require_owner(user, event)
    require_open(event)
    if not event.questions.filter(pk=question_id, active=True).update(active=False):
        raise ValidationError('این سؤال در پرسش‌نامه فعال نیست.')


def _save_answers(registration, answers):
    # Called only while holding the event lock. Never rewrite archived answers.
    questions = list(registration.event.questions.filter(active=True))
    if set(answers) - {q.pk for q in questions}:
        raise ValidationError('پرسش‌نامه تغییر کرده است. صفحه را دوباره باز کنید.')
    for question in questions:
        text = answers.get(question.pk, '').strip()
        if question.required and not text:
            raise ValidationError('لطفاً به همه سؤال‌های الزامی پاسخ دهید.')
        if len(text) > 2000:
            raise ValidationError('پاسخ نمی‌تواند بیشتر از ۲۰۰۰ نویسه باشد.')
        if text:
            registration.answers.update_or_create(question=question, defaults={'text': text})
        else:
            registration.answers.filter(question=question).delete()


@transaction.atomic
def update_answers(user, pk, answers):
    require_role(user, User.Role.STUDENT)
    event = locked_event(pk)
    require_open(event)
    registration = event.registrations.filter(student=user).first()
    if not registration:
        raise PermissionDenied
    _save_answers(registration, answers)

@transaction.atomic
def withdraw(user, pk):
    require_role(user, User.Role.STUDENT)
    event = locked_event(pk)
    require_open(event)
    reg = event.registrations.filter(student=user).first()
    if not reg:
        raise ValidationError('ثبت‌نامی برای این رویداد پیدا نشد.')
    was_confirmed = reg.status == C
    reg.delete()
    if was_confirmed:
        promote(event)

@transaction.atomic
def save_event(user, data, pk=None):
    event = locked_event(pk) if pk else None
    require_event_editor(user, event)
    if pk:
        if event.cancelled:
            raise ValidationError('امکان ویرایش رویداد لغوشده وجود ندارد.')
        if data['capacity'] < confirmed_count(event):
            raise ValidationError('ظرفیت نمی‌تواند کمتر از تعداد ثبت‌نام‌های قطعی باشد.')
    else:
        event = Event(owner=user)
    for key in ('title', 'description', 'category', 'starts_at', 'ends_at', 'location', 'capacity'):
        setattr(event, key, data[key])
    event.full_clean()
    event.save()
    if data.get('remove_cover'):
        EventCover.objects.filter(event=event).delete()
    elif data.get('cover_file'):
        EventCover.objects.update_or_create(event=event, defaults={'image': data['cover_file']})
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
        raise ValidationError('نقش انتخاب‌شده معتبر نیست.')
    target.role = role
    target.is_active = active
    target.save(update_fields=['role', 'is_active'])
