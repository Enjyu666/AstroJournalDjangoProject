from django import forms
from django.contrib.auth.forms import UserCreationForm

from accounts.models import CustomUser, UserProfile


class CustomRegistrationForm(UserCreationForm):

    def __init__(self, *args, **kwargs):
        super().__init__( *args, **kwargs)
        self.fields['password1'].help_text = (
            'Your launch codes are classified. '
            'Make sure they meet the security requirements: \n '
            '✦ Separation - away from personal details \n'
            '✦ Length - 8+ characters \n'
            '✦ Originality - uncommon password \n'
            '✦ Complexity - numbers, letters and symbols'
        )
        self.fields['password2'].help_text = 'Re-enter your launch codes. Mission Control requires confirmation.'

    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'placeholder': 'e.g. cosmic@mail.com'
        })
    )

    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'first_name', 'last_name']
        widgets = {
            'username': forms.TextInput(attrs={
                'placeholder': 'e.g. Astro-nut'
            }),
            'first_name': forms.TextInput(attrs={
                'placeholder': 'e.g. Buzz (Optional)'
            }),
            'last_name': forms.TextInput(attrs={
                'placeholder': 'e.g. Aldrin (Optional)'
            }),
        }


class UserProfileForm(forms.ModelForm):

    username = forms.CharField(max_length=150, disabled=True)
    first_name = forms.CharField(
        max_length=50,
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'e.g. Galileo (Optional)'})
    )
    last_name = forms.CharField(
        max_length=50,
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'e.g. Galilei (Optional)'})
    )

    class Meta:
        model = UserProfile
        fields = ['username', 'first_name', 'last_name', 'location', 'bio', 'profile_picture', 'is_public']
        widgets = {
            'location': forms.TextInput(attrs={
                'placeholder': 'e.g Plovdiv, BG (Optional)'
            }),
            'bio': forms.Textarea(attrs={
                'placeholder': 'What keeps you reaching for the stars? '
                               'Share few words about the astronomer behind the telescope... (Optional)'
            })
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.instance and self.instance.pk:
            self.fields['username'].initial = self.instance.user.username
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name

    def save(self, commit = True):
        profile = super().save(commit=commit)

        if not profile.profile_picture:
            profile.profile_picture = UserProfile._meta.get_field('profile_picture').get_default()

            if commit:
                profile.save(update_fields=['profile_picture'])

        profile.user.first_name = self.cleaned_data['first_name']
        profile.user.last_name = self.cleaned_data['last_name']
        profile.user.save()

        return profile