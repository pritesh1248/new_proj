from django import forms

class StartQuizForm(forms.Form):
    user_name = forms.CharField(max_length=150, label='Your Name', widget=forms.TextInput(attrs={'class':'border p-2 rounded w-full'}))
