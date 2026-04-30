from django import forms
from django.conf import settings
from django.contrib.auth.forms import UserCreationForm
from .models import User


class VulnerableRegisterForm(forms.ModelForm):
    """Form used in v1 (vulnerable).

    - No password validators applied
    - Allows trivial passwords like '1' or 'a'
    """
    password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model  = User
        fields = ['username', 'email', 'password']

    def save(self, commit=True):
        user = super().save(commit=False)
        # NOTE: set_password still hashes via PASSWORD_HASHERS[0]
        # In v1 that is UnsaltedMD5PasswordHasher -> still 'broken'
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user


class FixedRegisterForm(UserCreationForm):
    """Form used in v2 (fixed).

    Inherits Django's UserCreationForm which applies AUTH_PASSWORD_VALIDATORS.
    """
    email = forms.EmailField(required=True)

    class Meta:
        model  = User
        fields = ['username', 'email', 'password1', 'password2']


def get_register_form_class():
    """Pick the form according to the current SECURITY_MODE."""
    if settings.SECURITY_MODE == 'fixed':
        return FixedRegisterForm
    return VulnerableRegisterForm
