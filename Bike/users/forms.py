from django import forms
from users.models import BikeInfo

# Bike Details Form
class BikeForm(forms.ModelForm):
    class Meta:
        model = BikeInfo
        fields = ['bike_model',
                  'purchase_date','last_service_date',
                  'current_km','email','bike_image']


# Service Details Form
class ServicePredictionForm(forms.ModelForm):
    class Meta:
        model = BikeInfo
        fields = ['bike_model','current_km',
                  'last_service_km','last_service_date',
                  'service_interval_km','service_interval_days']