from django import forms
from django.db import transaction
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from advisory.models import Farmer


class FarmerRegistrationForm(UserCreationForm):
    """Form for farmer registration"""
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=100, required=True)
    last_name = forms.CharField(max_length=100, required=True)
    phone = forms.CharField(max_length=20, required=False)
    farm_name = forms.CharField(max_length=200, required=True)
    location = forms.CharField(max_length=255, required=True)
    farm_size_hectares = forms.FloatField(required=True)

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email', 'username')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            with transaction.atomic():
                user.save()
                # Create associated Farmer profile
                Farmer.objects.create(
                    user=user,
                    farm_name=self.cleaned_data['farm_name'],
                    location=self.cleaned_data['location'],
                    farm_size_hectares=self.cleaned_data['farm_size_hectares'],
                    phone=self.cleaned_data['phone']
                )
        return user


class FarmerLoginForm(forms.Form):
    """Form for farmer login"""
    username = forms.CharField(max_length=100)
    password = forms.CharField(widget=forms.PasswordInput)
