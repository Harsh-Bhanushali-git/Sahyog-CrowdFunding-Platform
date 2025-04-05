from django import forms
from datetime import datetime, timedelta
from .models import Campaign, Update

class CampaignForm(forms.ModelForm):
    title = forms.CharField(label='Campaign Title', widget=forms.TextInput(attrs={'class': 'form-control'}))
    short_description = forms.CharField(label='Short Description (Tagline)', widget=forms.TextInput(attrs={'class': 'form-control'}))
    description = forms.CharField(label='Full Description', widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 6}))
    goal_amount = forms.FloatField(label='Goal Amount (₹)', widget=forms.NumberInput(attrs={'class': 'form-control', 'min': '1000'}))
    category = forms.ChoiceField(
        label='Category', 
        choices=Campaign.CATEGORY_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    location = forms.CharField(label='Location', widget=forms.TextInput(attrs={'class': 'form-control'}))
    end_date = forms.DateField(
        label='End Date', 
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    
    class Meta:
        model = Campaign
        fields = ['title', 'short_description', 'description', 'goal_amount', 'category', 'location', 'end_date']
    
    def clean_end_date(self):
        end_date = self.cleaned_data['end_date']
        if end_date < datetime.now().date():
            raise forms.ValidationError('End date must be in the future.')
        
        if end_date > (datetime.now() + timedelta(days=365)).date():
            raise forms.ValidationError('End date must be within one year from now.')
        
        return end_date

class UpdateForm(forms.ModelForm):
    title = forms.CharField(label='Update Title', widget=forms.TextInput(attrs={'class': 'form-control'}))
    content = forms.CharField(label='Update Content', widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4}))
    
    class Meta:
        model = Update
        fields = ['title', 'content']