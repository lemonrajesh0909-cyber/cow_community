from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import DonorProfile


class DonorSignUpForm(UserCreationForm):
    full_name = forms.CharField(max_length=150, label="Registration name")
    mobile_number = forms.CharField(max_length=20, label="Mobile number")
    donor_photo = forms.FileField(required=False, label="Donor photo")

    def clean_mobile_number(self):
        mobile_number = self.cleaned_data["mobile_number"].strip()
        if DonorProfile.objects.filter(mobile_number__iexact=mobile_number).exists():
            raise forms.ValidationError("This mobile number is already registered. Please use another number.")
        return mobile_number

    class Meta(UserCreationForm.Meta):
        fields = ("username", "full_name", "mobile_number", "donor_photo")

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            DonorProfile.objects.create(
                user=user,
                full_name=self.cleaned_data["full_name"],
                mobile_number=self.cleaned_data["mobile_number"],
                photo=self.cleaned_data.get("donor_photo"),
            )
        return user
