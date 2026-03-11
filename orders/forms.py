from django import forms
from .models import Order


class CheckoutForm(forms.Form):
    full_name = forms.CharField(max_length=200)
    email = forms.EmailField()
    phone = forms.CharField(max_length=20)
    address_line1 = forms.CharField(max_length=300)
    address_line2 = forms.CharField(max_length=300, required=False)
    city = forms.CharField(max_length=100)
    state = forms.CharField(max_length=100)
    zip_code = forms.CharField(max_length=20)
    notes = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}), required=False)


class OrderStatusForm(forms.Form):
    status = forms.ChoiceField(choices=Order.STATUS_CHOICES)
    note = forms.CharField(widget=forms.Textarea(attrs={'rows': 2}), required=False)
