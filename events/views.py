from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db.models import Count, Q, F, Exists, OuterRef
from django.http import HttpResponse
from django.urls import reverse
from datetime import timedelta
from django.utils import timezone
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from . import services
from .forms import EventForm, QuestionForm, SignupForm, SurveyForm
from .models import Answer, Event, EventCover, User


def with_covers(events):
    return events.annotate(has_cover=Exists(EventCover.objects.filter(event_id=OuterRef('pk'))))


def cover(request, pk):
    image = get_object_or_404(EventCover, event_id=pk)
    return HttpResponse(bytes(image.image), content_type='image/webp', headers={'Cache-Control': 'no-cache'})

def index(request):
    query = request.GET.get('q', '').strip()
    category = request.GET.get('category', '')
    scope = request.GET.get('scope', '')
    qs = with_covers(services.public_events(query, category)).annotate(
        question_count=Count('questions', filter=Q(questions__active=True), distinct=True))
    if scope == 'week':
        qs = qs.filter(starts_at__lt=timezone.now() + timedelta(days=7))
    elif scope == 'seats':
        qs = qs.filter(confirmed__lt=F('capacity'))
    elif scope == 'survey':
        qs = qs.filter(question_count__gt=0)
    cards = [{'event': e, 'remaining': e.capacity - e.confirmed} for e in qs]
    return render(request, 'index.html', {'cards': cards, 'scope': scope,
        'surveys': [c['event'] for c in cards if c['event'].question_count],
        'categories': Event.Category.choices,
                                         'query': query, 'category': category})

def signup(request):
    form = SignupForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect('index')
    return render(request, 'form.html', {'form': form, 'title': 'ایجاد حساب دانشجویی'})

def detail(request, pk):
    event = get_object_or_404(Event, pk=pk)
    return render_detail(request, event)


def render_detail(request, event, survey_form=None):
    status, position = services.registration_state(event, request.user)
    if survey_form is None and getattr(request.user, 'role', None) == User.Role.STUDENT:
        initial = {f'q_{qid}': text for qid, text in Answer.objects.filter(
            registration__student=request.user, registration__event=event,
            question__active=True).values_list('question_id', 'text')}
        survey_form = SurveyForm(event.questions.filter(active=True), initial=initial)
    return render(request, 'detail.html', {'event': event, 'status': status, 'position': position,
        'survey_form': survey_form,
        'remaining': event.capacity - services.confirmed_count(event),
        'open': services.is_open(event),
        'owner': request.user.is_authenticated and event.owner_id == request.user.pk})

@login_required
def my_events(request):
    if request.user.role == User.Role.ADMIN:
        return redirect('admin_events')
    if request.user.role == User.Role.ORGANIZER:
        return event_dashboard(request, Event.objects.filter(owner=request.user))
    services.require_role(request.user, User.Role.STUDENT)
    regs = request.user.registrations.select_related('event', 'event__cover').defer('event__cover__image')
    rows = [{'event': r.event, 'status': r.get_status_display(),
             'position': services.registration_state(r.event, request.user)[1]} for r in regs]
    return render(request, 'my.html', {'rows': rows})

@login_required
def event_form(request, pk=None):
    event = get_object_or_404(Event, pk=pk) if pk else None
    services.require_event_editor(request.user, event)
    form = (EventForm(request.POST, request.FILES, instance=event)
            if request.method == 'POST' else EventForm(instance=event))
    if request.method == 'POST' and form.is_valid():
        try:
            saved = services.save_event(request.user, form.cleaned_data, pk)
            messages.success(request, 'رویداد ذخیره شد.')
            return redirect('detail', pk=saved.pk)
        except ValidationError as exc:
            form.add_error(None, exc)
    return render(request, 'event_editor.html', {'form': form, 'event': event,
        'title': 'ویرایش رویداد' if pk else 'ایجاد رویداد'})

def change(request, pk, operation):
    get_object_or_404(Event, pk=pk)
    try:
        operation(request.user, pk)
        messages.success(request, 'تغییرات ذخیره شد.')
    except ValidationError as exc:
        messages.error(request, ' '.join(exc.messages))
    return redirect('detail', pk=pk)

@login_required
@require_POST
def register(request, pk):
    return submit_survey(request, pk, services.register)


@login_required
@require_POST
def answers(request, pk):
    return submit_survey(request, pk, services.update_answers)


def submit_survey(request, pk, operation):
    services.require_role(request.user, User.Role.STUDENT)
    event = get_object_or_404(Event, pk=pk)
    form = SurveyForm(event.questions.filter(active=True), request.POST)
    if not form.is_valid():
        return render_detail(request, event, form)
    try:
        registration = operation(request.user, pk, form.answers())
        if registration is None:
            message = 'پاسخ‌های شما ذخیره شد.'
        elif registration.status == services.W:
            message = 'به صف انتظار اضافه شدید.'
        else:
            message = 'ثبت‌نام شما قطعی شد.'
        messages.success(request, message)
    except ValidationError as exc:
        messages.error(request, ' '.join(exc.messages))
    return redirect('detail', pk=pk)


