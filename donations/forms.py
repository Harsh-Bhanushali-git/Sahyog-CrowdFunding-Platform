from django import forms
from .models import Donation

class DonationForm(forms.ModelForm):
    amount = forms.FloatField(
        label='Donation Amount (₹)', 
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': '100'})
    )
    comment = forms.CharField(
        label='Leave a Comment (Optional)', 
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3})
    )
    anonymous = forms.BooleanField(
        label='Make this donation anonymous',
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    class Meta:
        model = Donation
        fields = ['amount', 'comment', 'anonymous']