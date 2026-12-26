from io import BytesIO
from PIL import Image, ImageOps
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Event, User


class QuestionForm(forms.Form):
    prompt = forms.CharField(label='متن سؤال', max_length=300,
                             widget=forms.TextInput(attrs={'placeholder': 'مثلاً چقدر با پایتون آشنایی دارید؟'}))
    required = forms.BooleanField(label='پاسخ الزامی باشد', required=False)


class SurveyForm(forms.Form):
    def __init__(self, questions, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.questions = list(questions)
        for question in self.questions:
            suffix = 'الزامی' if question.required else 'اختیاری'
            self.fields[f'q_{question.pk}'] = forms.CharField(
                label=f'{question.prompt} ({suffix})', required=question.required, max_length=2000,
                widget=forms.Textarea(attrs={'rows': 3, 'dir': 'auto'}))

    def clean(self):
        data = super().clean()
        if any(key.startswith('q_') and key not in self.fields for key in self.data):
            raise forms.ValidationError('پرسش‌نامه تغییر کرده است. سؤال‌ها را دوباره بررسی کنید.')
        return data

    def answers(self):
        return {q.pk: self.cleaned_data[f'q_{q.pk}'] for q in self.questions}

class SignupForm(UserCreationForm):
    email = forms.EmailField(required=True, label='ایمیل')
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email')

class EventForm(forms.ModelForm):
    cover_file = forms.FileField(required=False, label='تصویر رویداد',
        widget=forms.FileInput(attrs={'accept': 'image/jpeg,image/png,image/webp'}))
    remove_cover = forms.BooleanField(required=False, label='حذف تصویر فعلی')

    def clean_cover_file(self):
        upload = self.cleaned_data.get('cover_file')
        if not upload:
            return None
        if upload.size > 5 * 1024 * 1024:
            raise forms.ValidationError('حجم تصویر باید حداکثر ۵ مگابایت باشد.')
        try:
            with Image.open(upload, formats=['JPEG', 'PNG', 'WEBP']) as source:
                if source.width * source.height > 20000000:
                    raise forms.ValidationError('تصویر باید حداکثر ۲۰ مگاپیکسل باشد.')
                source.thumbnail((1600, 1600))
                image = ImageOps.exif_transpose(source).convert('RGBA')
                image.info.clear()
                output = BytesIO()
                image.save(output, 'WEBP', quality=84)
                return output.getvalue()
        except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
            raise forms.ValidationError('تصویر معتبر با فرمت JPG، PNG یا WebP انتخاب کنید.')

    class Meta:
        model = Event
        labels = {'title': 'عنوان رویداد', 'description': 'توضیحات', 'category': 'دسته‌بندی',
                  'starts_at': 'زمان شروع', 'ends_at': 'زمان پایان', 'location': 'محل برگزاری',
                  'capacity': 'ظرفیت (نفر)'}
        fields = ('title', 'description', 'category', 'starts_at', 'ends_at', 'location', 'capacity')
        widgets = {k: forms.DateTimeInput(format='%Y-%m-%dT%H:%M', attrs={'type': 'datetime-local'})
                   for k in ('starts_at', 'ends_at')}
    def clean(self):
        data = super().clean()
        if data.get('remove_cover') and data.get('cover_file'):
            self.add_error('remove_cover', 'برای جایگزینی تصویر، تیک حذف را بردارید.')
        if data.get('starts_at') and data.get('ends_at') and data['ends_at'] <= data['starts_at']:
            self.add_error('ends_at', 'زمان پایان باید بعد از زمان شروع باشد.')
        return data
