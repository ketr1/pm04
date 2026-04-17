from django import forms

from .models import Priorities, RequestStatuses


class RequestsFilterForm(forms.Form):
    query = forms.CharField(
        required=False,
        min_length=2,
        max_length=100,
        strip=True,
        label='Поиск',
        widget=forms.TextInput(
            attrs={
                'placeholder': 'Например, настройка принтера',
            }
        ),
        error_messages={
            'min_length': 'Введите минимум 2 символа для поиска.',
            'max_length': 'Поисковый запрос не должен превышать 100 символов.',
        },
    )
    status = forms.ModelChoiceField(
        required=False,
        queryset=RequestStatuses.objects.none(),
        empty_label='Все статусы',
        label='Статус',
    )
    priority = forms.ModelChoiceField(
        required=False,
        queryset=Priorities.objects.none(),
        empty_label='Все приоритеты',
        label='Приоритет',
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['status'].queryset = RequestStatuses.objects.order_by('name')
        self.fields['priority'].queryset = Priorities.objects.order_by('name')

    def clean_query(self):
        query = self.cleaned_data['query']
        if query and query.isspace():
            raise forms.ValidationError('Поисковый запрос не должен состоять только из пробелов.')
        return query
