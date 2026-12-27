from django import forms

from .models import ParkingSlot, VehicleType


class CheckInForm(forms.Form):
    plate_number = forms.CharField(
        label="Plaque",
        max_length=20,
        widget=forms.TextInput(attrs={'placeholder': '12345-A-1', 'class': 'form-input'}),
    )
    vehicle_type = forms.ModelChoiceField(
        label="Type de véhicule",
        queryset=VehicleType.objects.all(),
        empty_label="Choisir un type",
        widget=forms.Select(attrs={'class': 'form-input'}),
    )
    slot = forms.ModelChoiceField(
        label="Place",
        queryset=ParkingSlot.objects.filter(status='available').select_related('zone'),
        empty_label="Choisir une place libre",
        widget=forms.Select(attrs={'class': 'form-input'}),
    )

    def clean_plate_number(self):
        return self.cleaned_data['plate_number'].strip().upper()
