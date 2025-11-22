from django import forms


class LoginForm(forms.Form):
    name = forms.CharField(max_length=150, required=True)
    age = forms.IntegerField(min_value=0, required=True)
