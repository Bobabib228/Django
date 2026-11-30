from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm

from users.models import User



class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("email", "avatar", "phone", "country")


class CustomAuthenticationForm(AuthenticationForm):
    username = forms.EmailField(
        label="Электронная почта",
        widget=forms.EmailInput(attrs={"class": "form-control"}),
    )

    password = forms.CharField(
        label="Пароль",
        widget=forms.PasswordInput(attrs={"class": "form-control"}),
    )