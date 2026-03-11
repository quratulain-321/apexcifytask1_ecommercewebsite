from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User, VendorProfile


class CustomerRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'customer'
        if commit:
            user.save()
        return user


class VendorRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    store_name = forms.CharField(max_length=200)
    store_description = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}), required=False)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'vendor'
        if commit:
            user.save()
            VendorProfile.objects.create(
                user=user,
                store_name=self.cleaned_data['store_name'],
                store_description=self.cleaned_data.get('store_description', ''),
            )
        return user


class CustomLoginForm(AuthenticationForm):
    username = forms.EmailField(label='Email')


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'phone_number',
                  'address', 'city', 'state', 'zip_code', 'avatar']
        widgets = {
            'address': forms.Textarea(attrs={'rows': 2}),
        }


class VendorProfileForm(forms.ModelForm):
    class Meta:
        model = VendorProfile
        fields = ['store_name', 'store_description', 'store_logo']
        widgets = {
            'store_description': forms.Textarea(attrs={'rows': 3}),
        }
