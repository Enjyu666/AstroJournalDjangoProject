from django import forms

from planner.models import ObservationTarget


class BaseObservationTargetForm(forms.ModelForm):

    class Meta:
        model = ObservationTarget
        exclude = ['user']
        widgets = {
            'notes': forms.Textarea(attrs={
                'placeholder': 'e.g @3am'
            }),
            'scheduled_date': forms.DateInput(
                format='%Y-%m-%d',
                attrs={
                    'type': 'date',
                }),
        }


class CreateObservationTargetForm(BaseObservationTargetForm):

    class Meta(BaseObservationTargetForm.Meta):
        exclude = ['user', 'scheduled_date']


class EditObservationTargetForm(BaseObservationTargetForm):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['celestial_object'].disabled = True