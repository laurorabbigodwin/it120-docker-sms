import re

from django import forms

E164 = re.compile(r"^\+[1-9]\d{7,14}$")


class SendSMSForm(forms.Form):
    to_number = forms.CharField(
        label="Recipient number",
        max_length=20,
        help_text="International format, e.g. +639171234567",
        widget=forms.TextInput(attrs={"placeholder": "+639171234567"}),
    )
    body = forms.CharField(
        label="Message",
        max_length=480,
        widget=forms.Textarea(attrs={"rows": 4, "placeholder": "Type your message..."}),
    )

    def clean_to_number(self):
        number = self.cleaned_data["to_number"].replace(" ", "").replace("-", "")
        if not E164.match(number):
            raise forms.ValidationError("Enter a valid number in international format, e.g. +639171234567.")
        return number
