from django import forms
from instructor.models import User
from django.contrib.auth.forms import UserCreationForm


class StudentCreationForm(UserCreationForm):
    class Meta:
        model=User
        fields=["username","email","password1","password2"]


class StudentLoginForm(forms.Form):
    username=forms.CharField(max_length=100,widget=forms.TextInput(attrs={"class":"border border-2 rounded w-full"}))
    password=forms.CharField(max_length=100,widget=forms.PasswordInput(attrs={"class":"border border-2 rounded w-full"}))