@login_required
def survey(request, pk):
    event = get_object_or_404(Event, pk=pk)
    services.require_owner(request.user, event)
    form = QuestionForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        try:
            services.add_question(request.user, pk, **form.cleaned_data)
            messages.success(request, 'سؤال به پرسش‌نامه اضافه شد.')
            return redirect('survey', pk=pk)
        except ValidationError as exc:
            form.add_error(None, exc)
    questions = list(event.questions.all())
    registrations = list(event.registrations.select_related('student').prefetch_related('answers'))
    rows = []
    for registration in registrations:
        texts = {answer.question_id: answer.text for answer in registration.answers.all()}
        items = [(q, texts.get(q.pk)) for q in questions if q.active or q.pk in texts]
        rows.append((registration, items, bool(texts)))
    return render(request, 'survey.html', {
        'event': event, 'form': form, 'open': services.is_open(event),
        'questions': [q for q in questions if q.active], 'rows': rows,
        'responded': sum(1 for _, _, answered in rows if answered),
    })


@login_required
@require_POST
def archive(request, pk, question_id):
    get_object_or_404(Event, pk=pk)
    try:
        services.archive_question(request.user, pk, question_id)
        messages.success(request, 'سؤال بایگانی شد. پاسخ‌های قبلی همچنان قابل مشاهده‌اند.')
    except ValidationError as exc:
        messages.error(request, ' '.join(exc.messages))
    return redirect('survey', pk=pk)

@login_required
@require_POST
def withdraw(request, pk): return change(request, pk, services.withdraw)

@login_required
@require_POST
def cancel(request, pk): return change(request, pk, services.cancel_event)

@login_required
def participants(request, pk):
    event = get_object_or_404(Event, pk=pk)
    services.require_owner(request.user, event)
    regs = event.registrations.select_related('student')
    return render(request, 'participants.html', {'event': event, 'confirmed': regs.filter(status=services.C),
                                                'waiting': regs.filter(status=services.W)})

@login_required
def admin_panel(request):
    services.require_role(request.user, User.Role.ADMIN)
    users = User.objects.order_by('username')
    query = request.GET.get('q', '').strip()
    role = request.GET.get('filter', '')
    stats = [('کل کاربران', users.count()), ('دانشجو', users.filter(role='student').count()),
             ('برگزارکننده', users.filter(role='organizer').count()), ('غیرفعال', users.filter(is_active=False).count())]
    if query:
        users = users.filter(Q(username__icontains=query) | Q(email__icontains=query))
    if role in User.Role.values:
        users = users.filter(role=role)
    elif role == 'inactive':
        users = users.filter(is_active=False)
    return render(request, 'admin_panel.html', {'section': 'users', 'title': 'مدیریت کاربران',
        'page': Paginator(users, 12).get_page(request.GET.get('page')), 'stats': stats,
        'query': query, 'selected': role, 'filters': User.Role.choices + [('inactive', 'غیرفعال')]})


@login_required
def admin_events(request):
    services.require_role(request.user, User.Role.ADMIN)
    return event_dashboard(request, Event.objects.all())


def event_dashboard(request, events):
    now = timezone.now()
    query = request.GET.get('q', '').strip()
    state = request.GET.get('filter', '')
    filters = {'upcoming': Q(cancelled=False, starts_at__gt=now),
               'started': Q(cancelled=False, starts_at__lte=now), 'cancelled': Q(cancelled=True)}
    totals = events.aggregate(total=Count('pk', distinct=True),
        upcoming=Count('pk', filter=filters['upcoming'], distinct=True),
        confirmed=Count('registrations', filter=Q(cancelled=False, registrations__status=services.C)),
        waiting=Count('registrations', filter=Q(cancelled=False, registrations__status=services.W)))
    if query:
        events = events.filter(Q(title__icontains=query) | Q(owner__username__icontains=query))
    if state in filters:
        events = events.filter(filters[state])
    events = with_covers(events.select_related('owner')).annotate(
        confirmed=Count('registrations', filter=Q(registrations__status=services.C)),
        waiting=Count('registrations', filter=Q(registrations__status=services.W))).order_by('starts_at', 'pk')
    return render(request, 'admin_panel.html', {'section': 'events', 'title': 'مدیریت رویدادها',
        'page': Paginator(events, 12).get_page(request.GET.get('page')), 'now': now,
        'stats': [('کل رویدادها', totals['total']), ('پیش رو', totals['upcoming']),
                  ('ثبت‌نام قطعی', totals['confirmed']), ('صف انتظار', totals['waiting'])],
        'query': query, 'selected': state,
        'filters': [('upcoming', 'پیش رو'), ('started', 'شروع‌شده'), ('cancelled', 'لغوشده')]})

@login_required
@require_POST
def admin_user(request, pk):
    services.require_role(request.user, User.Role.ADMIN)
    get_object_or_404(User, pk=pk)
    try:
        services.manage_user(request.user, pk, request.POST.get('role'), request.POST.get('active') == 'on')
        messages.success(request, 'اطلاعات کاربر به‌روز شد.')
    except ValidationError as exc:
        messages.error(request, ' '.join(exc.messages))
    return redirect(reverse('admin_panel', query=request.GET))
