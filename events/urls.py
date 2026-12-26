from django.urls import path
from . import views

urlpatterns = [path('', views.index, name='index'), path('signup/', views.signup, name='signup'),
    path('admin/', views.admin_panel, name='admin_panel'),
    path('admin/events/', views.admin_events, name='admin_events'),
    path('admin/users/<int:pk>/', views.admin_user, name='admin_user'),
    path('my-events/', views.my_events, name='my_events'), path('events/new/', views.event_form, name='event_new'),
    path('events/<int:pk>/', views.detail, name='detail'),
    path('events/<int:pk>/cover.webp', views.cover, name='cover'),
    path('events/<int:pk>/edit/', views.event_form, name='event_edit'),
    path('events/<int:pk>/cancel/', views.cancel, name='event_cancel'),
    path('events/<int:pk>/register/', views.register, name='register'),
    path('events/<int:pk>/survey/', views.survey, name='survey'),
    path('events/<int:pk>/survey/<int:question_id>/archive/', views.archive, name='archive_question'),
    path('events/<int:pk>/answers/', views.answers, name='answers'),
    path('events/<int:pk>/withdraw/', views.withdraw, name='withdraw'),
    path('events/<int:pk>/participants/', views.participants, name='participants')]
