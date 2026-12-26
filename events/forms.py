from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Event, User

class SignupForm(UserCreationForm):
    email = forms.EmailField(required=True)
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email')

class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ('title', 'description', 'category', 'starts_at', 'ends_at', 'location', 'capacity')
        widgets = {k: forms.DateTimeInput(format='%Y-%m-%dT%H:%M', attrs={'type': 'datetime-local'})
                   for k in ('starts_at', 'ends_at')}
    def clean(self):
        data = super().clean()
        if data.get('starts_at') and data.get('ends_at') and data['ends_at'] <= data['starts_at']:
            self.add_error('ends_at', 'End must be after start.')
        return data
