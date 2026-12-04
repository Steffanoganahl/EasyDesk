from django import forms
from tickets.models import Ticket
from accounts.models import User


class TicketForm(forms.ModelForm):

    assigned_to = forms.ModelChoiceField(
        queryset=User.objects.none(),
        required=False,
        label='Encargado',
        empty_label='Seleccionar encargado',
        widget=forms.Select(attrs={
            'class': 'form-select',
        })
    )

    class Meta:
        model = Ticket
        fields = ['title', 'description', 'assigned_to']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej. Problema con el computador',
                'maxlength': '150',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Describe el problema o solicitud...',
                'rows': 4,
            }),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)

        if user and user.role == 'ADMIN':
            self.fields['assigned_to'].queryset = User.objects.filter(
                is_active=True
            ).order_by('username')
        else:
            self.fields.pop('assigned_to')

    def clean_title(self):
        title = self.cleaned_data['title'].strip()
        if not title:
            raise forms.ValidationError('El título es obligatorio.')
        return title

    def clean_description(self):
        description = self.cleaned_data['description'].strip()
        if not description:
            raise forms.ValidationError('La descripción es obligatoria.')
        return description


class TicketStatusForm(forms.ModelForm):

    class Meta:
        model = Ticket
        fields = ['status']
        widgets = {
            'status': forms.Select(attrs={
                'class': 'form-select',
            }),
        }