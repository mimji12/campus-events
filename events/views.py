from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from . import services
from .forms import EventForm, SignupForm
from .models import Event, Registration, User

def index(request):
    query = request.GET.get('q', '').strip()
    category = request.GET.get('category', '')
    qs = services.public_events(query, category)
    cards = [{'event': e, 'remaining': e.capacity - e.confirmed} for e in qs]
    return render(request, 'index.html', {'cards': cards, 'categories': Event.Category.choices,
                                         'query': query, 'category': category})

def signup(request):
    form = SignupForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect('index')
    return render(request, 'form.html', {'form': form, 'title': 'Create student account'})

def detail(request, pk):
    event = get_object_or_404(Event, pk=pk)
    status, position = services.registration_state(event, request.user)
    return render(request, 'detail.html', {'event': event, 'status': status, 'position': position,
        'remaining': event.capacity - services.confirmed_count(event),
        'open': services.is_open(event),
        'owner': request.user.is_authenticated and event.owner_id == request.user.pk})

@login_required
def my_events(request):
    if request.user.role == User.Role.ORGANIZER:
        events = Event.objects.filter(owner=request.user).annotate(
            confirmed=Count('registrations', filter=Q(registrations__status=services.C)))
        return render(request, 'my.html', {'owned': events})
    services.require_role(request.user, User.Role.STUDENT)
    regs = request.user.registrations.select_related('event')
    rows = [{'event': r.event, 'status': r.get_status_display(),
             'position': services.registration_state(r.event, request.user)[1]} for r in regs]
    return render(request, 'my.html', {'rows': rows})

@login_required
def event_form(request, pk=None):
    services.require_role(request.user, User.Role.ORGANIZER)
    event = get_object_or_404(Event, pk=pk) if pk else None
    if event: services.require_owner(request.user, event)
    form = EventForm(request.POST or None, instance=event)
    if request.method == 'POST' and form.is_valid():
        try:
            saved = services.save_event(request.user, form.cleaned_data, pk)
            messages.success(request, 'Event saved.')
            return redirect('detail', pk=saved.pk)
        except ValidationError as exc:
            form.add_error(None, exc)
    return render(request, 'form.html', {'form': form, 'title': 'Edit event' if pk else 'Create event'})

def change(request, pk, operation):
    get_object_or_404(Event, pk=pk)
    try:
        operation(request.user, pk)
        messages.success(request, 'Change saved.')
    except ValidationError as exc:
        messages.error(request, ' '.join(exc.messages))
    return redirect('detail', pk=pk)

@login_required
@require_POST
def register(request, pk): return change(request, pk, services.register)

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
    return render(request, 'admin_panel.html', {'users': User.objects.order_by('username')})

@login_required
@require_POST
def admin_user(request, pk):
    services.require_role(request.user, User.Role.ADMIN)
    get_object_or_404(User, pk=pk)
    try:
        services.manage_user(request.user, pk, request.POST.get('role'), request.POST.get('active') == 'on')
        messages.success(request, 'User updated.')
    except ValidationError as exc:
        messages.error(request, ' '.join(exc.messages))
    return redirect('admin_panel')
