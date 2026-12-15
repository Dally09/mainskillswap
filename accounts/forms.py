from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import User, Profile


class SignUpForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        label="Email Address"
    )

    class Meta(UserCreationForm.Meta):

        model = User

        fields = (
            'username',
            'first_name',
            'last_name',
            'email',
        )

    def clean_email(self):

        email = self.cleaned_data['email'].strip().lower()

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "An account with this email already exists."
            )

        return email

    def save(self, commit=True):

        user = super().save(commit=False)

        user.email = self.cleaned_data['email']

        if commit:
            user.save()

        return user


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile

        fields = [
            'bio',
            'location',
            'phone_number',
        ]

        widgets = {
            'bio': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Tell us about yourself...'
            }),

            'location': forms.TextInput(attrs={
                'placeholder': 'e.g. Nairobi, Kenya'
            }),

            'phone_number': forms.TextInput(attrs={
                'placeholder': 'e.g. 254712345678'
            }),
        }
