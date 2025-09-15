from django import forms
from .models import Booking, Contact
from allauth.account.forms import SignupForm
import re
from django.utils import timezone

class CustomSignupForm(SignupForm):
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if not re.match(r'^[a-zA-Z][a-zA-Z0-9_]*$', username):
            raise forms.ValidationError(
                "Username must start with a letter and can only contain letters, numbers, and underscores."
            )
        return username

class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['event_date', 'event_time', 'number_of_guests', 'phone_number', 'location']
        widgets = {
            'event_date': forms.DateInput(attrs={'type': 'date'}),
            'event_time': forms.TimeInput(attrs={'type': 'time'}),
            'number_of_guests': forms.NumberInput(attrs={'min': '1'}),
            'phone_number': forms.TextInput(),
            'location': forms.TextInput(),
        }

    def clean_number_of_guests(self):
        number_of_guests = self.cleaned_data.get('number_of_guests')
        if number_of_guests and number_of_guests < 1:
            raise forms.ValidationError('Guest count must be at least 1')
        return number_of_guests

class ContactForm(forms.ModelForm):
    class Meta:
        model = Contact
        fields = ['name', 'email', 'subject', 'message']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-600 focus:border-transparent',
                'placeholder': 'Your full name',
                'pattern': '^[A-Za-z ]+$',
                'title': 'Name should only contain letters and spaces',
                'required': 'required'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-600 focus:border-transparent',
                'placeholder': 'Your email address',
                'required': 'required'
            }),
            'subject': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-600 focus:border-transparent',
                'placeholder': 'What is your message about?',
                'minlength': '5',
                'maxlength': '100',
                'required': 'required'
            }),
            'message': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-purple-600 focus:border-transparent',
                'placeholder': 'Your message here...',
                'rows': 4,
                'minlength': '20',
                'maxlength': '1000',
                'required': 'required'
            }),
        }

    def clean_name(self):
        name = self.cleaned_data.get('name')
        if not name:
            raise forms.ValidationError('Name is required')
        if not all(char.isalpha() or char.isspace() for char in name):
            raise forms.ValidationError('Name should only contain letters and spaces')
        if len(name) < 2:
            raise forms.ValidationError('Name must be at least 2 characters long')
        return name

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if not email:
            raise forms.ValidationError('Email is required')
        return email

    def clean_subject(self):
        subject = self.cleaned_data.get('subject')
        if not subject:
            raise forms.ValidationError('Subject is required')
        if len(subject) < 5:
            raise forms.ValidationError('Subject must be at least 5 characters long')
        if len(subject) > 100:
            raise forms.ValidationError('Subject cannot exceed 100 characters')
        return subject

    def clean_message(self):
        message = self.cleaned_data.get('message')
        if not message:
            raise forms.ValidationError('Message is required')
        if len(message) < 20:
            raise forms.ValidationError('Message must be at least 20 characters long')
        if len(message) > 1000:
            raise forms.ValidationError('Message cannot exceed 1000 characters')
        return message 